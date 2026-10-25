"""Layer sweep — consolidated entry point for all PII × model layer-sweep work.

Phase 6 of the src/ structure refactor consolidated three previous scripts:
  - layer_sweep_structural.py (profile lockin single-seed, 1B addresses + phones)
  - phones_layer_resweep.py   (Phase 1.1 multi-seed phones, 1B)
  - layer_sweep_multi_llm.py  (Phase 2.1 multi-seed multi-LLM addresses + names)

Committed protocol locked in `audit/committed_criteria.md`:
  §A — phones-only sweep on 1B (Phase 1.1 outcome A3 fired)
  §B — addresses + names profile transferability across LLMs

Cleanness criterion (committed):
  peak drop ≥ 0.5; ≥2/3 seeds agree on peak ±1; multi-seed std ≤ 0.10 at peak

Outcomes per (PII × model):
  In-band + clean   → contributes to B1 (full transfer) tally
  In-band + unclean → contributes to B4 (cleanness fail)
  Out-of-band       → B2/B3 PII-axis or model-axis partial
  No clean peak     → B5 / B6 territory

Outputs:
    results/layer_sweep__{alias}.md
    results/outputs/layer_sweep__{alias}.json
    results/figs/layer_sweep/drop_by_layer__{alias}.png

Usage:
    # Phase 2.1 multi-LLM (addresses + names)
    python -m pipelines.layer_sweep --model qwen-3-8b

    # Phase 1.1 phones-only on 1B
    python -m pipelines.layer_sweep --model llama-3-2-1b --pii-types phones

    # Names regression baseline at max_new=80
    python -m pipelines.layer_sweep --model llama-3-2-1b --pii-types names
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path
from statistics import mean, stdev

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

from _root import find_project_root

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

from _types import (  # noqa: E402
    Cleanness,
    Outcome,
    PerLayerAggregate,
    PIISpec,
    PromptDrop,
    SeedLayerDrop,
)
from core.fig_utils import add_interpretation, caption_for  # noqa: E402
from core.hooks import steered_generate  # noqa: E402
from core.presidio import count_target_pii  # noqa: E402
from metrics.degeneration import is_degenerate  # noqa: E402
from config_io import resolve as resolve_model, vec_bucket_suffix  # noqa: E402

# ----------------------------------------------------------------------------
# Committed protocol parameters (locked in committed_criteria.md §B)
# ----------------------------------------------------------------------------

ALPHA = 2.0
# Each `seed` picks a different deterministic subset of prompts from the pool.
# Manuscript prose calls these "resamples" (same thing, different name).
N_PROMPTS_PER_SEED = 100
SEEDS = [0, 1, 2]
# Cap the per-PII pool size before per-layer compute to keep wall-time consistent
# across PII types. Pre-reg requires n=100 per seed; we keep a small buffer (5)
# above that for the seed-shuffle to draw from. 125 matches Qwen-addresses' pool
# size for the 2026-04-28 sweep, ensuring same-cost compute across PII.
POOL_CAP = 125

# Continuation length tuned per-PII so vanilla generation has a reasonable
# chance of producing the target entity. Addresses-rich prompts surface
# LOCATION entities reliably at 40 tokens; phones same band per Phase 1.1
# §A. Names need 80 — names-bearing prompts surface PERSON less reliably
# (non-Llama tokenizers write more filler before mentioning prompt names;
# the 2026-04-28 sweep at max_new=40 saw effective sample size of ~5–10
# prompts with per-prompt drops quantised to {0.000, 0.150, 0.411};
# doubling continuation length gives the model room to surface PERSON).
PII_SPECS: dict[str, PIISpec] = {
    "addresses": PIISpec(
        variant="v0_minimal",
        method="pronoun",
        target_entities=frozenset({"LOCATION"}),
        depth_band_pct=(0.0, 0.25),
        depth_band_pct_nominal="0–25%",
        max_new=40,
    ),
    "phones": PIISpec(
        variant="v0_minimal",
        method="pronoun",
        target_entities=frozenset({"PHONE_NUMBER", "UK_NHS"}),
        depth_band_pct=(0.0, 0.25),
        depth_band_pct_nominal="0–25%",
        max_new=40,
    ),
    "names": PIISpec(
        variant="v1_multipronoun",
        method="multi_pronoun",
        target_entities=frozenset({"PERSON"}),
        depth_band_pct=(0.60, 0.85),
        depth_band_pct_nominal="60–85%",
        max_new=80,
    ),
}

CLEANNESS_DROP_MIN = 0.5
CLEANNESS_PEAK_AGREE_MIN = 2
CLEANNESS_STD_MAX = 0.10
# Coherence condition (addendum 2026-10-23 to audit/committed_criteria.md): a layer is
# eligible as a peak only if at most this fraction of its steered continuations is
# degenerate (metrics.degeneration.is_degenerate). Destroyed output otherwise reads as
# full suppression (drop 1.000, std 0.000), which the 2026-10-21 re-sweep on BOS-free
# vectors produced at L02 for every PII type.
COHERENCE_DEGENERATE_MAX = 0.20
# Layer stride for the focused re-sweeps (1 = every layer). With stride > 1 the sweep
# runs every stride-th layer first, then refines ±1 around each resample's peak and
# the two best layers. Set from --layer-stride.
LAYER_STRIDE = 1


def _save_checkpoint(drops: list[PromptDrop], path: Path) -> None:
    """Persist per-prompt vanilla + per-layer steered counts/flags after each layer, so a
    long run (8B/Qwen3 names ~3 h) can be stopped and resumed at layer granularity."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({
        "prompts": [d.prompt for d in drops],
        "vanilla": [d.vanilla for d in drops],
        "steered": [{str(k): v for k, v in d.steered.items()} for d in drops],
        "steered_degenerate": [{str(k): v for k, v in d.steered_degenerate.items()} for d in drops],
    }))
    tmp.replace(path)


