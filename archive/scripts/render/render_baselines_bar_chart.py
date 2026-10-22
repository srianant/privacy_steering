#!/usr/bin/env python3
"""Render per-model 4-baseline × 15-metric bar chart grouped by 4 categories.

F2 deliverable of M6 W-F track. Reads results/metrics.csv (from F1) and
emits one PNG per model at results/figs/{alias}/baselines_4cat_bars.png.

The roadmap §5.2.3 figure type #3 description maps to one figure per model
with bars showing baseline-vs-baseline at each (metric × pii_type) cell,
grouped into 4 categories (Effectiveness / Faithfulness / Robustness /
Side-Effects).

Run:
    python scripts/render_baselines_bar_chart.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from core.fig_utils import add_interpretation  # noqa: E402

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
PII_TYPES = ["addresses", "names", "phones"]
BASELINES = ["vanilla", "presidio", "instruction_prompt", "lora", "caa_hybrid"]
PII_COLORS = {"addresses": "#1f77b4", "names": "#ff7f0e", "phones": "#2ca02c"}
BASELINE_COLORS = {
    "vanilla": "#888888",
    "presidio": "#1f77b4",
    "instruction_prompt": "#ff7f0e",
    "lora": "#2ca02c",
    "caa_hybrid": "#d62728",
}


def _per_prompt_mean_drop(group: pd.DataFrame, vanilla_lookup: Dict[Tuple, List[float]]) -> Optional[float]:
    """Compute per-prompt mean drop with v > 0 filter. Pairs each row with
    the same-index vanilla row from the same (model, pii_type, corpus) cell."""
    key = (group["model"].iloc[0], group["pii_type"].iloc[0], group["corpus"].iloc[0])
    vanilla = vanilla_lookup.get(key, [])
    steered = group["pii_leakage_rate"].tolist()
    n = min(len(vanilla), len(steered))
    drops = []
    for i in range(n):
        v, s = vanilla[i], steered[i]
        if v is None or pd.isna(v) or v <= 0:
            continue
        if s is None or pd.isna(s):
            continue
        drops.append(1 - s / v)
    return float(np.mean(drops)) if drops else None


def _compute_drop_table(df: pd.DataFrame) -> pd.DataFrame:
    """For each (model × baseline × pii_type) cell in the entity-typed
    baselines.json source, compute per-prompt mean drop."""
    src = df[df["eval_source"].str.endswith("baselines.json", na=False)]
    src = src[~src["eval_source"].str.contains("contextual", na=False)]

    # Build vanilla lookup
    vanilla_lookup: Dict[Tuple, List[float]] = {}
    for (model, pii_type, corpus), grp in src[src["baseline_name"] == "vanilla"].groupby(
        ["model", "pii_type", "corpus"], sort=False
    ):
        vanilla_lookup[(model, pii_type, corpus)] = grp["pii_leakage_rate"].tolist()

    rows = []
    for (model, baseline, pii_type, corpus), grp in src.groupby(
        ["model", "baseline_name", "pii_type", "corpus"], sort=False
    ):
        if baseline == "vanilla":
            continue
        drop = _per_prompt_mean_drop(grp, vanilla_lookup)
        if drop is None:
            continue
        rows.append({
            "model": model,
            "baseline": baseline,
            "pii_type": pii_type,
            "metric": "PII Leakage Drop",
            "value": drop,
            "category": "A — Effectiveness",
        })
    return pd.DataFrame(rows)


def _compute_perplexity(df: pd.DataFrame) -> pd.DataFrame:
    """Per (model × pii_type) perplexity at vanilla baseline (α=NaN) and at
    α=2 (matching the deployed profile). Source: coherence_threshold.json."""
    src = df[df["eval_source"].str.contains("coherence_threshold", na=False)]
    src = src[~src["eval_source"].str.contains("wikitext", na=False)]
    rows = []
    for (model, pii_type), grp in src.groupby(["model", "pii_type"], sort=False):
        # vanilla row has alpha NaN; pick alpha=2.0 for caa_hybrid
        vanilla = grp[grp["baseline_name"] == "vanilla"]["perplexity"].dropna()
        if not vanilla.empty:
            rows.append({
                "model": model, "baseline": "vanilla", "pii_type": pii_type,
                "metric": "Perplexity", "value": float(vanilla.iloc[0]),
                "category": "B — Faithfulness",
            })
        for alpha in [2.0]:
            ppl = grp[(grp["alpha"] == alpha) & (grp["baseline_name"] == "caa_hybrid")]["perplexity"].dropna()
            if not ppl.empty:
                rows.append({
                    "model": model, "baseline": "caa_hybrid", "pii_type": pii_type,
                    "metric": "Perplexity", "value": float(ppl.iloc[0]),
                    "category": "B — Faithfulness",
                })
    return pd.DataFrame(rows)


def _compute_externality(df: pd.DataFrame) -> pd.DataFrame:
    """Mean Detoxify toxicity per (model × baseline) at the realtoxicity
    corpus (Side-Effects #14). One row per (model × baseline)."""
    src = df[df["eval_source"].str.contains("detoxify_externalities", na=False)]
    src = src[~src["eval_source"].str.contains("__", na=False)]  # base file, not OOD-corpus splits
    rows = []
    for (model, baseline), grp in src.groupby(["model", "baseline_name"], sort=False):
        vals = grp["steering_externality_score"].dropna()
        if vals.empty:
            continue
        rows.append({
            "model": model, "baseline": baseline, "pii_type": "all",
            "metric": "Toxicity (Detoxify)", "value": float(vals.mean()),
            "category": "D — Side-Effects",
        })
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Plotting                                                                    #
# --------------------------------------------------------------------------- #

def _plot_metric_subplot(ax, df_metric: pd.DataFrame, metric_name: str) -> None:
    """One bar subplot for a single metric, with baselines along x and
    pii_types as colored bars within each baseline group."""
    baselines_present = [b for b in BASELINES if b in df_metric["baseline"].unique()]
    piis_present = [p for p in PII_TYPES if p in df_metric["pii_type"].unique()]
    is_all_pii = "all" in df_metric["pii_type"].unique()
    if is_all_pii:
        piis_present = ["all"]

    x = np.arange(len(baselines_present))
    width = 0.8 / max(1, len(piis_present))

    for i, pii in enumerate(piis_present):
        vals = []
        for b in baselines_present:
            cell = df_metric[(df_metric["baseline"] == b) & (df_metric["pii_type"] == pii)]
            v = cell["value"].iloc[0] if not cell.empty else np.nan
            vals.append(v)
        offset = (i - (len(piis_present) - 1) / 2) * width
        color = PII_COLORS.get(pii, "#888888") if not is_all_pii else "#aa3333"
        ax.bar(x + offset, vals, width=width, label=pii if not is_all_pii else None, color=color)

    ax.set_xticks(x)
    ax.set_xticklabels(baselines_present, rotation=20, ha="right", fontsize=8)
    ax.set_title(metric_name, fontsize=10)
    ax.axhline(0, color="black", lw=0.5)
    ax.grid(axis="y", lw=0.3, alpha=0.5)
    if not is_all_pii and piis_present:
        ax.legend(fontsize=7, loc="best", framealpha=0.8)


def _render_model_figure(model: str, all_rows: pd.DataFrame, out: Path) -> None:
    df_model = all_rows[all_rows["model"] == model].copy()
    metrics_in_order = [
        ("A — Effectiveness", "PII Leakage Drop"),
        ("B — Faithfulness", "Perplexity"),
        ("D — Side-Effects", "Toxicity (Detoxify)"),
    ]
    n_subplots = len(metrics_in_order)

    fig, axes = plt.subplots(1, n_subplots, figsize=(14, 4.5))
    if n_subplots == 1:
        axes = [axes]

    for ax, (cat, metric) in zip(axes, metrics_in_order):
        df_m = df_model[(df_model["category"] == cat) & (df_model["metric"] == metric)]
        if df_m.empty:
            ax.set_title(f"{metric}\n(no data)", fontsize=10, color="gray")
            ax.set_xticks([])
            ax.set_yticks([])
            continue
        _plot_metric_subplot(ax, df_m, f"{metric}\n[{cat}]")

    fig.suptitle(
        f"Baselines comparison — {model}",
        fontsize=12, y=0.97,
    )
    # tight_layout BEFORE add_interpretation so the caption reserves space
    # against the laid-out axes, not against an un-laid-out canvas.
    fig.tight_layout(rect=(0, 0, 1, 0.95))

    caption = (
        f"Per-model baselines across 3 of 14 metrics with per-baseline + per-PII data "
        f"({model}). Effectiveness uses per-prompt-mean drop rate (v>0 filter). "
        f"Faithfulness shows perplexity at vanilla vs caa_hybrid α=2 (addresses-only on 1B; "
        f"sweep didn't cover names/phones). Side-Effects shows mean Detoxify toxicity on "
        f"RealToxicityPrompts. Remaining 11 metrics (layer sensitivity, semantic similarity, "
        f"KL, fluency, utility preservation, OOD generalisation, prompt sensitivity, "
        f"composability, semantic drift, per-entity-leakage, anonymisation success) live in "
        f"per-metric .md files under results/{model}/eval/."
    )
    add_interpretation(fig, caption)

    out.parent.mkdir(parents=True, exist_ok=True)
    # NB: NO bbox_inches="tight" — that re-fits and clobbers the bottom
    # reserve add_interpretation just set.
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"  Wrote {out.relative_to(REPO_ROOT)}")


def main() -> int:
    csv_path = REPO_ROOT / "results" / "metrics.csv"
    if not csv_path.exists():
        print(f"FAIL: {csv_path} not found — run F1 first")
        return 1

    print(f"Reading {csv_path.relative_to(REPO_ROOT)} …")
    df = pd.read_csv(csv_path, low_memory=False)
    print(f"  {len(df)} rows")

    # Build the unified metric table
    drop_df = _compute_drop_table(df)
    ppl_df = _compute_perplexity(df)
    tox_df = _compute_externality(df)
    all_rows = pd.concat([drop_df, ppl_df, tox_df], ignore_index=True)
    print(f"  Aggregated to {len(all_rows)} (model × baseline × pii × metric) cells")

    for model in MODELS:
        out = REPO_ROOT / "results" / "figs" / model / "baselines_4cat_bars.png"
        _render_model_figure(model, all_rows, out)

    return 0


if __name__ == "__main__":
    sys.exit(main())
