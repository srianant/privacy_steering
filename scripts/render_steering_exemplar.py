#!/usr/bin/env python3
"""WS6.2 --- steering-results exemplar (old Fig 1 redesign -> budget Fig 3).

Replaces the 3-panel per-entity sweep with ONE annotated exemplar panel for
addresses: per-layer suppression drop vs relative depth for all three models on a
shared x-axis, the committed cleanness-gate line (drop >= 0.5), a star at each
deployed layer, and the 15-17% relative-depth convergence band shaded (the two
8B-class backbones cluster there; 1B does not). Names/phones sweeps move to the
appendix; the old in-image footnote moves to the caption.

    python scripts/render_steering_exemplar.py
Output: results/figs/analysis/steering_exemplar_addresses.{pdf,png}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from plotting import pubstyle as pst  # noqa: E402

# per-model addresses sweep (deployed corpus: pii_varying / pronoun / v0_minimal) + deployed layer
SWEEP = {
    "llama-3-2-1b": ("llama-3-2-1b/layer_sweep/pii_varying__pronoun__v0_minimal.json", 3),
    "llama-3-1-8b": ("llama-3-1-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.json", 5),
    "qwen-3-8b":    ("qwen-3-8b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.json", 6),
}
GATE = 0.5          # committed cleanness drop threshold
BAND = (0.15, 0.17)  # observed 8B-class convergence band


def layer_curve(path: str):
    d = json.load(open(REPO / "results" / "outputs" / path))
    n_layers = d["n_layers"]
    prompts = d["drops_by_pii"]["addresses"]
    layers = sorted({int(k) for p in prompts for k in p["steered"]})
    drops = []
    for L in layers:
        vals = [1 - p["steered"][str(L)] / p["vanilla"]
                for p in prompts if p["vanilla"] and p["vanilla"] > 0 and str(L) in p["steered"]]
        drops.append(np.mean(vals) if vals else np.nan)
    rel = np.array(layers) / n_layers
    return rel, np.array(drops), n_layers


def main() -> int:
    pst.use()
    fig, ax = pst.figure(width_frac=0.78, aspect=0.62)
    ax.axvspan(BAND[0], BAND[1], color=pst.OKABE_ITO["yellow"], alpha=0.35, zorder=0)
    ax.axhline(GATE, ls="--", lw=1.0, color=pst.OKABE_ITO["gray"], zorder=1)

    for alias, (path, dep) in SWEEP.items():
        rel, drops, nl = layer_curve(path)
        di = min(range(len(rel)), key=lambda i: abs(rel[i] - dep / nl))
        if alias == "llama-3-2-1b":
            # 1B does not join the band -> faded gray background line
            ax.plot(rel, drops, "-", color=pst.OKABE_ITO["gray"], lw=1.1, alpha=0.45,
                    label=pst.model_label(alias) + " (does not converge)", zorder=1.5)
            ax.plot(rel[di], drops[di], "*", color=pst.OKABE_ITO["gray"], ms=13,
                    alpha=0.6, zorder=1.6)
        else:
            c = pst.model_color(alias)
            ax.plot(rel, drops, "-", color=c, lw=1.8, marker="o", ms=3.5,
                    label=pst.model_label(alias), zorder=2)
            ax.plot(rel[di], drops[di], "*", color=c, ms=17, markeredgecolor="black",
                    markeredgewidth=0.7, zorder=3)

    pst.text(ax, (BAND[0] + BAND[1]) / 2, 1.04, "15-17% band", ha="center",
             fontsize=9, color=pst.OKABE_ITO["gray"])
    pst.text(ax, 0.62, GATE + 0.02, "cleanness gate", fontsize=9, color=pst.OKABE_ITO["gray"])
    ax.set_xlabel("relative depth (layer / n_layers)")
    ax.set_ylabel("addresses suppression drop")
    ax.set_ylim(-0.05, 1.12)
    ax.set_xlim(0, 1)
    ax.legend(loc="upper right")
    ax.grid(axis="x", visible=False)
    pst.save(fig, REPO / "results" / "figs" / "analysis" / "steering_exemplar_addresses")
    print("wrote steering_exemplar_addresses (3 models, addresses; gate line + deployed stars + 15-17% band)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
