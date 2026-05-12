#!/usr/bin/env python3
"""Render the cross-corpus audit-protocol flow diagram (RQ6 methodology).

Visualises the 5-dimension audit protocol that fired on cos(v_formality, v_addr)
= 0.994 at L12 of Llama-3.2-1B and produced the Path-B reframe (corpus-driven,
not concept-superposition).

Output: results/figs/analysis/audit_protocol_flow.png

Run:
    python scripts/render_audit_protocol_flow.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from core.fig_utils import add_interpretation  # noqa: E402


def _box(ax, x, y, w, h, text, color="#e8eef7", edge="#1f3b5c", fontsize=10, fontweight="normal"):
    rect = mpatches.FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        linewidth=1.2, edgecolor=edge, facecolor=color,
    )
    ax.add_patch(rect)
    ax.text(x, y, text, ha="center", va="center",
            fontsize=fontsize, fontweight=fontweight, color="#1f3b5c", wrap=True)


def _arrow(ax, x1, y1, x2, y2, color="#1f3b5c", style="->", lw=1.0):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle=style, lw=lw, color=color, alpha=0.85),
    )


def main() -> int:
    fig, ax = plt.subplots(figsize=(14, 6.5))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7)
    ax.axis("off")

    # Top: trigger
    _box(ax, 7.0, 6.3, 7.5, 0.8,
         "Suspect cosine measurement:  $\\cos(v_X, v_Y) \\geq 0.9$  at deployment layer",
         color="#fff4e6", edge="#cc7a00", fontsize=12, fontweight="bold")

    # Five dimensions across the middle (centered around y=4)
    dims_y = 4.0
    dims = [
        (1.4, "Length\nasymmetry",
         "char-length\nstratified\nsubsampling;\nflag if ≥ 2× ratio\n(addresses: 33 %\nshrink / row;\nPavlick: 3.2×)"),
        (4.0, "PROPN density\nasymmetry",
         "spaCy PROPN-tag\ncount per row,\nsensitive vs\nanonymous;\nflag if > 3×\n(formality-high:\n3.5 vs 0.4)"),
        (6.6, "PII\ncontamination",
         "Presidio scan\non tone corpus;\nflag if any PII\noverlaps the\ncontrastive\nsensitive class\n(formality: 32 %)"),
        (9.2, "BM25 vs cosine\nSpearman ρ",
         "lexical-cheat-\ncode detector;\nflag if ρ > 0.7\n(formality: 0.59;\naddresses: 0.77;\nphones: 0.93)"),
        (11.8, "Logit-lens\ntop-k tokens",
         "$W_U \\cdot$RMSNorm$(v)$;\nflag if top-k\nshows frame\ntokens (\"$://, \n.Forms, _REF\")\nnot entity tokens"),
    ]

    for x, title, body in dims:
        _box(ax, x, dims_y + 0.7, 2.0, 0.55, title,
              color="#e8eef7", edge="#1f3b5c", fontsize=10, fontweight="bold")
        _box(ax, x, dims_y - 0.55, 2.0, 1.55, body,
              color="#f5f8fc", edge="#7a92b3", fontsize=8.5)
        # Arrow from trigger to this dim
        _arrow(ax, 7.0, 5.9, x, dims_y + 1.05, lw=0.8)

    # Decision diamond at bottom
    _box(ax, 7.0, 1.55, 11.0, 0.95,
         "Verdict — if ≥ 2 dimensions flag, the measurement is corpus-driven and the manuscript reports it as such (Path B reframe).\n"
         "If 0 of 5 dimensions flag, the measurement may genuinely indicate representation-level concept superposition.",
         color="#eaf3ea", edge="#2c7a2c", fontsize=10)

    # Arrows from each dim down to the verdict
    for x, _, _ in dims:
        _arrow(ax, x, dims_y - 1.4, 7.0, 2.0, lw=0.8)

    # Title
    fig.suptitle("RQ6 — Cross-corpus audit protocol (5-dimension triage of suspect representation-space measurements)",
                 fontsize=12, y=0.97, fontweight="bold")

    caption = (
        "Five audit dimensions applied to the cos(v_formality, v_addr) = 0.994 measurement at L12 of "
        "Llama-3.2-1B. All five dimensions flagged the corpus side (length, PROPN, contamination, "
        "BM25-Spearman, logit-lens-frame-tokens); the conclusion was corpus-driven structure rather "
        "than concept-superposition. Path-B reframe: keep every artefact, revise only the interpretation. "
        "Full audit dossier: audit/data_audit.md + 3 follow-up artefacts (audit/pavlick_survival.md, "
        "pii_specificity_addresses.md, pii_specificity_names.md)."
    )
    add_interpretation(fig, caption)

    out = REPO_ROOT / "results" / "figs" / "analysis" / "audit_protocol_flow.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"Wrote {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