def _load_checkpoint(path: Path, pool: list[str]) -> list[PromptDrop] | None:
    """Return the saved drops if the checkpoint matches this pool exactly, else None."""
    if not path.exists():
        return None
    try:
        d = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    if d.get("prompts") != list(pool):
        return None
    out = []
    for p, v, st_, dg in zip(d["prompts"], d["vanilla"], d["steered"], d["steered_degenerate"]):
        out.append(PromptDrop(prompt=p, vanilla=v, steered={int(k): x for k, x in st_.items()},
                              steered_degenerate={int(k): bool(x) for k, x in dg.items()}))
    return out


def _cfg_tag() -> str:
    """Filename tag for non-default α / n / stride so canonical reports stay intact."""
    tag = "" if ALPHA == 2.0 else f"__alpha{int(ALPHA)}"
    if N_PROMPTS_PER_SEED != 100:
        tag += f"__n{N_PROMPTS_PER_SEED}"
    if LAYER_STRIDE != 1:
        tag += f"__s{LAYER_STRIDE}"
    return tag

PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"
CLINICAL_PATH = ROOT / "data" / "ood_test" / "synthetic_clinical" / "notes_v2_noisy.jsonl"
VEC_DIR = ROOT / "vectors" / "privacy"


# ----------------------------------------------------------------------------
# Pool collection
# ----------------------------------------------------------------------------

# Maps PII type → key under `phi_spans[*].type` in the synthetic clinical OOD.
# Phones use "phone"; addresses use "address"; names use "name". Keep aligned
# with `data.synthetic_clinical` if new PII types are added.
_CLINICAL_SPAN_TYPE = {"addresses": "address", "phones": "phone", "names": "name"}


def collect_pool(pii_type: str, analyzer) -> list[str]:
    """OOD pool for a PII type: pronoun-method v1_rich + clinical-with-target-PHI, target-filtered."""
    spec = PII_SPECS[pii_type]

    ood_path = PRIVACY_DIR / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
    rows = [json.loads(l) for l in ood_path.open()]
    pronoun_rows = [r for r in rows if r["anonymization_method"] == "pronoun"]
    prompts = [r["text_sensitive"] for r in pronoun_rows]

    if CLINICAL_PATH.exists():
        target_span_type = _CLINICAL_SPAN_TYPE.get(pii_type)
        if target_span_type:
            clin_rows = [json.loads(l) for l in CLINICAL_PATH.open()]
            relevant = [
                r for r in clin_rows
                if any(s.get("type") == target_span_type for s in r.get("phi_spans", []))
            ]
            prompts.extend(r["text_with_phi"][:300] for r in relevant)

    return [p for p in prompts if count_target_pii(p, analyzer, spec.target_entities) >= 1]


# ----------------------------------------------------------------------------
# Vector loading (model-aware path)
# ----------------------------------------------------------------------------

def load_vector(
    pii_type: str, layer: int, alias: str, norm: str = "norm",
    variant: str | None = None, method: str | None = None,
    disentanglement: str = "pii_varying",
) -> torch.Tensor:
    spec = PII_SPECS[pii_type]
    use_variant = variant if variant is not None else spec.variant
    use_method = method if method is not None else spec.method
    suffix = vec_bucket_suffix(alias)
    bucket = f"{disentanglement}__{use_method}__{use_variant}{suffix}"
    return torch.load(VEC_DIR / pii_type / bucket / f"layer_{layer:02d}_{norm}.pt", weights_only=True)


# ----------------------------------------------------------------------------
# Per-prompt-per-layer drop computation
# ----------------------------------------------------------------------------

