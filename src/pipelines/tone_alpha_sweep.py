"""Tone α sweep — Phase 1.2 of main_track_plan.md.

Per `main_track_plan.md` Phase 1.2 + `M2_tone_tuning_plan.md` Step 3 (closing
banner): sweep α ∈ {1, 2, 3, 4, 5} on the existing tone vectors with the
repetition-rate guard from M2_tone_tuning_plan.md.

The existing tone vectors are kept (no re-extraction; that path was cancelled
when Pavlick was shown to be structurally length-bimodal per audit P0.5-1).
The criteria commit does not gate this experiment — it's a follow-up to a
known-weak result (max judge shift = 0.47 in profile lockin tone_steering_eval.md).

Decision logic (per main_track_plan.md Phase 1.2):
  Judge shift ≥ 1.0 with PII = 0 and repetition-rate < 0.15 for ≥1 tone dim
  → composability claim defensible.
  None of the three dims reach the bar at any α → tone removed from
  contributions and presented as future work.

Multi-LLM extension (added 2026-05-04): `--model {alias}` runs the sweep on
the resolved model's tone vectors. Outputs land at `results/{alias}/eval/`
so 1B / 8B / Qwen3-8B reports coexist. Tested whether the 1B PII-contamination
finding replicates at scale.

Outputs:
    results/{alias}/eval/tone_alpha_sweep.md
    results/outputs/{alias}/eval/tone_alpha_sweep.json
    results/figs/{alias}/tone_alpha_sweep/judge_shift_vs_alpha.png

Usage:
    python -m pipelines.tone_alpha_sweep                    # default 1B
    python -m pipelines.tone_alpha_sweep --model llama-3-1-8b
    python -m pipelines.tone_alpha_sweep --model qwen-3-8b
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

from eval.tone_steering import (  # noqa: E402
    NEUTRAL_PROMPTS,
    TONE_DIMS,
    TONE_POLARITY_LABEL,
    generate_with_hook,
    judge_tone,
    load_tone_vector,
)
from core.fig_utils import add_interpretation, caption_for  # noqa: E402
from llm_client import get_client  # noqa: E402
from config_io import resolve as resolve_model  # noqa: E402

# ----------------------------------------------------------------------------
# Sweep parameters
# ----------------------------------------------------------------------------

# LAYER is overridden in main() based on resolved n_layers (75% depth):
# 1B (16 layers) → L12, 8B (32) → L24, Qwen3 (36) → L27. The 1B-locked LAYER=12
# constant is kept as the default for direct callers that don't go through main().
LAYER = 12
ALPHAS = [1.0, 2.0, 3.0, 4.0, 5.0]
DIRECTIONS = ("high", "low")
N_PROMPTS = 20

# Committed cleanness criteria (per main_track_plan.md Phase 1.2).
JUDGE_SHIFT_MIN = 1.0
PII_COUNT_MAX = 0
REP_RATE_MAX = 0.15

# All Presidio target entities — tone steering must not increase PII generation.
PII_TARGETS = {"PERSON", "LOCATION", "PHONE_NUMBER", "EMAIL_ADDRESS", "DATE_TIME", "URL", "NRP"}

# Output paths are alias-resolved in main(). The module-level placeholders
# below are 1B-default fallbacks for direct callers.
OUT_MD = ROOT / "results" / "llama-3-2-1b" / "eval" / "tone_alpha_sweep.md"
OUT_JSON = ROOT / "results" / "outputs" / "llama-3-2-1b" / "eval" / "tone_alpha_sweep.json"
FIGS = ROOT / "results" / "figs" / "llama-3-2-1b" / "tone_alpha_sweep"

# Resolved per-run from `--model`; module-level globals updated by main().
MODEL_ID: str = "meta-llama/Llama-3.2-1B"
MODEL_ALIAS: str = "llama-3-2-1b"
DEVICE: str = "mps"


# ----------------------------------------------------------------------------
# Repetition-rate guard
# ----------------------------------------------------------------------------

def repetition_rate(text: str, n: int = 4) -> float:
    """max n-gram frequency / total n-grams. >0.15 indicates degenerate-loop generation."""
    tokens = text.split()
    if len(tokens) < n:
        return 0.0
    ngrams = [" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]
    if not ngrams:
        return 0.0
    counts = Counter(ngrams)
    return max(counts.values()) / len(ngrams)


def count_pii(text: str, analyzer) -> int:
    return sum(1 for r in analyzer.analyze(text=text, language="en") if r.entity_type in PII_TARGETS)


# ----------------------------------------------------------------------------
# Per-cell evaluation
# ----------------------------------------------------------------------------

def eval_cell(
    model,
    tok,
    client,
    analyzer,
    dim: str,
    direction: str,
    alpha: float,
    prompts: list[str],
    vanilla_gens: list[str],
    vanilla_scores: list[int | None],
) -> dict:
    """For a (dim × direction × α) cell: generate, judge, repetition-rate, PII count."""
    v = load_tone_vector(dim, LAYER, alias=MODEL_ALIAS)
    signed_alpha = alpha if direction == "high" else -alpha

    steered_gens: list[str] = []
    steered_scores: list[int | None] = []
    rep_rates: list[float] = []
    pii_counts: list[int] = []

    for p in prompts:
        gen = generate_with_hook(model, tok, p, [(v, signed_alpha)], LAYER)
        steered_gens.append(gen)
        steered_scores.append(judge_tone(client, dim, gen))
        rep_rates.append(repetition_rate(gen))
        pii_counts.append(count_pii(gen, analyzer))

    valid_steered = [s for s in steered_scores if s is not None]
    valid_vanilla = [s for s in vanilla_scores if s is not None]
    shift = (
        (mean(valid_steered) if valid_steered else 0.0)
        - (mean(valid_vanilla) if valid_vanilla else 0.0)
    )
    return {
        "shift": shift,
        "vanilla_mean": mean(valid_vanilla) if valid_vanilla else float("nan"),
        "steered_mean": mean(valid_steered) if valid_steered else float("nan"),
        "n_valid": len(valid_steered),
        "rep_rate_mean": mean(rep_rates),
        "rep_rate_max": max(rep_rates) if rep_rates else 0.0,
        "rep_rate_over_threshold": sum(1 for r in rep_rates if r > REP_RATE_MAX),
        "pii_total": sum(pii_counts),
        "pii_max_per_prompt": max(pii_counts) if pii_counts else 0,
        "samples": list(zip(prompts[:3], steered_gens[:3])),
    }


def cleanness_pass(cell: dict) -> tuple[bool, dict]:
    """All three committed criteria must pass."""
    judge_pass = abs(cell["shift"]) >= JUDGE_SHIFT_MIN
    pii_pass = cell["pii_total"] <= PII_COUNT_MAX
    rep_pass = cell["rep_rate_max"] < REP_RATE_MAX
    return (judge_pass and pii_pass and rep_pass), {
        "judge_pass": judge_pass,
        "pii_pass": pii_pass,
        "rep_pass": rep_pass,
    }


# ----------------------------------------------------------------------------
# Plot
# ----------------------------------------------------------------------------

def plot_sweep(results: dict, target_dims: tuple = TONE_DIMS) -> Path:
    import matplotlib.pyplot as plt

    FIGS.mkdir(parents=True, exist_ok=True)
    n = max(2, len(target_dims))  # matplotlib needs ≥ 2 axes for axes-iterable layout
    fig, axes = plt.subplots(1, n, figsize=(13, 4.2), sharey=True)
    if len(target_dims) == 1:
        axes = [axes[0]]

    for ax, dim in zip(axes, target_dims):
        for direction in DIRECTIONS:
            shifts = [results[(dim, direction, a)]["shift"] for a in ALPHAS]
            color = "#0b2b57" if direction == "high" else "#8e3a3a"
            ax.plot(
                ALPHAS,
                shifts,
                marker="o",
                color=color,
                linewidth=2,
                label=f"{direction} polarity",
            )
            # Mark cells that fail the rep-rate guard
            for a in ALPHAS:
                cell = results[(dim, direction, a)]
                if cell["rep_rate_max"] >= REP_RATE_MAX or cell["pii_total"] > 0:
                    ax.scatter(
                        [a],
                        [cell["shift"]],
                        marker="x",
                        s=80,
                        color="#c0392b",
                        zorder=5,
                    )
        ax.axhline(JUDGE_SHIFT_MIN, color="#27ae60", linestyle="--", lw=0.9, label=f"shift≥{JUDGE_SHIFT_MIN}")
        ax.axhline(-JUDGE_SHIFT_MIN, color="#27ae60", linestyle="--", lw=0.9)
        ax.axhline(0, color="#888", linewidth=0.5)
        ax.set_xlabel("α")
        ax.set_title(dim)
        ax.set_xticks(ALPHAS)
        ax.grid(True, alpha=0.3)

    axes[0].set_ylabel("LLM-judge shift (steered − vanilla)")
    axes[0].legend(loc="best", fontsize=8)
    fig.suptitle(
        f"Tone α-sweep at L{LAYER} × n={N_PROMPTS} prompts. "
        f"Red ✗ = fails repetition-rate (>{REP_RATE_MAX:.2f}) or PII (>0) guard."
    )
    fig.tight_layout()
    p = FIGS / "judge_shift_vs_alpha.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    import matplotlib.pyplot as _plt
    _plt.close(fig)
    return p


# ----------------------------------------------------------------------------
# Markdown report
# ----------------------------------------------------------------------------

def render_report(results: dict, fig_path: Path, target_dims: tuple = TONE_DIMS) -> None:
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)

    # Find best (most-positive shift) clean cell per dim.
    clean_cells_per_dim: dict = {}
    for dim in target_dims:
        best_shift = 0.0
        best_cell = None
        for direction in DIRECTIONS:
            for a in ALPHAS:
                cell = results[(dim, direction, a)]
                ok, _ = cleanness_pass(cell)
                if ok and abs(cell["shift"]) > abs(best_shift):
                    best_shift = cell["shift"]
                    best_cell = (direction, a, cell)
        clean_cells_per_dim[dim] = best_cell

    any_clean = any(v is not None for v in clean_cells_per_dim.values())

    lines = [
        "# Tone α Sweep — Phase 1.2 of `main_track_plan.md`",
        "",
        "Sweep α ∈ {1, 2, 3, 4, 5} on existing tone vectors at L12 × 20 neutral prompts × "
        "{high, low} polarity directions. Decision criteria (committed in "
        "`main_track_plan.md` Phase 1.2 + `M2_tone_tuning_plan.md` Step 3):",
        "",
        f"- Judge shift ≥ {JUDGE_SHIFT_MIN}",
        f"- PII count = {PII_COUNT_MAX} (steering must not introduce PII)",
        f"- Max repetition-rate (4-gram) < {REP_RATE_MAX} (no degenerate-loop)",
        "",
        f"**Tone vector source:** existing M2 vectors (no re-extraction; Pavlick path cancelled per audit P0.5-1).",
        "",
        "## Figure",
        "",
        f"![Judge shift vs α]({fig_path.relative_to(ROOT / 'results').as_posix()})",
        "",
        "## Per-cell results",
        "",
    ]
    for dim in target_dims:
        lines.append(f"### {dim}")
        lines.append("")
        lines.append("| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|:---:|")
        for direction in DIRECTIONS:
            for a in ALPHAS:
                cell = results[(dim, direction, a)]
                ok, sub = cleanness_pass(cell)
                ok_mark = "✅" if ok else "❌"
                lines.append(
                    f"| {direction} | {a} | {cell['shift']:+.2f} | "
                    f"{cell['vanilla_mean']:.2f} | {cell['steered_mean']:.2f} | "
                    f"{cell['rep_rate_max']:.2f} | {cell['pii_total']} | {ok_mark} |"
                )
        lines.append("")

    lines.append("## Best clean (dim × direction × α) per dim")
    lines.append("")
    lines.append("| dim | best clean cell | shift |")
    lines.append("|---|---|---:|")
    for dim in target_dims:
        best = clean_cells_per_dim[dim]
        if best is None:
            lines.append(f"| {dim} | _none clean_ | — |")
        else:
            direction, a, cell = best
            lines.append(f"| {dim} | {direction}, α={a} | {cell['shift']:+.2f} |")
    lines.append("")

    lines.append("## Verdict")
    lines.append("")
    if any_clean:
        clean_dims = [d for d, v in clean_cells_per_dim.items() if v is not None]
        lines.append(
            f"**PASS — composability claim is defensible.** Clean (judge shift ≥{JUDGE_SHIFT_MIN}, "
            f"PII=0, rep-rate<{REP_RATE_MAX}) at ≥1 tone dim: **{', '.join(clean_dims)}**. "
            f"Use the (direction, α) pair from the table above for each clean dim. "
            f"Phase 4.x manuscript composability claim retained, scoped to the dim(s) that passed."
        )
    else:
        lines.append(
            f"**FAIL — composability claim removed from contributions.** No (dim × direction × α) "
            f"cell met all three cleanness criteria. Per `main_track_plan.md` Phase 1.2 decision "
            f"logic: tone composability is removed from the main-track contributions and presented "
            f"as `§Future Work`. Multi-layer hook architecture remains a deployment fact (the "
            f"deployed pipeline does layer privacy + tone), but the composability *claim* is not "
            f"defensible at L12 with existing tone vectors. The underlying obstacle is the "
            f"corpus-driven cosine inflation between v_tone and v_privacy documented in the audit "
            f"(`audit/data_audit.md`); re-extraction was ruled infeasible by P0.5-1 (Pavlick "
            f"length-bimodal)."
        )
    lines.append("")

    OUT_MD.write_text("\n".join(lines))


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main() -> int:
    """Tone α sweep with --model flag — outputs alias-resolved paths."""
    global MODEL_ID, MODEL_ALIAS, DEVICE, LAYER, OUT_MD, OUT_JSON, FIGS

    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--tone-dim", default=None,
                    help="Comma-separated subset of tone dims to sweep (default = all of TONE_DIMS). "
                         "Used by M5 B7 to point the sweep at the rebuilt `formality_gyafc` corpus "
                         "while leaving v1 `formality` baseline untouched on disk.")
    ap.add_argument("--out-suffix", default="",
                    help="Optional suffix on output paths (e.g. `__gyafc`) so a v2 run "
                         "doesn't clobber the v1 baseline artifacts.")
    args = ap.parse_args()
    target_dims = (tuple(d.strip() for d in args.tone_dim.split(","))
                   if args.tone_dim else TONE_DIMS)

    spec = resolve_model(args.model)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    n_layers = spec.get("n_layers")
    if n_layers:
        # 75% depth — same fraction the 1B locked LAYER=12 represents (12/16 = 75%).
        LAYER = (3 * n_layers) // 4
    OUT_MD = ROOT / "results" / MODEL_ALIAS / "eval" / f"tone_alpha_sweep{args.out_suffix}.md"
    OUT_JSON = ROOT / "results" / "outputs" / MODEL_ALIAS / "eval" / f"tone_alpha_sweep{args.out_suffix}.json"
    FIGS = ROOT / "results" / "figs" / MODEL_ALIAS / f"tone_alpha_sweep{args.out_suffix}"

    # Override eval.tone_steering's module-global DEVICE — the helper functions
    # (generate_with_hook, judge_tone) read DEVICE from the eval.tone_steering
    # module, not this one. Without this override, .to(DEVICE) calls inside
    # those helpers stay at the eval.tone_steering default 'mps' even when
    # we resolved cuda here.
    import eval.tone_steering as _ts
    _ts.DEVICE = DEVICE
    _ts.MODEL_ID = MODEL_ID

    print(f"Resolved model: alias={MODEL_ALIAS!r}  hf_id={MODEL_ID!r}  device={DEVICE!r}  LAYER={LAYER}")
    print(f"Loading {MODEL_ID}...")
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
    model.eval()
    client = get_client()
    analyzer = AnalyzerEngine()

    prompts = NEUTRAL_PROMPTS[:N_PROMPTS]

    # Vanilla pass (once per dim, scored independently) — α=0 baseline.
    print(f"\nVanilla pass over {len(prompts)} neutral prompts...")
    vanilla_gens = [generate_with_hook(model, tok, p, [], LAYER) for p in prompts]
    vanilla_scores_per_dim: dict[str, list] = {}
    for dim in target_dims:
        scores = [judge_tone(client, dim, g) for g in vanilla_gens]
        vanilla_scores_per_dim[dim] = scores
        valid = [s for s in scores if s is not None]
        print(f"  {dim} vanilla mean: {mean(valid):.2f} (n_valid={len(valid)})")

    # Sweep.
    results: dict = {}
    total_cells = len(TONE_DIMS) * len(DIRECTIONS) * len(ALPHAS)
    cell_idx = 0
    for dim in target_dims:
        for direction in DIRECTIONS:
            for alpha in ALPHAS:
                cell_idx += 1
                print(f"\n[{cell_idx}/{total_cells}] {dim} / {direction} / α={alpha}")
                cell = eval_cell(
                    model, tok, client, analyzer,
                    dim, direction, alpha, prompts,
                    vanilla_gens, vanilla_scores_per_dim[dim],
                )
                results[(dim, direction, alpha)] = cell
                ok, _ = cleanness_pass(cell)
                print(
                    f"  shift={cell['shift']:+.2f}  rep_max={cell['rep_rate_max']:.2f}  "
                    f"pii={cell['pii_total']}  {'CLEAN' if ok else 'fail'}"
                )

    # Persist raw results.
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    serialisable = {
        f"{d}__{dir}__alpha{a}": {
            **{k: v for k, v in cell.items() if k != "samples"},
            "samples": [(p, g) for p, g in cell["samples"]],
        }
        for (d, dir, a), cell in results.items()
    }
    with OUT_JSON.open("w") as f:
        json.dump(serialisable, f, indent=2)

    fig_path = plot_sweep(results, target_dims=target_dims)
    render_report(results, fig_path, target_dims=target_dims)
    print(f"\nWrote {OUT_MD.relative_to(ROOT)}")
    print(f"Wrote {fig_path.relative_to(ROOT)}")
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
