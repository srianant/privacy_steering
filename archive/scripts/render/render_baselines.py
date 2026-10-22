#!/usr/bin/env python3
"""WS6.2 --- baselines comparison (old Fig 3 redesign -> budget Fig 4).

Replaces the unreadable per-model thumbnail strips with one grouped bar chart:
x = PII type, grouped bars = the 4 deployed-comparison baselines
(presidio / instruction_prompt / lora / caa_hybrid), facets = 3 models, y =
entity-typed leakage drop (per-prompt mean, v>0 filter; vanilla = reference).
Error bars = 95% percentile bootstrap over prompts. Source: the primary
entity-typed `baselines.json` rows in results/metrics.csv (matches Section 5.3).

    python scripts/render_baselines.py
Output: results/figs/analysis/baselines_grouped.{pdf,png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from plotting import pubstyle as pst  # noqa: E402

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
PII = ["addresses", "names", "phones"]
BASES = ["presidio", "instruction_prompt", "lora", "caa_hybrid"]
BASE_LABEL = {"presidio": "Presidio", "instruction_prompt": "Instr-prompt",
              "lora": "LoRA", "caa_hybrid": "CAA-hybrid (ours)"}
BASE_COLOR = {"presidio": pst.OKABE_ITO["gray"], "instruction_prompt": pst.OKABE_ITO["skyblue"],
              "lora": pst.OKABE_ITO["purple"], "caa_hybrid": pst.OKABE_ITO["vermilion"]}


def _paired_drops(van, ste):
    n = min(len(van), len(ste))
    return [1 - ste[i] / van[i] for i in range(n)
            if van[i] and van[i] > 0 and not pd.isna(ste[i])]


def _boot(drops, n=10000, seed=0):
    if not drops:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    a = np.array(drops)
    bs = a[rng.integers(0, len(a), (n, len(a)))].mean(axis=1)
    return float(a.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main() -> int:
    pst.use()
    df = pd.read_csv(REPO / "results" / "metrics.csv", low_memory=False)
    src = df[df.eval_source.str.endswith("baselines.json", na=False)
             & ~df.eval_source.str.contains("contextual", na=False)]

    fig, axes = pst.figure(width_frac=1.0, aspect=0.40, ncols=3, sharey=True)
    xs = np.arange(len(PII))
    w = 0.8 / len(BASES)
    for ax, model in zip(axes, MODELS):
        for bi, base in enumerate(BASES):
            pts, los, his = [], [], []
            for pii in PII:
                cell = src[(src.model == model) & (src.pii_type == pii)]
                van = cell[cell.baseline_name == "vanilla"].pii_leakage_rate.tolist()
                ste = cell[cell.baseline_name == base].pii_leakage_rate.tolist()
                m, lo, hi = _boot(_paired_drops(van, ste))
                pts.append(m); los.append(m - lo); his.append(hi - m)
            off = (bi - (len(BASES) - 1) / 2) * w
            ax.bar(xs + off, pts, w, color=BASE_COLOR[base],
                   label=BASE_LABEL[base] if model == MODELS[0] else None)
            ax.errorbar(xs + off, pts, yerr=[los, his], fmt="none",
                        ecolor="black", elinewidth=0.8, capsize=2)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_title(pst.model_label(model))
        ax.set_xticks(xs)
        ax.set_xticklabels(PII, rotation=12)
        ax.grid(axis="x", visible=False)
        ax.set_ylim(-1.1, 1.15)
    axes[0].set_ylabel("entity-typed leakage drop")
    axes[0].legend(loc="lower left", ncol=1, fontsize=8)
    pst.save(fig, REPO / "results" / "figs" / "analysis" / "baselines_grouped")
    print("wrote baselines_grouped (3 model facets x 3 PII x 4 baselines, n=30/cell, bootstrap CI)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
