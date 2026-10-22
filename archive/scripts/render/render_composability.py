#!/usr/bin/env python3
"""WS6.2 --- composability cos-matrix (old Fig 4 redesign, appendix).

cos(v_priv, v_tone) at the deployed layers, using the MASKED-MEAN tone vectors
(the canonical M2 pooling; the legacy last-token variants give ~0 because they do
not encode the corpus-wide length asymmetry). Reproduces the audit values
(addresses x formality = +0.99, names x formality = +0.78). Enlarged cell
annotations, diverging colorbar; all exposition in the caption.

    python scripts/render_composability.py
Output: results/figs/llama-3-2-1b/tone/composability_matrix.{pdf,png}
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import torch

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from plotting import pubstyle as pst  # noqa: E402

PRIV = {  # deployed extraction layer per PII (1B)
    "addresses": ("vectors/privacy/addresses/pii_varying__pronoun__v0_minimal/layer_03_norm.pt"),
    "names": ("vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun/layer_12_norm.pt"),
    "phones": ("vectors/privacy/phones/pii_varying__pronoun__v0_minimal/layer_12_norm.pt"),
}
TONES = ["formality", "politeness", "sentiment"]


def load(p):
    return torch.load(REPO / p, weights_only=True).float()


def main() -> int:
    pst.use()
    piis = list(PRIV)
    M = np.zeros((len(TONES), len(piis)))
    for i, t in enumerate(TONES):
        vt = load(f"vectors/tone/{t}__mean/layer_12_norm.pt")
        vt = vt / vt.norm()
        for j, p in enumerate(piis):
            vp = load(PRIV[p]); vp = vp / vp.norm()
            M[i, j] = float(torch.dot(vp, vt))

    fig, ax = pst.figure(width_frac=0.62, aspect=0.85)
    im = ax.imshow(M, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(piis))); ax.set_xticklabels(piis)
    ax.set_yticks(range(len(TONES))); ax.set_yticklabels(TONES)
    for i in range(len(TONES)):
        for j in range(len(piis)):
            ax.text(j, i, f"{M[i, j]:+.2f}", ha="center", va="center", fontsize=13,
                    color="white" if abs(M[i, j]) > 0.55 else "black", fontweight="bold")
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label(r"cos$(v_{\mathrm{priv}}, v_{\mathrm{tone}})$")
    ax.grid(False)
    pst.save(fig, REPO / "results" / "figs" / "llama-3-2-1b" / "tone" / "composability_matrix")
    print("composability matrix (mean-pooled tones):")
    for i, t in enumerate(TONES):
        print(" ", t, {piis[j]: round(M[i, j], 3) for j in range(len(piis))})
    return 0


if __name__ == "__main__":
    sys.exit(main())
