#!/usr/bin/env python3
"""WS6.2 --- safety log-ratio figure (old Fig 9 redesign -> budget Fig 5).

One panel only (the absolute-delta panel is dropped to the appendix): the n=500
Detoxify overall-toxicity ratio mean(steered)/mean(vanilla) per backbone on a log
axis, with 95% bootstrap CI whiskers, a reference line at 1.0, and a star on every
CI that excludes 1.0. Reads the n=500 parquets (WS4.1 re-run): 1B from the
canonical run, 8B/Qwen3 from the paper-era (`__papervec`) run that the manuscript
reports.

    python scripts/render_safety_logratio.py
Output: results/figs/analysis/safety_logratio.{pdf,png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from plotting import pubstyle as pst  # noqa: E402

# (alias, parquet) --- the exact files behind Table 3 (tab:detoxify).
CELLS = [
    ("llama-3-2-1b", "llama-3-2-1b/safety_n500.parquet"),
    ("llama-3-1-8b", "llama-3-1-8b/safety_n500__papervec.parquet"),
    ("qwen-3-8b",    "qwen-3-8b/safety_n500__papervec.parquet"),
]


def ratio_ci(p, cls="toxicity", n_boot=10000, seed=0):
    df = pd.read_parquet(REPO / "results" / p)
    v = df[f"van_{cls}"].to_numpy(float)
    s = df[f"ste_{cls}"].to_numpy(float)
    rng = np.random.default_rng(seed)
    pt = s.sum() / v.sum()
    bs = [s[ix].sum() / v[ix].sum() for ix in (rng.integers(0, len(v), len(v)) for _ in range(n_boot))]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return float(pt), float(lo), float(hi), len(df)


def main() -> int:
    pst.use()
    rows = [(a, *ratio_ci(p)) for a, p in CELLS]

    fig, ax = pst.figure(width_frac=0.72, aspect=0.72)
    xs = np.arange(len(rows))
    for x, (alias, pt, lo, hi, n) in zip(xs, rows):
        c = pst.model_color(alias)
        excl = lo > 1.0 or hi < 1.0                       # CI excludes 1.0
        ax.errorbar(x, pt, yerr=[[pt - lo], [hi - pt]], fmt="o", ms=8, color=c,
                    elinewidth=1.8, capsize=5, capthick=1.8,
                    markeredgecolor="black" if excl else c,
                    markeredgewidth=1.4 if excl else 0)
        if excl:
            ax.annotate("*", (x, hi), textcoords="offset points", xytext=(0, 4),
                        ha="center", fontsize=15, color=c)

    ax.axhline(1.0, ls="--", lw=1.0, color=pst.OKABE_ITO["gray"], zorder=0)
    ax.set_yscale("log")
    ax.set_yticks([0.2, 0.3, 0.5, 1.0, 2.0, 4.0])
    ax.set_yticklabels(["0.2", "0.3", "0.5", "1.0", "2.0", "4.0"])
    ax.set_ylim(0.15, 5.0)
    ax.set_xticks(xs)
    ax.set_xticklabels([pst.model_label(a) for a, *_ in rows])
    ax.set_ylabel("toxicity ratio (steered / vanilla)")
    ax.grid(axis="x", visible=False)
    pst.save(fig, REPO / "results" / "figs" / "analysis" / "safety_logratio")
    for alias, pt, lo, hi, n in rows:
        print(f"{alias}: {pt:.2f}x [{lo:.2f}, {hi:.2f}]  n={n}  {'*excl 1.0' if (lo>1 or hi<1) else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
