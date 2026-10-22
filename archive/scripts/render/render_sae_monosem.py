#!/usr/bin/env python3
"""WS6.2 --- SAE monosemanticity counts (old Fig 6 redesign, appendix).

Readable stacked bar: of the top-10 SAE features per (PII x layer) cell, how many
are monosemantic / polysemantic / noise (hand-coded verdicts in
src/sae/disentanglement_figs.py::VERDICTS). Phones are the most monosemantic
(9/10 at both layers); addresses and names sit at 5-6/10.

    python scripts/render_sae_monosem.py
Output: results/figs/llama-3-2-1b/sae/sae_monosemanticity_counts.{pdf,png}
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
import sae.disentanglement_figs as D  # noqa: E402
from plotting import pubstyle as pst  # noqa: E402

CATS = ["mono", "poly", "noise"]
CAT_COLOR = {"mono": pst.OKABE_ITO["green"], "poly": pst.OKABE_ITO["orange"], "noise": pst.OKABE_ITO["gray"]}
ORDER = [("addresses", 8), ("addresses", 12), ("names", 8), ("names", 12), ("phones", 8), ("phones", 12)]


def main() -> int:
    pst.use()
    v = D.VERDICTS_PER_ALIAS.get("llama-3-2-1b", {})
    tallies = {cell: Counter(v[cell].values()) for cell in ORDER if cell in v}
    cells = [c for c in ORDER if c in tallies]
    labels = [f"{p[:4]}\nL{L:02d}" for p, L in cells]

    fig, ax = pst.figure(width_frac=0.78, aspect=0.6)
    x = np.arange(len(cells))
    bottom = np.zeros(len(cells))
    for cat in CATS:
        vals = [tallies[c].get(cat, 0) for c in cells]
        ax.bar(x, vals, 0.7, bottom=bottom, color=CAT_COLOR[cat], label=cat)
        for xi, (val, b0) in enumerate(zip(vals, bottom)):
            if val:
                pst.text(ax, xi, b0 + val / 2, str(val), ha="center", va="center",
                         fontsize=9, color="white" if cat != "noise" else "black", fontweight="bold")
        bottom += vals
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylabel("top-10 SAE features")
    ax.set_ylim(0, 10.5)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.12))
    pst.save(fig, REPO / "results" / "figs" / "llama-3-2-1b" / "sae" / "sae_monosemanticity_counts")
    for c in cells:
        print(f"{c}: {dict(tallies[c])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
