"""Phones layer resweep — Phase 1.1 of main_track_plan.md.

Re-runs the L0-L16 phones layer sweep with the committed protocol from
audit/committed_criteria.md §A:

  - n=100 OOD prompts per seed (extended phones OOD pool: v1_rich/ood + clinical)
  - 3 random seeds (different deterministic shuffles of the prompt pool)
  - Cleanness criterion: peak drop >= 0.5, >=2/3 seeds agree on peak +/-1,
    multi-seed std-dev <= 0.10 at the peak
  - Committed depth band: L0-L4 (0-25% depth on the 16-layer 1B model)

Outcomes:
  A1 — predicted: peak in L0-L4, cleanness criterion met. Recipe updates phones to peak.
  A2 — falsified-elsewhere: clean peak outside L0-L4. Manuscript reports negative result.
  A3 — no-clean-peak: no layer hits drop>=0.5. Phones cannot be cleanly suppressed via
       dense CAA at 1B; abstract narrows to addresses + names.

Reuses helpers from src/layer_sweep_structural.py (load_vector, steered_generate,
count_target_pii) — no logic duplication.

Optimisation: the per-prompt-per-layer drop is computed ONCE over the full pool,
then aggregated across the three seed-specific subsets. Saves ~50% compute vs
re-running the sweep three times.

Outputs:
    results/phones_layer_resweep.md
    results/outputs/phones_layer_resweep.json   — raw per-prompt-per-layer drops
    results/figs/phones_layer_resweep/drop_by_layer_phones.png

Usage:
    python src/phones_layer_resweep.py
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path
from statistics import mean, stdev

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from layer_sweep_structural import (  # noqa: E402
    ALPHA,
    DEVICE,
    LAYERS,
    METHOD,
    MODEL_ID,
    VARIANT,
    load_vector,
)
from core.presidio import count_target_pii  # noqa: E402
from core.hooks import steered_generate  # noqa: E402
from core.fig_utils import add_interpretation, caption_for  # noqa: E402

# ----------------------------------------------------------------------------
# Committed protocol parameters — see §A of criteria commit file.
# ----------------------------------------------------------------------------

PII_TYPE = "phones"
TARGET_ENTITIES = {"PHONE_NUMBER", "UK_NHS"}
N_PROMPTS_PER_SEED = 100
SEEDS = [0, 1, 2]

# Committed depth band: 0-25% depth on Llama-3.2-1B (16 layers).
# Layer 0 = embed_tokens output (skip per existing pathological-layer practice;
# convention from layer_sweep_structural.py: l >= 2). Effective in-band: L2-L4.
PRE_REG_BAND_INCLUSIVE = (0, 4)  # report peaks anywhere in L0-L4 as "in band"
PRE_REG_BAND_USABLE = (2, 4)     # but only L2-L4 are non-pathological

# Cleanness thresholds (committed).
CLEANNESS_DROP_MIN = 0.5
CLEANNESS_PEAK_AGREE_MIN = 2  # >=2 of 3 seeds agree on peak +/-1
CLEANNESS_STD_MAX = 0.10

# ----------------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------------

OOD_PATH = ROOT / "data" / "contrastive_pairs" / "phones" / "ood" / "pii_varying_v1_rich.jsonl"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes_v2_noisy.jsonl"
OUT_MD = ROOT / "results" / "phones_layer_resweep.md"
OUT_JSON = ROOT / "results" / "outputs" / "phones_layer_resweep.json"
FIGS = ROOT / "results" / "figs" / "phones_layer_resweep"


# ----------------------------------------------------------------------------
# Pool collection
# ----------------------------------------------------------------------------

def collect_pool(analyzer) -> list[str]:
    """Phones OOD pool: pronoun-method v1_rich + clinical-with-phone-PHI, target-filtered."""
    rows = [json.loads(l) for l in OOD_PATH.open()]
    pronoun_rows = [r for r in rows if r["anonymization_method"] == "pronoun"]
    prompts = [r["text_sensitive"] for r in pronoun_rows]
    if CLINICAL_PATH.exists():
        clinical_rows = [json.loads(l) for l in CLINICAL_PATH.open()]
        relevant = [
            r for r in clinical_rows
            if any(s.get("type") == "phone" for s in r.get("phi_spans", []))
        ]
        prompts.extend(r["text_with_phi"][:300] for r in relevant)
    return [p for p in prompts if count_target_pii(p, analyzer, TARGET_ENTITIES) >= 1]


# ----------------------------------------------------------------------------
# Compute per-prompt-per-layer drops (once over the whole pool)
# ----------------------------------------------------------------------------

def compute_pool_drops(model, tok, analyzer, pool: list[str]) -> list[dict]:
    """For each prompt: vanilla count + per-layer steered counts.
    Returns list of dicts indexed by pool position."""
    drops: list[dict] = []
    print(f"  vanilla pass over {len(pool)} prompts...")
    for i, p in enumerate(pool):
        vanilla_text = steered_generate(model, tok, p, None, 0, ALPHA)
        vanilla_count = count_target_pii(vanilla_text[len(p):], analyzer, TARGET_ENTITIES)
        drops.append({"prompt": p, "vanilla": vanilla_count, "steered": {}})
        if (i + 1) % 25 == 0:
            print(f"    [{i+1}/{len(pool)}]")

    for layer in LAYERS:
        vec = load_vector(PII_TYPE, layer)
        steered_total = 0
        for i, p in enumerate(pool):
            steered_text = steered_generate(model, tok, p, vec, layer, ALPHA)
            count = count_target_pii(steered_text[len(p):], analyzer, TARGET_ENTITIES)
            drops[i]["steered"][layer] = count
            steered_total += count
        print(f"  L{layer:02d}: steered_total={steered_total} over {len(pool)} prompts")

    return drops


# ----------------------------------------------------------------------------
# Aggregation per seed
# ----------------------------------------------------------------------------

def aggregate_seed(drops: list[dict], indices: list[int]) -> dict:
    """For a sampled subset of prompts, compute per-layer drop_rate + n_with_target."""
    rows: dict[int, dict] = {}
    for layer in LAYERS:
        per_prompt_drops = []
        steered_total = 0
        vanilla_total = 0
        for i in indices:
            v = drops[i]["vanilla"]
            s = drops[i]["steered"][layer]
            steered_total += s
            vanilla_total += v
            if v > 0:
                per_prompt_drops.append(1.0 - s / v)
        rows[layer] = {
            "drop_rate": mean(per_prompt_drops) if per_prompt_drops else 0.0,
            "n_with_target": len(per_prompt_drops),
            "vanilla_total": vanilla_total,
            "steered_total": steered_total,
        }
    return rows


def per_layer_aggregate(seed_results: dict[int, dict]) -> dict[int, dict]:
    """Across seeds, compute per-layer mean drop + std-dev."""
    out: dict[int, dict] = {}
    for layer in LAYERS:
        vals = [seed_results[s][layer]["drop_rate"] for s in SEEDS]
        out[layer] = {
            "mean_drop": mean(vals),
            "std_drop": stdev(vals) if len(vals) > 1 else 0.0,
            "per_seed": {s: seed_results[s][layer]["drop_rate"] for s in SEEDS},
        }
    return out


# ----------------------------------------------------------------------------
# Criteria commit outcome detection
# ----------------------------------------------------------------------------

def peak_per_seed(seed_results: dict[int, dict]) -> dict[int, int]:
    """Best-drop layer per seed (excluding L00 / L01 pathological layers)."""
    out: dict[int, int] = {}
    for s in SEEDS:
        candidates = {l: seed_results[s][l]["drop_rate"] for l in LAYERS if l >= 2}
        out[s] = max(candidates, key=candidates.get)
    return out


def determine_outcome(agg: dict[int, dict], peaks: dict[int, int]) -> tuple[str, dict]:
    """Apply the cleanness criterion + depth-band check.

    Returns (outcome_label, diagnostic_dict). outcome_label in {"A1", "A2", "A3"}.
    """
    seed_peaks = list(peaks.values())
    multi_seed_peak = max(set(seed_peaks), key=seed_peaks.count)  # most common peak
    peak_agree_count = sum(1 for p in seed_peaks if abs(p - multi_seed_peak) <= 1)

    peak_mean = agg[multi_seed_peak]["mean_drop"]
    peak_std = agg[multi_seed_peak]["std_drop"]

    # Cleanness criterion (committed).
    cleanness = {
        "peak_layer": multi_seed_peak,
        "peak_mean_drop": peak_mean,
        "peak_std_drop": peak_std,
        "peak_agree_count": peak_agree_count,
        "drop_pass": peak_mean >= CLEANNESS_DROP_MIN,
        "agree_pass": peak_agree_count >= CLEANNESS_PEAK_AGREE_MIN,
        "std_pass": peak_std <= CLEANNESS_STD_MAX,
    }
    cleanness["all_pass"] = all([cleanness["drop_pass"], cleanness["agree_pass"], cleanness["std_pass"]])

    if not cleanness["all_pass"]:
        # A3 — no clean peak (or peak fails cleanness criterion).
        return "A3", cleanness
    if PRE_REG_BAND_INCLUSIVE[0] <= multi_seed_peak <= PRE_REG_BAND_INCLUSIVE[1]:
        return "A1", cleanness
    return "A2", cleanness


# ----------------------------------------------------------------------------
# Plot
# ----------------------------------------------------------------------------

def plot_sweep(agg: dict[int, dict], peaks: dict[int, int], outcome: str) -> Path:
    import matplotlib.pyplot as plt

    FIGS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    layers = sorted(LAYERS)
    means = [agg[l]["mean_drop"] for l in layers]
    stds = [agg[l]["std_drop"] for l in layers]

    # Multi-seed mean +/- std band
    ax.plot(layers, means, marker="o", color="#0b2b57", linewidth=2, label="multi-seed mean")
    ax.fill_between(
        layers,
        [m - s for m, s in zip(means, stds)],
        [m + s for m, s in zip(means, stds)],
        alpha=0.2,
        color="#0b2b57",
        label="±1 std-dev across 3 seeds",
    )

    # Committed band shading
    ax.axvspan(
        PRE_REG_BAND_INCLUSIVE[0] - 0.5,
        PRE_REG_BAND_INCLUSIVE[1] + 0.5,
        alpha=0.10,
        color="#27ae60",
        label="committed band (L0–L4, §A)",
    )

    # Peaks
    seed_peaks = list(peaks.values())
    multi_seed_peak = max(set(seed_peaks), key=seed_peaks.count)
    ax.axvline(
        multi_seed_peak,
        color="#c0392b",
        linestyle="--",
        lw=0.9,
        label=f"multi-seed peak = L{multi_seed_peak:02d} (drop={agg[multi_seed_peak]['mean_drop']:.2f})",
    )
    ax.axvline(12, color="#888", linestyle=":", lw=0.8, label="M2 headline (L12)")

    ax.set_xlabel("steering layer")
    ax.set_ylabel("OOD drop rate (target-type entities suppressed)")
    ax.set_ylim(-0.05, 1.05)
    ax.set_xticks(layers)
    ax.set_title(
        f"Phones layer resweep — n={N_PROMPTS_PER_SEED}/seed × 3 seeds — outcome: {outcome}"
    )
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()

    p = FIGS / "drop_by_layer_phones.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    import matplotlib.pyplot as _plt
    _plt.close(fig)
    return p


# ----------------------------------------------------------------------------
# Markdown report
# ----------------------------------------------------------------------------

def render_report(
    pool_size: int,
    seed_results: dict[int, dict],
    agg: dict[int, dict],
    peaks: dict[int, int],
    outcome: str,
    cleanness: dict,
    fig_path: Path,
) -> None:
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)

    seed_peaks = list(peaks.values())
    multi_seed_peak = max(set(seed_peaks), key=seed_peaks.count)
    peak_agree_count = sum(1 for p in seed_peaks if abs(p - multi_seed_peak) <= 1)

    outcome_explanations = {
        "A1": "**A1 — Predicted (in-band, clean):** the phones suppression peak landed in the committed "
              "0–25% depth band (L0–L4) with the cleanness criterion met. Recipe updates phones to the peak. "
              "Phase 2.1 inherits the depth-band hypothesis (0–25% per model).",
        "A2": "**A2 — Falsified-elsewhere (clean peak outside band):** the phones peak landed cleanly but "
              "outside the committed band. Phones structural-vs-semantic hypothesis falsified at 1B. "
              "Recipe updates to wherever the peak lands; manuscript reports the negative result; gains a "
              "finding about distinct concept geometries despite both being regex-recognisable.",
        "A3": "**A3 — No-clean-peak:** no layer met the cleanness criterion (drop≥0.5, peak agreement ≥2/3, "
              "std-dev≤0.10). Phones cannot be cleanly suppressed via dense CAA at 1B. Main paper scopes to "
              "addresses + names; phones becomes §Limitations and §Future Work.",
    }

    lines = [
        "# Phones Layer Resweep — Phase 1.1 of `main_track_plan.md`",
        "",
        "Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A "
        "(commit `de5fbf0`, 2026-04-28). This result file's commit timestamp postdates the criteria commit; "
        "verify with `git log --follow audit/committed_criteria.md results/phones_layer_resweep.md`.",
        "",
        f"Steering α={ALPHA}, {METHOD} anonymisation, variant={VARIANT}, seeds={SEEDS}.",
        "",
        "## Figure",
        "",
        f"![Phones layer resweep](figs/phones_layer_resweep/{fig_path.name})",
        "",
        "## Pool",
        "",
        f"- Pool size after target-entity filter: **{pool_size}** prompts.",
        f"- Sources: pronoun-method rows of `data/contrastive_pairs/phones/ood/pii_varying_v1_rich.jsonl` "
        f"(extended to 100 sources for this resweep) plus phone-PHI-bearing rows of "
        f"`data/ood_test/synthetic_clinical/notes_v2_noisy.jsonl`.",
        f"- Sampled per seed: n={N_PROMPTS_PER_SEED} (deterministic shuffle, take first n).",
        "",
        "## Multi-seed result",
        "",
        "| layer | mean drop | std (across seeds) | seed 0 | seed 1 | seed 2 |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for layer in LAYERS:
        a = agg[layer]
        lines.append(
            f"| L{layer:02d} | {a['mean_drop']:.3f} | {a['std_drop']:.3f} | "
            f"{a['per_seed'][0]:.3f} | {a['per_seed'][1]:.3f} | {a['per_seed'][2]:.3f} |"
        )

    lines.extend([
        "",
        "## Per-seed peak detection",
        "",
        f"- Seed 0 peak: L{peaks[0]:02d} (drop = {seed_results[0][peaks[0]]['drop_rate']:.3f})",
        f"- Seed 1 peak: L{peaks[1]:02d} (drop = {seed_results[1][peaks[1]]['drop_rate']:.3f})",
        f"- Seed 2 peak: L{peaks[2]:02d} (drop = {seed_results[2][peaks[2]]['drop_rate']:.3f})",
        f"- Multi-seed peak (mode of per-seed peaks): **L{multi_seed_peak:02d}**",
        f"- Peak-agreement count (seeds within ±1 of multi-seed peak): **{peak_agree_count}/3**",
        "",
        "## Committed cleanness criterion",
        "",
        f"| criterion | threshold | observed | pass? |",
        f"|---|---|---|:---:|",
        f"| peak drop ≥ 0.5 | {CLEANNESS_DROP_MIN} | {cleanness['peak_mean_drop']:.3f} | {'✅' if cleanness['drop_pass'] else '❌'} |",
        f"| ≥2/3 seeds agree on peak ±1 | {CLEANNESS_PEAK_AGREE_MIN}/3 | {peak_agree_count}/3 | {'✅' if cleanness['agree_pass'] else '❌'} |",
        f"| multi-seed std-dev ≤ 0.10 at peak | {CLEANNESS_STD_MAX} | {cleanness['peak_std_drop']:.3f} | {'✅' if cleanness['std_pass'] else '❌'} |",
        "",
        f"## Outcome (per criteria commit §A)",
        "",
        f"**Outcome: {outcome}**",
        "",
        outcome_explanations[outcome],
        "",
    ])

    if outcome == "A1":
        lines.append(
            f"**Recipe action:** phones M3 primary layer updates from L12 (drop=0.13) to "
            f"**L{multi_seed_peak:02d}** (mean drop={cleanness['peak_mean_drop']:.3f}). "
            f"Update [`docs/RESULTS.md`](../docs/RESULTS.md) §1, [`results/M3_week1_summary.md`](M3_week1_summary.md), "
            f"and [`src/privacy_steer_hybrid.py`](../src/privacy_steer_hybrid.py)'s phones hook layer."
        )
        lines.append("")
        lines.append(
            f"**Implication for `main_track_plan.md` Phase 2.1:** the depth-band hypothesis (0–25%) for "
            f"phones inherits the predicted multi-LLM peak ranges (L0–L8 on 8B, L0–L7 on Qwen-7B, "
            f"L0–L8 on Mistral-7B per criteria commit §B)."
        )
    elif outcome == "A2":
        lines.append(
            f"**Recipe action:** phones M3 primary layer updates from L12 (drop=0.13) to "
            f"**L{multi_seed_peak:02d}** (mean drop={cleanness['peak_mean_drop']:.3f}); the structural-vs-"
            f"semantic depth hypothesis is falsified for phones at 1B. The depth-band prediction in "
            f"[`main_track_plan.md`](../project_plan/main_track_plan.md) Phase 2.1 §B narrows to "
            f"addresses + names only; multi-LLM phones-dense work continues with per-model empirical "
            f"layer search (no committed depth band)."
        )
    else:  # A3
        lines.append(
            "**Recipe action:** phones is removed from the abstract's headline contributions. The "
            "phones SAE monosemanticity finding (`results/sae_disentanglement.md`) still stands as a "
            "1B-only interpretability claim. Main-track manuscript abstract narrows to addresses + names; "
            "phones becomes §Limitations and §Future Work. Multi-LLM phones-dense work in Phase 2.1 "
            "is cancelled."
        )
    lines.append("")

    OUT_MD.write_text("\n".join(lines))


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main() -> int:
    print(f"Loading {MODEL_ID}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    analyzer = AnalyzerEngine()

    print("\nCollecting target-filtered phones OOD pool...")
    pool = collect_pool(analyzer)
    print(f"Pool size: {len(pool)}")
    if len(pool) < N_PROMPTS_PER_SEED:
        print(
            f"\nERROR: pool size {len(pool)} < committed n={N_PROMPTS_PER_SEED}.\n"
            f"Criteria commit requires n=100 OOD prompts per seed. Generate more "
            f"phones OOD prompts before running.",
            file=sys.stderr,
        )
        return 2

    print("\nComputing per-prompt-per-layer drops over the full pool (one pass)...")
    drops = compute_pool_drops(model, tok, analyzer, pool)

    # Save the full per-prompt-per-layer drops for reuse / bootstrap.
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with OUT_JSON.open("w") as f:
        json.dump(
            {
                "pool_size": len(pool),
                "n_per_seed": N_PROMPTS_PER_SEED,
                "seeds": SEEDS,
                "drops": [
                    {"prompt": d["prompt"], "vanilla": d["vanilla"], "steered": d["steered"]}
                    for d in drops
                ],
            },
            f,
            indent=2,
            default=str,
        )

    # Per-seed aggregation.
    seed_results: dict[int, dict] = {}
    for seed in SEEDS:
        rng = random.Random(seed)
        indices = list(range(len(pool)))
        rng.shuffle(indices)
        sampled = indices[:N_PROMPTS_PER_SEED]
        seed_results[seed] = aggregate_seed(drops, sampled)
        peak_layer = max(LAYERS, key=lambda l: seed_results[seed][l]["drop_rate"] if l >= 2 else -1)
        print(
            f"  seed {seed}: peak L{peak_layer:02d} drop={seed_results[seed][peak_layer]['drop_rate']:.3f}"
        )

    # Aggregate + outcome detection.
    agg = per_layer_aggregate(seed_results)
    peaks = peak_per_seed(seed_results)
    outcome, cleanness = determine_outcome(agg, peaks)

    print(
        f"\n=== Outcome: {outcome} === "
        f"peak L{cleanness['peak_layer']:02d} mean_drop={cleanness['peak_mean_drop']:.3f} "
        f"std={cleanness['peak_std_drop']:.3f} agree={cleanness['peak_agree_count']}/3"
    )

    fig_path = plot_sweep(agg, peaks, outcome)
    render_report(len(pool), seed_results, agg, peaks, outcome, cleanness, fig_path)
    print(f"\nWrote {OUT_MD.relative_to(ROOT)}")
    print(f"Wrote {fig_path.relative_to(ROOT)}")
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