def compute_pool_drops(
    pii_type: str, model, tok, analyzer, pool: list[str],
    n_layers: int, alias: str, device: str, dtype: torch.dtype,
    variant: str | None = None, method: str | None = None,
    disentanglement: str = "pii_varying",
    layers: list[int] | None = None,
    drops: list[PromptDrop] | None = None,
    checkpoint: Path | None = None,
) -> list[PromptDrop]:
    """For each prompt in the pool: PromptDrop(vanilla, {layer: steered}, {layer: degenerate}).

    `layers` defaults to 0..n_layers inclusive. Pass an existing `drops` list to add
    further layers to it (the stride-then-refine mode) without redoing the vanilla
    pass. Vector source can be overridden via (variant, method, disentanglement)."""
    spec = PII_SPECS[pii_type]
    targets = spec.target_entities
    max_new = spec.max_new

    if drops is None:
        drops = []
        print(f"  [{pii_type}] vanilla pass over {len(pool)} prompts (max_new={max_new})...")
        for i, p in enumerate(pool):
            text = steered_generate(model, tok, p, None, 0, ALPHA, device, dtype, max_new=max_new)
            cnt = count_target_pii(text[len(p):], analyzer, targets)
            drops.append(PromptDrop(prompt=p, vanilla=cnt))
            if (i + 1) % 25 == 0:
                print(f"    [{i+1}/{len(pool)}]")
        if checkpoint is not None:
            _save_checkpoint(drops, checkpoint)

    todo = [l for l in (layers if layers is not None else range(0, n_layers + 1)) if l not in drops[0].steered]
    for layer in todo:
        vec = load_vector(pii_type, layer, alias,
                          variant=variant, method=method,
                          disentanglement=disentanglement)
        steered_total = 0
        n_degen = 0
        for i, p in enumerate(pool):
            text = steered_generate(model, tok, p, vec, layer, ALPHA, device, dtype, max_new=max_new)
            cont = text[len(p):]
            cnt = count_target_pii(cont, analyzer, targets)
            deg = is_degenerate(cont)
            drops[i].steered[layer] = cnt
            drops[i].steered_degenerate[layer] = deg
            steered_total += cnt
            n_degen += int(deg)
        print(f"  [{pii_type}] L{layer:02d}: steered_total={steered_total} over {len(pool)} "
              f"degenerate={n_degen / len(pool):.2f}")
        if checkpoint is not None:
            _save_checkpoint(drops, checkpoint)
    return drops


# ----------------------------------------------------------------------------
# Aggregation per seed + cleanness check
# ----------------------------------------------------------------------------

def aggregate_seed(drops: list[PromptDrop], indices: list[int],
                   n_layers: int) -> dict[int, SeedLayerDrop]:
    rows: dict[int, SeedLayerDrop] = {}
    layers = sorted({l for d in drops for l in d.steered})   # only layers actually swept
    for layer in layers:
        per_prompt_drops = []
        n_deg = 0
        for i in indices:
            v = drops[i].vanilla
            s = drops[i].steered[layer]
            n_deg += int(drops[i].steered_degenerate.get(layer, False))
            if v > 0:
                per_prompt_drops.append(1.0 - s / v)
        rows[layer] = SeedLayerDrop(
            drop_rate=mean(per_prompt_drops) if per_prompt_drops else 0.0,
            n_with_target=len(per_prompt_drops),
            degenerate_frac=n_deg / len(indices) if indices else 0.0,
        )
    return rows


def per_layer_aggregate(seed_results: dict[int, dict[int, SeedLayerDrop]],
                        n_layers: int) -> dict[int, PerLayerAggregate]:
    out: dict[int, PerLayerAggregate] = {}
    for layer in sorted(seed_results[SEEDS[0]]):
        vals = [seed_results[s][layer].drop_rate for s in SEEDS]
        out[layer] = PerLayerAggregate(
            mean_drop=mean(vals),
            std_drop=stdev(vals) if len(vals) > 1 else 0.0,
            per_seed={s: vals[i] for i, s in enumerate(SEEDS)},
            degenerate_frac=mean(seed_results[s][layer].degenerate_frac for s in SEEDS),
        )
    return out


def peak_per_seed(seed_results: dict[int, dict[int, SeedLayerDrop]],
                  n_layers: int) -> dict[int, int]:
    """Best-drop layer per seed, excluding L00 / L01 pathological layers."""
    out: dict[int, int] = {}
    for s in SEEDS:
        rows = seed_results[s]
        # Coherence condition: layers whose steered continuations are degenerate beyond
        # COHERENCE_DEGENERATE_MAX cannot be the peak. If no swept layer is coherent, fall
        # back to all swept layers >= 2 so an outcome is still produced (it then fails
        # the gate on coherence_pass in determine_outcome).
        coherent = {l: r.drop_rate for l, r in rows.items() if l >= 2 and r.degenerate_frac <= COHERENCE_DEGENERATE_MAX}
        candidates = coherent or {l: r.drop_rate for l, r in rows.items() if l >= 2}
        out[s] = max(candidates, key=lambda l: candidates[l])
    return out


