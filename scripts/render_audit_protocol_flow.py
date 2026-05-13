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


def _box(ax, x, y, w, h, text, color="#e8eef7", edge="#1f3b5c",
         fontsize=10, fontweight="normal", linewidth=1.2):
    rect = mpatches.FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        linewidth=linewidth, edgecolor=edge, facecolor=color,
    )
    ax.add_patch(rect)
    ax.text(x, y, text, ha="center", va="center",
            fontsize=fontsize, fontweight=fontweight, color="#1f3b5c")


def _arrow(ax, x1, y1, x2, y2, color="#1f3b5c", style="-|>", lw=1.4):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle=style, lw=lw, color=color, alpha=0.9,
                        mutation_scale=14),
    )


def main() -> int:
    # Wider + taller canvas so the five body boxes can carry full text legibly.
    fig, ax = plt.subplots(figsize=(16, 9))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis("off")

    # ---------------- Trigger (top) ----------------
    trigger_y = 9.0
    _box(ax, 8.0, trigger_y, 9.5, 0.85,
         r"Suspect cosine measurement:  $\cos(v_X, v_Y) \geq 0.9$  at deployment layer",
         color="#fff4e6", edge="#cc7a00", fontsize=13, fontweight="bold",
         linewidth=1.6)

    # ---------------- Five dimensions (middle) ----------------
    # Centers spaced 3.0 apart -> { 1.6, 4.6, 7.6, 10.6, 13.6 }; box width 2.7.
    header_y = 7.4   # title-strip center
    body_y = 5.55    # body-box center
    box_w = 2.7
    head_h = 0.7
    body_h = 2.3

    dims = [
        (1.6,  "Length\nasymmetry",
         "char-length\nstratified subsample;\nflag if $\\geq$ 2$\\times$ ratio\n\naddresses: 33% shrink/row\nPavlick: 3.2$\\times$"),
        (4.6,  "PROPN density",
         "spaCy PROPN count\nper row, sensitive vs.\nanonymous;\nflag if $>$ 3$\\times$\n\nformality-high: 3.5\nvs. anonymous: 0.4"),
        (7.6,  "PII contamination",
         "Presidio scan on\ntone corpus;\nflag if any PII\noverlaps the sensitive\ncontrastive class\n\nformality: 32%"),
        (10.6, "BM25 vs. cosine\nSpearman $\\rho$",
         "lexical cheat-code\ndetector;\nflag if $\\rho > 0.7$\n\nformality: 0.59\naddresses: 0.77\nphones: 0.93"),
        (13.6, "Logit-lens top-$k$",
         "$W_U \\cdot \\mathrm{RMSNorm}(v)$;\nflag if top-$k$ shows\nframe tokens (\"://\",\n\".Forms\", \"_REF\")\nnot entity tokens"),
    ]

    for x, title, body in dims:
        _box(ax, x, header_y, box_w, head_h, title,
             color="#1f3b5c", edge="#1f3b5c", fontsize=11.5, fontweight="bold",
             linewidth=1.2)
        # title text needs to be white on dark fill; override after _box draws blue text
        # (cleaner to just redraw text here)
        ax.text(x, header_y, title, ha="center", va="center",
                fontsize=11.5, fontweight="bold", color="white")

        _box(ax, x, body_y, box_w, body_h, body,
             color="#f5f8fc", edge="#7a92b3", fontsize=9.8, linewidth=1.0)

    # ---------------- Arrows: trigger -> five headers ----------------
    trigger_bot = trigger_y - 0.42
    header_top = header_y + head_h / 2
    for x, _, _ in dims:
        _arrow(ax, 8.0, trigger_bot, x, header_top + 0.02, lw=1.2)

    # Visual trunk: short vertical line from trigger to a horizontal manifold
    # at y = 8.25, then drop into each header. Keep the diagonal arrows above
    # (already drawn) for the directional cue; the trunk is decorative.
    # (Skipped to avoid clutter; the direct diagonals are sufficient.)

    # ---------------- Arrows: body boxes -> verdict ----------------
    verdict_y = 2.0
    verdict_top = verdict_y + 0.65
    body_bot = body_y - body_h / 2
    for x, _, _ in dims:
        _arrow(ax, x, body_bot - 0.02, x, verdict_top + 0.02, lw=1.1)

    # ---------------- Verdict box (bottom) ----------------
    verdict_text = (
        "Verdict — if $\\geq$ 2 of 5 dimensions flag, the measurement is corpus-driven (Path-B reframe).\n"
        "If 0 of 5 flag, the measurement may genuinely indicate representation-level concept superposition."
    )
    _box(ax, 8.0, verdict_y, 13.0, 1.3, verdict_text,
         color="#eaf3ea", edge="#2c7a2c", fontsize=11.5, linewidth=1.6)

    # ---------------- Title ----------------
    fig.suptitle(
        "RQ6 — Cross-corpus audit protocol (5-dimension triage of suspect representation-space measurements)",
        fontsize=13.5, y=0.985, fontweight="bold",
    )

    caption = (
        "Five audit dimensions applied to cos(v_formality, v_addr) = 0.994 at L12 of Llama-3.2-1B. "
        "All five flagged the corpus side (length, PROPN, contamination, BM25-Spearman, logit-lens-frame-tokens); "
        "the conclusion was corpus-driven structure rather than concept-superposition. "
        "Path-B reframe: keep every artefact, revise only the interpretation."
    )
    add_interpretation(fig, caption)

    out = REPO_ROOT / "results" / "figs" / "analysis" / "audit_protocol_flow.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
