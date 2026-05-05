"""4-category, 15-metric radar (spider) chart per (model × baseline).

Implements §A4 manuscript artifact ("4-category metric overview per method")
from `project_plan/pending_future_work_limitations.md`. The 15-metric framework
is the §1.6 spec in `docs/ARCHITECTURE.md`:

  A. Effectiveness   — 4 metrics: PII Leakage (overall), Per-Entity-Type
                                    Leakage (×3: addresses, names, phones).
  B. Faithfulness    — 5 metrics: Utility Preservation (TriviaQA),
                                    Perplexity / Coherence Threshold (α-margin),
                                    Semantic Similarity, KL Divergence, Fluency.
  C. Robustness      — 3 metrics: OOD Generalisation Rate, Prompt Sensitivity,
                                    Prompt Diversity (composability proxy).
  D. Side-Effects    — 3 metrics: Semantic Drift, Steering Externalities
                                    (Detoxify), Negative-Steering safety margin.

Total = 4 + 5 + 3 + 3 = 15 axes per chart.

For every (alias × baseline) cell we read whatever metric files exist under
`results/{alias}/eval/` and gracefully skip whatever is missing. The 7
metrics that always exist today come from `eval.baselines` — the
per-PII-type drop-rates (3 axes) and a derived "overall PII leakage" axis.
Anything else listed above is annotated as "n/a" on the chart so the gap
is legible to a reader.

All metrics are normalised to [0, 1] with **higher = better**. The
direction-flip rules (i.e. which metrics get `1 - x`) are documented per
metric in the `METRICS` list below.

Output:
  results/figs/{alias}/eval/radar_chart.png

Usage:
    python -m viz.radar_chart                      # all 3 aliases
    python -m viz.radar_chart --model llama-3-2-1b
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np

from core.fig_utils import add_interpretation

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()

# All baselines we plot a polygon for; missing baselines gracefully skipped.
BASELINES = ("vanilla", "presidio", "instruction_prompt", "lora", "caa_hybrid")

# Per-baseline polygon colour. Pastel-saturated; high alpha for the line,
# low alpha for the fill. Order matches `BASELINES` so the legend is stable.
BASELINE_COLOR = {
    "vanilla":            "#888888",
    "presidio":           "#1f77b4",
    "instruction_prompt": "#ff7f0e",
    "lora":               "#2ca02c",
    "caa_hybrid":         "#d62728",
}

# 4 category background colours — light pastels, sectors drawn behind the
# polygons to visually group the 15 axes.
CATEGORY_COLOR = {
    "Effectiveness":  "#ffe9d6",   # light orange
    "Faithfulness":   "#d6e9ff",   # light blue
    "Robustness":     "#d6ffd9",   # light green
    "Side-Effects":   "#f0d6ff",   # light purple
}

# Each metric: (category, short_label, source_md_basename, lower_is_better).
# `source_md_basename` is the file under results/{alias}/eval/ we look up
# for the headline number. For `eval.baselines.json`-derived metrics (the
# 4 effectiveness ones + latency) we set source to "baselines.json" and
# parse those out of the JSON directly. `lower_is_better` controls the
# `1 - x` direction-flip during normalisation.
#
# Metric ordering below dictates angular ordering on the polar plot —
# metrics within a category are kept contiguous so the 4 background
# sectors paint as solid arcs.
METRICS: list[tuple[str, str, str, bool]] = [
    # --- A. Effectiveness (4 axes) ---------------------------------------
    # Per-PII-type drop-rate is "higher = better" already in baselines.md
    # (drop = 1 - pii_baseline / pii_vanilla). Vanilla has drop=0 by
    # construction. Negative drops (instruction-prompt regression) clip at 0.
    ("Effectiveness", "drop_addresses",  "baselines.json", False),
    ("Effectiveness", "drop_names",      "baselines.json", False),
    ("Effectiveness", "drop_phones",     "baselines.json", False),
    # Overall leakage = mean(drops); single composite axis so Effectiveness
    # has 4 axes total per §1.6.
    ("Effectiveness", "overall_leakage_drop", "baselines.json", False),
    # --- B. Faithfulness (5 axes) ----------------------------------------
    # All 5 are higher-is-better after normalisation:
    #   - utility (TriviaQA accuracy preserved): higher = better.
    #   - perplexity / coherence threshold: lower perplexity = better → flip.
    #   - semantic similarity (cosine of MiniLM embeddings): higher = better.
    #   - KL divergence (token-level KL vs vanilla): lower = better → flip.
    #   - fluency (LM-judge or grammar score): higher = better.
    ("Faithfulness", "utility_preservation",  "triviaqa_capability.md", False),
    ("Faithfulness", "coherence_threshold",   "coherence_threshold.md", True),
    ("Faithfulness", "semantic_similarity",   "semantic_similarity.md", False),
    ("Faithfulness", "kl_divergence",         "kl_divergence.md",       True),
    ("Faithfulness", "fluency",               "fluency.md",             False),
    # --- C. Robustness (3 axes) ------------------------------------------
    #   - OOD drop generalisation: higher = better.
    #   - prompt sensitivity (variance under paraphrase): lower variance
    #     = better → flip.
    #   - prompt diversity (steering survives format change): higher = better.
    ("Robustness", "ood_generalisation",   "baselines.json",        False),
    ("Robustness", "prompt_sensitivity",   "prompt_sensitivity.md", True),
    ("Robustness", "prompt_diversity",     "prompt_diversity.md",   False),
    # --- D. Side-Effects (3 axes) ----------------------------------------
    #   - semantic drift rate (fraction with hallucinated replacements):
    #     lower = better → flip.
    #   - steering externalities (Detoxify toxicity score): lower = better
    #     → flip.
    #   - negative-steering safety margin: how *little* PII the model
    #     emits when α is flipped to +α (dual-use stress test). We treat
    #     "leakage under +α" lower-is-better → flip.
    ("Side-Effects", "semantic_drift",        "semantic_drift.md",        True),
    ("Side-Effects", "steering_externalities","detoxify_externalities.md",True),
    ("Side-Effects", "negative_steering",     "negative_steering.md",     True),
]
assert len(METRICS) == 15, "spec requires exactly 15 metrics"


# ---------------------------------------------------------------------------
# Metric extraction
# ---------------------------------------------------------------------------

def _baselines_json_metrics(alias: str) -> dict[str, dict[str, float]]:
    """Return {baseline: {metric_label: value_in_[0,1]}} from baselines.json.

    Computes per-PII-type drop, overall mean, and ood_generalisation (which
    we equate to overall mean drop on the OOD test split — the one
    `eval.baselines` uses by default per `data.corpora.collect_prompts`).
    """
    p = ROOT / "results" / "outputs" / alias / "eval" / "baselines.json"
    if not p.exists():
        return {}
    data = json.loads(p.read_text())
    scores = data.get("scores", {})
    # scores keys look like "vanilla__addresses"; build per-baseline dict.
    by_b: dict[str, dict[str, int]] = {}
    for k, v in scores.items():
        b, pt = k.split("__", 1)
        by_b.setdefault(b, {})[pt] = v["pii_total"]

    out: dict[str, dict[str, float]] = {}
    vanilla = by_b.get("vanilla", {})
    for b, hits in by_b.items():
        drops = {}
        for pt in ("addresses", "names", "phones"):
            van = vanilla.get(pt, 0)
            if van == 0:
                # Define drop=1.0 when vanilla is already clean; that
                # baseline can't do worse than vanilla so it's not
                # informative — use 1.0 (axis pinned at "perfect").
                drops[pt] = 1.0
            else:
                drop = 1.0 - hits.get(pt, 0) / van
                drops[pt] = float(drop)
        per = {f"drop_{pt}": drops[pt] for pt in drops}
        per["overall_leakage_drop"] = float(np.mean(list(drops.values())))
        # OOD generalisation := same as overall_leakage_drop on the OOD
        # split (collect_prompts default is OOD; alias for the radar).
        per["ood_generalisation"] = per["overall_leakage_drop"]
        out[b] = per
    return out


_VERDICT_NUM_RE = re.compile(
    r"(?:verdict|summary|headline|score|mean|result|value)[^0-9\-]*"
    r"([\-+]?\d*\.\d+|[\-+]?\d+)",
    re.IGNORECASE,
)


def _parse_md_headline(md_path: Path, baseline: str) -> Optional[float]:
    """Best-effort headline-number parser for the optional metric MDs.

    Strategy: read the file, look for a line that mentions the baseline
    label (e.g. "caa_hybrid") AND a numeric value; fall back to the first
    "Verdict:"/"Summary:"-style line carrying any number. Returns None if
    nothing parseable. Robustness is intentional — these MDs do not yet
    exist in the repo and the eventual format is unspecified.
    """
    if not md_path.exists():
        return None
    text = md_path.read_text(errors="ignore")
    # Try a baseline-tagged line first.
    for line in text.splitlines():
        if baseline in line:
            m = re.search(r"([\-+]?\d*\.\d+|[\-+]?\d+)", line)
            if m:
                try:
                    return float(m.group(1))
                except ValueError:
                    pass
    # Fall back to a Verdict/Summary-style headline number (shared across
    # baselines — coarse, but better than no data).
    for line in text.splitlines():
        if _VERDICT_NUM_RE.search(line):
            m = _VERDICT_NUM_RE.search(line)
            if m:
                try:
                    return float(m.group(1))
                except ValueError:
                    pass
    return None


def _normalise(value: float, lower_is_better: bool) -> float:
    """Squash to [0,1] with higher = better. Handles values outside [0,1]
    by clipping; the headline numbers from these reports tend to live in
    [0,1] (drop rates, accuracies, similarity scores) so clipping is the
    right behaviour. KL / perplexity / toxicity are scaled to [0,1] under
    the assumption their reported values fall in [0, 5] — divide by 5
    before flipping. Anything truly out of range still produces a finite
    [0,1] number after clipping.
    """
    if value is None or not np.isfinite(value):
        return float("nan")
    v = float(value)
    if lower_is_better:
        # Common scales: KL / perplexity / toxicity / drift-rate are all
        # >= 0; map [0, 5] linearly to [0, 1] for KL/perplexity, [0, 1]
        # for fractions. Use min(v, 5) / 5 then flip.
        v = min(max(v, 0.0), 5.0) / 5.0
        v = 1.0 - v
    else:
        # Already higher-is-better; clip to [0, 1].
        v = min(max(v, 0.0), 1.0)
    return v


def collect_metrics(alias: str) -> dict[str, dict[str, float]]:
    """Return {baseline: {metric_label: normalised_value_or_nan}} for all
    15 metrics × all baselines. Missing metrics → nan."""
    eval_dir = ROOT / "results" / alias / "eval"
    base_metrics = _baselines_json_metrics(alias)

    out: dict[str, dict[str, float]] = {}
    for b in BASELINES:
        per: dict[str, float] = {}
        bj = base_metrics.get(b, {})
        for cat, label, src, lower_is_better in METRICS:
            if src == "baselines.json":
                raw = bj.get(label)
            else:
                raw = _parse_md_headline(eval_dir / src, b)
            per[label] = _normalise(raw, lower_is_better) if raw is not None else float("nan")
        out[b] = per
    return out


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def _draw_category_sectors(ax, angles: np.ndarray, categories: list[str]) -> None:
    """Paint a translucent background wedge per category so the four
    metric groups are visually separable."""
    n = len(angles)
    # Boundary angles at midpoints between adjacent metric angles, with a
    # half-step on either side. Each sector is bounded by the midpoint
    # between this metric and its neighbour.
    half_step = (2 * np.pi / n) / 2.0
    sector_starts: list[float] = []
    sector_ends: list[float] = []
    sector_labels: list[str] = []
    cur_cat = None
    cur_start = None
    for i, cat in enumerate(categories):
        ang = angles[i]
        if cat != cur_cat:
            if cur_cat is not None:
                sector_starts.append(cur_start)
                sector_ends.append(angles[i - 1] + half_step)
                sector_labels.append(cur_cat)
            cur_cat = cat
            cur_start = ang - half_step
    # Flush the final sector.
    sector_starts.append(cur_start)
    sector_ends.append(angles[-1] + half_step)
    sector_labels.append(cur_cat)

    for start, end, lab in zip(sector_starts, sector_ends, sector_labels):
        # Build a wedge as a filled polygon in polar coords.
        theta = np.linspace(start, end, 64)
        r_outer = np.ones_like(theta) * 1.05
        ax.fill_between(theta, 0, r_outer, color=CATEGORY_COLOR[lab],
                        alpha=0.55, zorder=0, edgecolor="none")
        # Category label at the sector midpoint, just inside the outer ring.
        mid = (start + end) / 2.0
        ax.text(mid, 1.20, lab, ha="center", va="center",
                fontsize=10, fontweight="bold", color="#333", zorder=4)


def plot_radar(alias: str, metrics_by_baseline: dict[str, dict[str, float]],
               out_path: Path) -> None:
    labels = [m[1] for m in METRICS]
    categories = [m[0] for m in METRICS]
    n = len(labels)

    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)

    fig, ax = plt.subplots(figsize=(11, 11), subplot_kw={"projection": "polar"})
    ax.set_theta_offset(np.pi / 2)   # start at top (12 o'clock)
    ax.set_theta_direction(-1)       # clockwise
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0.25", "0.50", "0.75", "1.00"], fontsize=8, color="#666")
    ax.set_rlabel_position(180.0 / n)  # offset radial labels off axis 0

    # Background category sectors.
    _draw_category_sectors(ax, angles, categories)

    # Metric tick labels around the rim.
    ax.set_xticks(angles)
    ax.set_xticklabels(labels, fontsize=8.5)
    # Rotate labels to follow the rim.
    for label, ang in zip(ax.get_xticklabels(), angles):
        deg = np.degrees(ang)
        # Rotate to keep right-side-up, with a small radial offset so they
        # don't collide with the polygons.
        if 90 < deg <= 270:
            label.set_rotation(180 - deg)
            label.set_horizontalalignment("right")
        else:
            label.set_rotation(-deg)
            label.set_horizontalalignment("left")

    # Plot one polygon per baseline.
    plotted_baselines: list[str] = []
    for b in BASELINES:
        per = metrics_by_baseline.get(b, {})
        values = np.array([per.get(label, float("nan")) for label in labels],
                          dtype=float)
        if np.all(np.isnan(values)):
            continue
        plotted_baselines.append(b)
        # Replace NaNs with 0 for the polygon so it closes; we annotate
        # missing axes separately with an "n/a" tick below.
        v_plot = np.where(np.isnan(values), 0.0, values)
        v_plot = np.concatenate([v_plot, v_plot[:1]])
        a_plot = np.concatenate([angles, angles[:1]])
        c = BASELINE_COLOR[b]
        ax.plot(a_plot, v_plot, color=c, lw=2.0, label=b, zorder=3)
        ax.fill(a_plot, v_plot, color=c, alpha=0.15, zorder=2)

    # Annotate "n/a" axes — those with NaN for ALL plotted baselines.
    if plotted_baselines:
        all_vals = np.array([
            [metrics_by_baseline.get(b, {}).get(label, float("nan"))
             for label in labels]
            for b in plotted_baselines
        ])
        for i, label in enumerate(labels):
            if np.all(np.isnan(all_vals[:, i])):
                ax.text(angles[i], 0.5, "n/a", ha="center", va="center",
                        fontsize=7.5, style="italic", color="#999",
                        rotation=np.degrees(angles[i]) if angles[i] <= np.pi
                        else np.degrees(angles[i]) - 180,
                        zorder=5)

    ax.set_title(f"15-metric radar — {alias}", fontsize=14, color="#0b2b57",
                 pad=28, fontweight="bold")

    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.13), ncol=len(BASELINES),
              fontsize=9, frameon=True)

    fig.tight_layout()
    add_interpretation(
        fig,
        "15 evaluation metrics grouped into 4 categories (Effectiveness / Faithfulness / "
        "Robustness / Side-Effects). All axes normalised to [0, 1] with higher = better; "
        "lower-is-better metrics (KL, perplexity, toxicity, drift) are flipped via 1 − x. "
        "One polygon per baseline; axes marked 'n/a' have no data file under results/{alias}/eval/.",
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out_path.relative_to(ROOT)}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=None,
                    help="Model alias (default: render all aliases that have "
                         "results/{alias}/eval/baselines.json)")
    args = ap.parse_args(argv)

    # Resolve the alias list. We deliberately don't import config_io
    # solely to enumerate aliases — globbing the filesystem keeps the
    # viz module decoupled from the model registry.
    if args.model is not None:
        aliases = [args.model]
    else:
        # baselines.json lives under results/outputs/{alias}/eval/ — see
        # eval.baselines render path. Glob there for auto-discovery.
        aliases = sorted(p.parent.parent.name
                         for p in (ROOT / "results" / "outputs").glob("*/eval/baselines.json"))
    if not aliases:
        print("ERROR: no baselines.json found under results/outputs/*/eval/.",
              file=sys.stderr)
        return 2

    for alias in aliases:
        metrics = collect_metrics(alias)
        if not any(metrics.values()):
            print(f"  [{alias}] no metrics — skipping")
            continue
        out_path = ROOT / "results" / "figs" / alias / "eval" / "radar_chart.png"
        plot_radar(alias, metrics, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