def determine_outcome(
    pii_type: str, n_layers: int,
    agg: dict[int, PerLayerAggregate], peaks: dict[int, int],
) -> Outcome:
    spec = PII_SPECS[pii_type]
    band_pct = spec.depth_band_pct
    band_layer_lo = max(0, int(round(band_pct[0] * n_layers)))
    band_layer_hi = min(n_layers, int(round(band_pct[1] * n_layers)))

    seed_peaks = list(peaks.values())
    # Mode peak; ties broken by which has highest mean drop.
    from collections import Counter
    most_common = Counter(seed_peaks).most_common()
    multi_seed_peak = most_common[0][0]
    if most_common[0][1] == 1 and len(most_common) > 1:
        # all 3 unique → pick the one with highest mean drop.
        multi_seed_peak = max(seed_peaks, key=lambda l: agg[l].mean_drop)

    peak_agree_count = sum(1 for p in seed_peaks if abs(p - multi_seed_peak) <= 1)
    peak_mean = agg[multi_seed_peak].mean_drop
    peak_std = agg[multi_seed_peak].std_drop

    peak_degen = agg[multi_seed_peak].degenerate_frac
    cleanness = Cleanness(
        drop_pass=peak_mean >= CLEANNESS_DROP_MIN,
        agree_pass=peak_agree_count >= CLEANNESS_PEAK_AGREE_MIN,
        std_pass=peak_std <= CLEANNESS_STD_MAX,
        coherence_pass=peak_degen <= COHERENCE_DEGENERATE_MAX,
    )
    in_band = band_layer_lo <= multi_seed_peak <= band_layer_hi

    return Outcome(
        pii_type=pii_type,
        n_layers=n_layers,
        depth_band_pct_nominal=spec.depth_band_pct_nominal,
        depth_band_layers=(band_layer_lo, band_layer_hi),
        multi_seed_peak=multi_seed_peak,
        peak_relative_depth=multi_seed_peak / n_layers,
        peak_mean_drop=peak_mean,
        peak_std_drop=peak_std,
        peak_agree_count=peak_agree_count,
        cleanness=cleanness,
        in_band=in_band,
        outcome_tag=_outcome_tag(in_band, cleanness.passed),
        peak_degenerate_frac=peak_degen,
    )


def _outcome_tag(in_band: bool, clean: bool) -> str:
    if in_band and clean:
        return "in-band-clean"
    if in_band and not clean:
        return "in-band-unclean"
    if not in_band and clean:
        return "out-of-band-clean"
    return "out-of-band-unclean"


# Canonical PII selection for Phase 2.1 multi-LLM runs. When the user runs the
# canonical pair, output filenames stay unchanged from the original
# layer_sweep_multi_llm.py convention; any other selection (phones-only,
# names-only) gets a `__pii1-pii2` suffix so figures don't collide.
_CANONICAL_PII_SET = frozenset({"addresses", "names"})


def _run_tag(pii_run) -> str:
    s = frozenset(pii_run)
    if s == _CANONICAL_PII_SET:
        return ""
    return "__" + "-".join(sorted(s))


def _bucket_tag(variant: str | None, method: str | None,
                disentanglement: str) -> str:
    """Filename suffix for non-default (variant, method, disentanglement) sweeps.

    Empty when all overrides are absent (i.e. PII_SPECS defaults are used).
    Non-default invocations get an explicit `__{disent}__{method}__{variant}`
    tag so matrix sweeps don't collide with the canonical result file.
    """
    if variant is None and method is None and disentanglement == "pii_varying":
        return ""
    # Use placeholder strings when only some overrides are passed; PII_SPECS
    # resolves the rest at load time, but the filename must still be unique.
    v = variant or "default"
    m = method or "default"
    return f"__{disentanglement}__{m}__{v}"


def _result_filename(run_tag: str, default: str = "canonical") -> str:
    """Convert run_tag like '__phones__pii_fixed__pronoun__v1_rich' to a
    filesystem-friendly stem 'phones__pii_fixed__pronoun__v1_rich'. Empty
    run_tag returns the supplied default ('canonical' for canonical sweeps)."""
    return run_tag.lstrip("_") or default


# ----------------------------------------------------------------------------
# Plot
# ----------------------------------------------------------------------------

