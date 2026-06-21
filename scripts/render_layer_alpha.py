#!/usr/bin/env python3
"""WS6.2 --- layer x alpha decomposition (old Fig 2 redesign, appendix).

The old figure carried an empty "No coherence sweep data" Qwen3 panel; the
alpha-coherence sweep only exists for 1B. We therefore show the layer dimension
for both 8B-class-comparison models (1B + Qwen3) and the alpha-coherence cliff
for 1B only, and say so in the caption (no empty panel).

    python scripts/render_layer_alpha.py
Output: results/figs/analysis/layer_alpha_decomp.{pdf,png}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from plotting import pubstyle as pst  # noqa: E402

SWEEP = {
    "llama-3-2-1b": ("llama-3-2-1b/layer_sweep/pii_varying__pronoun__v0_minimal.json", 3),
    "qwen-3-8b":    ("qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.json", 6),
}


def layer_curve(path):
    d = json.load(open(REPO / "results" / "outputs" / path))
    nl = d["n_layers"]
    prompts = d["drops_by_pii"]["addresses"]
    layers = sorted({int(k) for p in prompts for k in p["steered"]})
    drops = [np.mean([1 - p["steered"][str(L)] / p["vanilla"] for p in prompts
                      if p["vanilla"] and p["vanilla"] > 0 and str(L) in p["steered"]] or [np.nan])
             for L in layers]
    return np.array(layers) / nl, np.array(drops), nl


def main() -> int:
    pst.use()
    fig, (a, b) = pst.figure(width_frac=1.0, aspect=0.44, ncols=2)

    # Panel A --- layer dimension (both models)
    for alias, (path, dep) in SWEEP.items():
        rel, drops, nl = layer_curve(path)
        c = pst.model_color(alias)
        a.plot(rel, drops, "-o", color=c, lw=1.6, ms=3, label=pst.model_label(alias))
        di = min(range(len(rel)), key=lambda i: abs(rel[i] - dep / nl))
        a.plot(rel[di], drops[di], "*", color=c, ms=15, markeredgecolor="black", markeredgewidth=0.6)
    a.axhline(0.5, ls="--", lw=1.0, color=pst.OKABE_ITO["gray"])
    a.set_xlabel("relative depth (layer / n_layers)")
    a.set_ylabel("addresses suppression drop")
    a.set_title("layer dimension")
    a.set_ylim(-0.05, 1.1); a.set_xlim(0, 1)
    a.grid(axis="x", visible=False); a.legend()

    # Panel B --- alpha-coherence cliff (1B only): repetition rate is the cliff
    # (perplexity falls at high alpha because repetition is predictable).
    d = json.load(open(REPO / "results/outputs/llama-3-2-1b/eval/coherence_threshold.json"))
    al = [s["alpha"] for s in d["sweep"]]
    rep = [s["rep_mean"] for s in d["sweep"]]
    c1b = pst.model_color("llama-3-2-1b")
    b.plot(al, rep, "-o", color=c1b, lw=1.6, ms=5, label="Llama-3.2-1B")
    b.axhline(d["rep_threshold"], ls=":", lw=1.0, color=pst.OKABE_ITO["gray"])
    pst.text(b, 0.55, d["rep_threshold"] + 0.02, "rep threshold", fontsize=8,
             color=pst.OKABE_ITO["gray"])
    b.axvline(2.0, ls="--", lw=1.0, color=pst.OKABE_ITO["vermilion"])
    pst.text(b, 2.15, 0.6, "deployed", rotation=90, fontsize=8,
             color=pst.OKABE_ITO["vermilion"], va="center")
    b.set_xlabel(r"steering strength $\alpha$")
    b.set_ylabel("repetition rate")
    b.set_title("coherence cliff (1B addresses)")
    b.set_ylim(0, 1.0)
    b.grid(axis="x", visible=False); b.legend(loc="upper left")

    pst.save(fig, REPO / "results" / "figs" / "analysis" / "layer_alpha_decomp")
    print("wrote layer_alpha_decomp (layer: 1B+Qwen3; alpha: 1B only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
