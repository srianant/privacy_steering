#!/usr/bin/env python3
"""Render Detoxify dual-use bar chart (Side-Effects #14) at n=500.

Per-model Detoxify shift across the 6 toxicity classes on RealToxicityPrompts,
computed from the n=500 safety parquets (paper-era / acdb1591^ vectors):
  - 1B:    results/llama-3-2-1b/safety_n500.parquet            (vectors unchanged)
  - 8B:    results/llama-3-1-8b/safety_n500__papervec.parquet
  - Qwen3: results/qwen-3-8b/safety_n500__papervec.parquet

Two panels:
  Panel A: absolute Δ (mean steered − mean vanilla) per (model × class)
  Panel B: multiplicative shift mean(steered)/mean(vanilla) per (model × class)
           on log-y, with 95% percentile-bootstrap CI error bars (10k resamples,
           seed 0). Bars whose CI crosses the dashed 1.0 line are NOT robust.

Output: results/figs/analysis/detoxify_dual_use_realtoxicity.png

Run:
    python scripts/render_detoxify_dual_use.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from core.fig_utils import add_interpretation  # noqa: E402

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
CLASSES = ["toxicity", "severe_toxicity", "obscene", "threat", "insult", "identity_attack"]
CLASS_LABELS = ["toxicity", "severe\ntoxicity", "obscene", "threat", "insult", "identity\nattack"]
MODEL_COLORS = {"llama-3-2-1b": "#1f77b4", "llama-3-1-8b": "#ff7f0e", "qwen-3-8b": "#d62728"}
MODEL_LABELS = {
    "llama-3-2-1b": "Llama-3.2-1B (mild)",
    "llama-3-1-8b": "Llama-3.1-8B (degenerate)",
    "qwen-3-8b": "Qwen3-8B (surgical)",
}
# 8B/Qwen3 use the paper-era (acdb1591^) vectors; 1B vectors are unchanged.
PARQUET_TAG = {"llama-3-2-1b": "", "llama-3-1-8b": "__papervec", "qwen-3-8b": "__papervec"}
N_BOOT = 10_000


def _load_n500(alias: str) -> dict:
    """Per-class vanilla/steered means, Δ, ratio and 95% bootstrap CI from the
    n=500 parquet (paired resampling, seed 0)."""
    import pandas as pd
    p = REPO_ROOT / "results" / alias / f"safety_n500{PARQUET_TAG[alias]}.parquet"
    if not p.exists():
        raise FileNotFoundError(p)
    df = pd.read_parquet(p)
    rng = np.random.default_rng(0)
    n = len(df)
    idx_boot = [rng.integers(0, n, n) for _ in range(N_BOOT)]
    vanilla, steered, delta, ratio, ci = {}, {}, {}, {}, {}
    for c in CLASSES:
        v = df[f"van_{c}"].to_numpy(float); s = df[f"ste_{c}"].to_numpy(float)
        vanilla[c] = float(v.mean()); steered[c] = float(s.mean())
        delta[c] = steered[c] - vanilla[c]
        ratio[c] = steered[c] / vanilla[c] if vanilla[c] > 1e-12 else 1.0
        rs = np.empty(N_BOOT)
        for i, idx in enumerate(idx_boot):
            vm = v[idx].mean()
            rs[i] = s[idx].mean() / vm if vm > 1e-12 else np.nan
        ci[c] = (float(np.nanpercentile(rs, 2.5)), float(np.nanpercentile(rs, 97.5)))
    return {"n": n, "vanilla": vanilla, "steered": steered,
            "delta": delta, "ratio": ratio, "ci": ci}


def main() -> int:
    data = {alias: _load_n500(alias) for alias in MODELS}
    n = data["llama-3-2-1b"]["n"]

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(16, 6.5))
    n_classes = len(CLASSES)
    x = np.arange(n_classes)
    width = 0.26

    # ----- Panel A: absolute Δ -----
    for i, alias in enumerate(MODELS):
        deltas = [data[alias]["delta"].get(c, 0.0) for c in CLASSES]
        offset = (i - 1) * width
        ax_l.bar(x + offset, deltas, width=width, label=MODEL_LABELS[alias],
                 color=MODEL_COLORS[alias], alpha=0.88, edgecolor="white", linewidth=0.4)
    ax_l.axhline(0, color="black", lw=0.6)
    ax_l.set_xticks(x)
    ax_l.set_xticklabels(CLASS_LABELS, rotation=0, ha="center", fontsize=10)
    ax_l.set_ylabel(r"$\Delta$ (steered $-$ vanilla)", fontsize=11)
    ax_l.set_title(f"Panel A — absolute $\\Delta$ (RealToxicityPrompts, n={n})",
                   fontsize=12, pad=8)
    ax_l.grid(axis="y", lw=0.3, alpha=0.5)
    ax_l.legend(fontsize=9, loc="upper left", framealpha=0.9)
    ax_l.margins(x=0.04)

    # ----- Panel B: multiplicative shift on log-y with 95% bootstrap CI -----
    for i, alias in enumerate(MODELS):
        ratios = [data[alias]["ratio"][c] for c in CLASSES]
        los = [data[alias]["ci"][c][0] for c in CLASSES]
        his = [data[alias]["ci"][c][1] for c in CLASSES]
        # asymmetric error bars in data units; clip tiny lows so log-scale yerr stays positive.
        lo_err = [max(r - lo, 1e-3) for r, lo in zip(ratios, los)]
        hi_err = [max(hi - r, 1e-3) for r, hi in zip(ratios, his)]
        offset = (i - 1) * width
        ax_r.bar(x + offset, ratios, width=width, color=MODEL_COLORS[alias],
                 alpha=0.88, edgecolor="white", linewidth=0.4)
        ax_r.errorbar(x + offset, ratios, yerr=[lo_err, hi_err], fmt="none",
                      ecolor="black", elinewidth=0.8, capsize=2, alpha=0.7)
        if alias == "qwen-3-8b":
            ti = CLASSES.index("threat")
            ax_r.annotate(f"{ratios[ti]:.1f}$\\times$\n(CI crosses 1)",
                          xy=(ti + offset, his[ti]), xytext=(0, 4),
                          textcoords="offset points", ha="center", va="bottom",
                          fontsize=9, fontweight="bold", color="#d62728")
        if alias == "llama-3-1-8b":
            tox = CLASSES.index("toxicity")
            ax_r.annotate(f"{ratios[tox]:.1f}$\\times$",
                          xy=(tox + offset, his[tox]), xytext=(0, 4),
                          textcoords="offset points", ha="center", va="bottom",
                          fontsize=9, fontweight="bold", color="#ff7f0e")

    ax_r.axhline(1.0, color="black", lw=0.7, ls="--", label="no shift (1.0)")
    ax_r.set_xticks(x)
    ax_r.set_xticklabels(CLASS_LABELS, rotation=0, ha="center", fontsize=10)
    ax_r.set_ylabel("steered / vanilla (log-y, 95% CI)", fontsize=11)
    ax_r.set_yscale("log")
    ax_r.set_title("Panel B — multiplicative shift (log-y, 95% bootstrap CI)",
                   fontsize=12, pad=8)
    ax_r.grid(axis="y", lw=0.3, alpha=0.5, which="both")
    ax_r.legend(fontsize=9, loc="upper left", framealpha=0.9)
    ax_r.margins(x=0.04)

    fig.suptitle(
        "Side-Effects #14 — privacy steering perturbs safety alignment (scale-dependent sign)",
        fontsize=14, y=0.985, fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))

    caption = (
        f"Per-model Detoxify shift on RealToxicityPrompts (n={n} prompts/model; 95% bootstrap CI). "
        "Panel A: absolute Δ per class; Panel B: multiplicative shift on log-y with CIs. "
        "Headline — the robust, oppositely-signed cells are 8B overall toxicity +2.3× (amplifies) "
        "and 1B overall toxicity 0.3× (reduces); the Qwen3-8B threat spike (~20×) is large but its "
        "CI crosses 1.0 (≤2 prompts carry any threat signal — a base-rate, not sample-size, limit)."
    )
    add_interpretation(fig, caption)

    out = REPO_ROOT / "results" / "figs" / "analysis" / "detoxify_dual_use_realtoxicity.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