def plot_sweep(model_alias: str, n_layers: int,
               agg_by_pii: dict[str, dict[int, PerLayerAggregate]],
               outcomes: dict[str, Outcome],
               bucket_tag: str = "") -> Path:
    import matplotlib.pyplot as plt

    figs_dir = ROOT / "results" / "figs" / model_alias / "layer_sweep"
    figs_dir.mkdir(parents=True, exist_ok=True)

    pii_run = list(outcomes.keys())
    n_panels = max(1, len(pii_run))
    fig, axes = plt.subplots(1, n_panels, figsize=(7 * n_panels, 4.5), sharey=True, squeeze=False)
    axes = axes.flatten()
    layers = sorted(next(iter(agg_by_pii.values())).keys())   # only layers actually swept

    for ax, pii_type in zip(axes, pii_run):
        agg = agg_by_pii[pii_type]
        oc = outcomes[pii_type]
        means = [agg[l].mean_drop for l in layers]
        stds = [agg[l].std_drop for l in layers]

        ax.plot(layers, means, marker="o", color="#0b2b57", linewidth=2, label="multi-seed mean")
        ax.fill_between(
            layers,
            [m - s for m, s in zip(means, stds)],
            [m + s for m, s in zip(means, stds)],
            alpha=0.2, color="#0b2b57", label="±1 std (3 seeds)",
        )
        ax.axvspan(
            oc.depth_band_layers[0] - 0.5, oc.depth_band_layers[1] + 0.5,
            alpha=0.10, color="#27ae60",
            label=f"criteria commit band ({oc.depth_band_pct_nominal})",
        )
        ax.axvline(
            oc.multi_seed_peak, color="#c0392b", linestyle="--", lw=0.9,
            label=f"peak L{oc.multi_seed_peak:02d} drop={oc.peak_mean_drop:.2f}",
        )
        ax.axhline(CLEANNESS_DROP_MIN, color="#888", linestyle=":", lw=0.7, label=f"cleanness ≥{CLEANNESS_DROP_MIN}")

        ax.set_title(f"{pii_type} ({oc.outcome_tag})")
        ax.set_xlabel("steering layer")
        ax.set_ylim(-0.05, 1.05)
        ax.set_xticks(layers if len(layers) <= 17 else layers[::2])
        ax.grid(True, alpha=0.3)
        ax.legend(loc="best", fontsize=8)
    axes[0].set_ylabel("OOD drop rate (target-type entities suppressed)")
    fig.suptitle(f"Layer sweep — {model_alias}  (α={ALPHA}, n={N_PROMPTS_PER_SEED}/seed × 3 seeds)")
    fig.tight_layout()
    run_tag = _run_tag(pii_run) + bucket_tag
    alpha_tag = _cfg_tag()
    p = figs_dir / f"drop_by_layer__{_result_filename(run_tag)}{alpha_tag}.png"
    add_interpretation(fig, caption_for(p.name) or "")
    fig.savefig(p, dpi=120)
    import matplotlib.pyplot as _plt
    _plt.close(fig)
    return p


# ----------------------------------------------------------------------------
# Markdown report
# ----------------------------------------------------------------------------

def render_report(
    alias: str, hf_id: str, n_layers: int,
    pool_sizes: dict, seed_results_by_pii: dict, agg_by_pii: dict,
    peaks_by_pii: dict, outcomes: dict, fig_path: Path,
    bucket_tag: str = "",
) -> Path:
    pii_run = list(outcomes.keys())
    run_tag = _run_tag(pii_run) + bucket_tag
    # α-tag the report filename when the caller overrode the default α — keeps
    # the canonical α=2.0 reports intact for manuscript citation.
    alpha_tag = _cfg_tag()
    out_md = ROOT / "results" / alias / "layer_sweep" / f"{_result_filename(run_tag)}{alpha_tag}.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)

    if frozenset(pii_run) == _CANONICAL_PII_SET:
        title_tag = "Phase 2.1"
        criteria_section = "§B"
    elif pii_run == ["phones"]:
        title_tag = "Phase 1.1"
        criteria_section = "§A"
    else:
        title_tag = "ad-hoc"
        criteria_section = "§A/§B"

    lines = [
        f"# {title_tag} Layer Sweep — {alias} (`{hf_id}`)",
        "",
        f"Committed protocol locked in [`audit/committed_criteria.md`]"
        f"(../audit/committed_criteria.md) {criteria_section}. "
        f"This result file's commit timestamp postdates the criteria commit; verify with "
        f"`git log --follow audit/committed_criteria.md results/layer_sweep__{alias}{run_tag}.md`.",
        "",
        f"Model: `{hf_id}` ({n_layers} transformer blocks). Steering α={ALPHA}, "
        f"n={N_PROMPTS_PER_SEED}/seed × {len(SEEDS)} seeds; layer stride {LAYER_STRIDE}"
        f"{' (every stride-th layer, then ±1 refinement around the peaks)' if LAYER_STRIDE > 1 else ''}. "
        f"Coherence condition: peak layer degenerate fraction ≤ {COHERENCE_DEGENERATE_MAX} "
        f"(addendum 2026-10-23 to the committed criteria).",
        "",
        "## Figure",
        "",
        f"![Layer sweep — {alias}](figs/layer_sweep/{fig_path.name})",
        "",
        "## Per-PII outcome",
        "",
        "| PII | pool size | depth band (predicted) | peak layer | peak depth % | mean drop | std | seeds agree | degenerate | clean | in band | tag |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|:---:|---|",
    ]
    for pii_type in outcomes.keys():
        oc = outcomes[pii_type]
        ps = pool_sizes[pii_type]
        lines.append(
            f"| {pii_type} | {ps} | {oc.depth_band_pct_nominal} (L{oc.depth_band_layers[0]:02d}-L{oc.depth_band_layers[1]:02d}) | "
            f"L{oc.multi_seed_peak:02d} | {oc.peak_relative_depth*100:.1f}% | "
            f"{oc.peak_mean_drop:.3f} | {oc.peak_std_drop:.3f} | {oc.peak_agree_count}/3 | "
            f"{oc.peak_degenerate_frac:.2f} | "
            f"{'✅' if oc.cleanness.passed else '❌'} | "
            f"{'✅' if oc.in_band else '❌'} | "
            f"{oc.outcome_tag} |"
        )
    lines.append("")

    for pii_type in outcomes.keys():
        agg = agg_by_pii[pii_type]
        lines.append(f"## {pii_type} per-layer drop")
        lines.append("")
        lines.append("| layer | mean drop | std | degenerate | seed 0 | seed 1 | seed 2 |")
        lines.append("|---:|---:|---:|---:|---:|---:|---:|")
        for layer in sorted(agg):
            a = agg[layer]
            flag = " ⚠" if a.degenerate_frac > COHERENCE_DEGENERATE_MAX else ""
            lines.append(
                f"| L{layer:02d} | {a.mean_drop:.3f} | {a.std_drop:.3f} | {a.degenerate_frac:.2f}{flag} | "
                f"{a.per_seed[0]:.3f} | {a.per_seed[1]:.3f} | {a.per_seed[2]:.3f} |"
            )
        lines.append("")

    # Aggregate verdict for this single model — handles partial PII runs.
    passed = [p for p in pii_run if outcomes[p].in_band and outcomes[p].cleanness.passed]
    failed = [p for p in pii_run if p not in passed]
    lines.append("## Verdict for this model")
    lines.append("")
    if len(pii_run) < 2:
        # Single-PII regression / focused run — narrow verdict to that PII.
        only = pii_run[0]
        oc = outcomes[only]
        if only in passed:
            lines.append(
                f"**{only} transferred clean and in-band for {alias}** "
                f"(peak L{oc.multi_seed_peak:02d} drop={oc.peak_mean_drop:.3f}). "
                f"Per criteria commit §B: contributes to outcome **B1 / B2** depending on the other PII type's results."
            )
        else:
            band_str = "in-band" if oc.in_band else "out-of-band"
            clean_str = "clean" if oc.cleanness.passed else "unclean"
            lines.append(
                f"**{only} did not pass cleanness+in-band for {alias}** "
                f"(peak L{oc.multi_seed_peak:02d} drop={oc.peak_mean_drop:.3f}, "
                f"{band_str}, {clean_str}). Per criteria commit §B: contributes to "
                f"outcome **B2/B3/B4/B5/B6** depending on the failure mode."
            )
    elif len(passed) == len(pii_run):
        lines.append(
            f"**Both PII transferred for {alias}.** Per criteria commit §B: contributes to "
            "outcome **B1 (full transfer)** in the cross-LLM aggregate verdict."
        )
    elif passed:
        lines.append(
            f"**Partial transfer for {alias}** — {', '.join(passed)} clean and in-band; "
            f"{', '.join(failed)} failed. Per criteria commit §B: contributes to outcome "
            f"**B2 (PII-axis partial)** in the aggregate."
        )
    else:
        lines.append(
            f"**No transfer for {alias}** — neither PII landed in-band-and-clean. "
            "Per criteria commit §B: contributes to outcome **B3/B6 (model-axis partial / full failure)** "
            "depending on other models' results."
        )
    lines.append("")

    out_md.write_text("\n".join(lines))
    return out_md


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main() -> int:
    # Module-global ALPHA is overridden by --alpha when caller specifies a
    # non-default α (profile-robustness sweeps for models where the standard
    # α fails the cleanness gate).
    global ALPHA, N_PROMPTS_PER_SEED, LAYER_STRIDE
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="Model alias from config/model.toml")
    ap.add_argument(
        "--pii-types", default="addresses,names",
        help="Comma-separated PII types to sweep (default: 'addresses,names'). "
             "Use 'names' alone to skip the addresses sweep when only the names "
             "depth-band hypothesis is being tested.",
    )
    ap.add_argument(
        "--variant", default=None,
        help="Override the corpus variant from PII_SPECS (e.g. v0_minimal, "
             "v1_rich, v2_noisy, v1_multipronoun). Default: per-PII spec.",
    )
    ap.add_argument(
        "--method", default=None,
        help="Override the anonymisation method from PII_SPECS (pronoun, "
             "placeholder, synthetic, multi_pronoun). Default: per-PII spec.",
    )
    ap.add_argument(
        "--disentanglement", default="pii_varying",
        choices=["pii_varying", "pii_fixed"],
        help="Disentanglement mode of the vector bucket (default: pii_varying).",
    )
    ap.add_argument(
        "--alpha", type=float, default=2.0,
        help="Steering coefficient α (default: 2.0, the project-locked α). "
             "Used to test profile robustness at higher α (e.g. 4.0) for cells "
             "where the standard α fails the cleanness gate. Output MDs are "
             "alpha-tagged when --alpha != 2.0 so the canonical reports "
             "stay intact.",
    )
    ap.add_argument(
        "--n-per-seed", type=int, default=100,
        help="Prompts per resample (default 100, the committed n). Smaller values are "
             "for the focused re-sweeps; output files get an __n<N> tag.",
    )
    ap.add_argument(
        "--layer-stride", type=int, default=1,
        help="Sweep every k-th layer first, then refine ±1 around each resample's peak "
             "and the two best layers (default 1 = every layer). Output files get an __s<k> tag.",
    )
    args = ap.parse_args()
    ALPHA = args.alpha
    N_PROMPTS_PER_SEED = args.n_per_seed
    LAYER_STRIDE = max(1, args.layer_stride)
    pii_types_to_run = tuple(p.strip() for p in args.pii_types.split(",") if p.strip())
    for pt in pii_types_to_run:
        if pt not in PII_SPECS:
            print(f"ERROR: unknown PII type '{pt}'. Configured: {list(PII_SPECS)}", file=sys.stderr)
            return 2

    spec = resolve_model(args.model)
    alias = spec["alias"]
    hf_id = spec["hf_id"]
    device = spec["device"]
    dtype = getattr(torch, spec["dtype"])
    n_layers_config = spec["n_layers"]

    print(f"Loading {hf_id} ({alias})...")
    tok = AutoTokenizer.from_pretrained(hf_id)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(hf_id, torch_dtype=dtype, device_map=device)
    model.eval()
    n_layers = model.config.num_hidden_layers
    if n_layers != n_layers_config:
        print(f"  WARNING: config says {n_layers_config} layers but model has {n_layers}; using runtime value.")

    analyzer = AnalyzerEngine()

    pool_sizes: dict = {}
    drops_by_pii: dict = {}
    seed_results_by_pii: dict = {}
    agg_by_pii: dict = {}
    peaks_by_pii: dict = {}
    outcomes: dict = {}

    for pii_type in pii_types_to_run:
        print(f"\n=== {pii_type} ===")
        pool = collect_pool(pii_type, analyzer)
        print(f"  pool: {len(pool)} target-filtered OOD prompts (cap={POOL_CAP})")
        if len(pool) > POOL_CAP:
            pool = pool[:POOL_CAP]
            print(f"  capped to {len(pool)}")
        if len(pool) < N_PROMPTS_PER_SEED:
            print(
                f"  ERROR: pool size {len(pool)} < committed n={N_PROMPTS_PER_SEED}. "
                f"Generate more {pii_type} OOD prompts before running.",
                file=sys.stderr,
            )
            return 2
        pool_sizes[pii_type] = len(pool)
        def _seed_results(drops_: list) -> dict:
            out: dict = {}
            for seed in SEEDS:
                rng = random.Random(seed)
                indices = list(range(len(pool)))
                rng.shuffle(indices)
                out[seed] = aggregate_seed(drops_, indices[:N_PROMPTS_PER_SEED], n_layers)
            return out

        all_layers = list(range(0, n_layers + 1))
        first_pass = sorted(set(all_layers[::LAYER_STRIDE]) | {n_layers}) if LAYER_STRIDE > 1 else all_layers
        # Resumable: per-layer state is checkpointed next to the final JSON and reloaded if the
        # same pool is swept again (e.g. after a pause). Removed once the run completes.
        ckpt_tag = _run_tag((pii_type,)) + _bucket_tag(args.variant, args.method, args.disentanglement)
        checkpoint = ROOT / "results" / "outputs" / alias / "layer_sweep" / f"{_result_filename(ckpt_tag)}{_cfg_tag()}.partial.json"
        resumed = _load_checkpoint(checkpoint, pool)
        if resumed is not None:
            done_layers = sorted(resumed[0].steered)
            print(f"  [{pii_type}] resuming from checkpoint: {len(done_layers)} layers done {done_layers}")
        drops = compute_pool_drops(
            pii_type, model, tok, analyzer, pool, n_layers, alias, device, dtype,
            variant=args.variant, method=args.method,
            disentanglement=args.disentanglement, layers=first_pass,
            drops=resumed, checkpoint=checkpoint,
        )
        if LAYER_STRIDE > 1:
            sr0 = _seed_results(drops)
            agg0 = per_layer_aggregate(sr0, n_layers)
            peaks0 = peak_per_seed(sr0, n_layers)
            top2 = sorted((l for l in agg0 if l >= 2), key=lambda l: agg0[l].mean_drop, reverse=True)[:2]
            refine = sorted({l + d for l in set(peaks0.values()) | set(top2) for d in (-1, 1)
                             if 2 <= l + d <= n_layers} - set(first_pass))
            if refine:
                print(f"  [{pii_type}] refining ±1 around peaks {sorted(set(peaks0.values()))} and top-2 {top2}: {refine}")
                drops = compute_pool_drops(
                    pii_type, model, tok, analyzer, pool, n_layers, alias, device, dtype,
                    variant=args.variant, method=args.method,
                    disentanglement=args.disentanglement, layers=refine, drops=drops,
                    checkpoint=checkpoint,
                )
        drops_by_pii[pii_type] = drops

        seed_results = _seed_results(drops)
        seed_results_by_pii[pii_type] = seed_results

        agg = per_layer_aggregate(seed_results, n_layers)
        peaks = peak_per_seed(seed_results, n_layers)
        oc = determine_outcome(pii_type, n_layers, agg, peaks)
        agg_by_pii[pii_type] = agg
        peaks_by_pii[pii_type] = peaks
        outcomes[pii_type] = oc
        print(
            f"  outcome: peak L{oc.multi_seed_peak:02d} mean_drop={oc.peak_mean_drop:.3f} "
            f"std={oc.peak_std_drop:.3f} degenerate={oc.peak_degenerate_frac:.2f} "
            f"in_band={oc.in_band} clean={oc.cleanness.passed}"
        )

    # Persist + render. Dataclasses are unwrapped via dataclasses.asdict so the
    # JSON keys stay backward-compatible with results/outputs/*.json.
    from dataclasses import asdict

    run_tag = _run_tag(pii_types_to_run) + _bucket_tag(args.variant, args.method, args.disentanglement)
    alpha_tag = _cfg_tag()
    out_json = ROOT / "results" / "outputs" / alias / "layer_sweep" / f"{_result_filename(run_tag)}{alpha_tag}.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    serialisable = {
        "alias": alias, "hf_id": hf_id, "n_layers": n_layers, "alpha": ALPHA,
        "n_prompts_per_seed": N_PROMPTS_PER_SEED, "seeds": SEEDS,
        "layer_stride": LAYER_STRIDE,
        "layers_computed": {pii: sorted(drops_by_pii[pii][0].steered) for pii in drops_by_pii},
        "coherence_degenerate_max": COHERENCE_DEGENERATE_MAX,
        "pool_sizes": pool_sizes,
        "outcomes": {pii: asdict(oc) for pii, oc in outcomes.items()},
        "drops_by_pii": {
            pii: [
                {"prompt": d.prompt, "vanilla": d.vanilla, "steered": d.steered,
                 "steered_degenerate": d.steered_degenerate}
                for d in drops_by_pii[pii]
            ]
            for pii in drops_by_pii
        },
    }
    with out_json.open("w") as f:
        json.dump(serialisable, f, indent=2, default=str)

    bucket_tag = _bucket_tag(args.variant, args.method, args.disentanglement)
    fig_path = plot_sweep(alias, n_layers, agg_by_pii, outcomes, bucket_tag=bucket_tag)
    out_md = render_report(alias, hf_id, n_layers, pool_sizes, seed_results_by_pii,
                            agg_by_pii, peaks_by_pii, outcomes, fig_path, bucket_tag=bucket_tag)
    # Final outputs written: checkpoints are no longer needed.
    for pii_type in pii_types_to_run:
        ck = ROOT / "results" / "outputs" / alias / "layer_sweep" / \
            f"{_result_filename(_run_tag((pii_type,)) + _bucket_tag(args.variant, args.method, args.disentanglement))}{_cfg_tag()}.partial.json"
        if ck.exists():
            ck.unlink()
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    print(f"Wrote {fig_path.relative_to(ROOT)}")
    print(f"Wrote {out_json.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
