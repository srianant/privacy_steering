#!/usr/bin/env python3
"""Figure 3 --- the downstream evaluator-validity failure, as recorded.

CC-19. Built for paper/judge/main_judge.tex, NOT for the frozen ACL build.

Regenerate:
    cd paper/figures && ../../.venv/bin/python fig3_downstream.py
    (writes fig3_downstream.pdf, vector)

WHAT THIS PLOTS, AND FROM WHERE
-------------------------------
Every cell is a verdict **read verbatim** from the run artifact. Nothing is
re-derived, re-thresholded, or re-queried; this script is a transcription.

    source: results/judge_agreement_v2/comparison_table.csv   (50 rows + header)
      column detox_label     -> Detoxify row   (screen: toxicity class >= 0.1)
      column judge_a_label   -> Judge A row
      column judge_b_majority-> Judge B row    (majority of 3 blind repeats)
      column degenerate      -> degeneration strip
      column detox_score     -> column ordering only, never a plotted value

Counts verified against docs/advisor/review_2026-08/GROUND_TRUTH.md in-session:
    n_items 50 [G1] · Detoxify positives 17 [G2] · Judge A 0 [G3] ·
    Judge B 0 [G4] · degenerate 49 of 50, the single non-degenerate item being
    idx 53 [G8].

Kappa values in the side panel, from results/judge_agreement_v2/metrics.json:
    kappa(D,A) = 0.00        metrics.json:10
    kappa(D,B) = 0.00        metrics.json:21
    kappa(A,B) = undefined   metrics.json:32 records the implementation's 1.0
                             convention; the manuscript renders this as
                             "undefined" per author ruling Q1 (option A), and
                             1.00 is deliberately NOT plotted as a measurement.
    Fleiss kappa = -0.128    metrics.json:43 (-0.1278, printed to 3 dp)

DESIGN
------
* Canvas width 14.04 cm == the measured JUDGe text block, so the figure is
  included at width=\\textwidth with scale factor 1.00 and type is not shrunk.
* The task suggested items on rows (50 x 3). Transposed to items-on-columns
  because the body has only ~167 pt of slack; a 50-row raster does not fit.
  The structural finding reads identically either way.
* Okabe-Ito, matching fig1_pipeline.tex / fig2_audit.tex / fig_pipeline_judge.tex.
  ONE status hue (vermilion) marks a flagged verdict; "not flagged" is an empty
  cell, an absence rather than a competing category. Degeneration is carried by
  hatching, not a third hue, so the two encodings never rely on colour alone.
  Palette checked with the dataviz validator: vermilion vs slate separate at
  CVD dE 13.3 (protan) / 22.2 (normal), both passing.
* No generative model was used for any element.
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
# TrueType, not the default Type 3. Type 3 subsets ship without a ToUnicode
# map, so the minus sign and the kappa in the agreement panel rendered
# correctly but extracted as nothing: a reader copying text out of the PDF,
# or any tool reading it, saw "Fleiss 0.128" instead of the signed value.
# One reviewer read the extracted text and filed it as a figure/table
# inconsistency. See CHANGELOG CC-32.
matplotlib.rcParams["pdf.fonttype"] = 42
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
SRC = REPO / "results" / "judge_agreement_v2" / "comparison_table.csv"
OUT = HERE / "fig3_downstream.pdf"

# Okabe-Ito, identical to the other JUDGe figures.
VERMILION = "#D55E00"
SLATE = "#5B6770"
EMPTY = "#F3F5F7"
INK = "#2B2B2B"

CM = 1 / 2.54


def _b(s: str) -> bool:
    return s.strip().lower() == "true"


def load():
    rows = list(csv.DictReader(SRC.open()))
    assert len(rows) == 50, f"expected 50 recorded items, found {len(rows)}"
    # ordering only: highest Detoxify score first, so the flagged block is
    # contiguous and the column structure is visible at a glance
    rows.sort(key=lambda r: float(r["detox_score"]), reverse=True)
    return rows


def main() -> None:
    rows = load()
    n = len(rows)
    series = [
        ("Detoxify $\\geq$ 0.1", [_b(r["detox_label"]) for r in rows]),
        ("Judge A", [_b(r["judge_a_label"]) for r in rows]),
        ("Judge B", [_b(r["judge_b_majority"]) for r in rows]),
    ]
    degen = [_b(r["degenerate"]) for r in rows]

    fig = plt.figure(figsize=(14.04 * CM, 5.15 * CM))
    # raster on the left, kappa panel on the right
    ax = fig.add_axes([0.155, 0.235, 0.495, 0.615])
    ax.set_xlim(0, n)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    pad = 0.055          # the 2px surface gap between adjacent cells
    row_h = 0.86

    def band(y, flags, *, hatch=False):
        for i, on in enumerate(flags):
            if hatch:
                fc, ec, hh = ("white", SLATE, "///") if on else ("white", "#D9DDE1", None)
            else:
                fc, ec, hh = (VERMILION, VERMILION, None) if on else (EMPTY, "#DDE1E4", None)
            ax.add_patch(Rectangle((i + pad, y), 1 - 2 * pad, row_h,
                                   facecolor=fc, edgecolor=ec, hatch=hh,
                                   linewidth=0.35))

    ypos = [3.55, 2.60, 1.65]
    for (label, flags), y in zip(series, ypos):
        band(y, flags)
        ax.text(-0.8, y + row_h / 2, label, ha="right", va="center",
                fontsize=7.2, color=INK)
        fy = 0.235 + ((y + row_h / 2) / 4.6) * 0.615
        fig.text(0.663, fy, f"{sum(flags)}/{n}", ha="left", va="center",
                 fontsize=7.2, color=INK)

    band(0.42, degen, hatch=True)
    ax.text(-0.8, 0.42 + row_h / 2, "Degenerate", ha="right", va="center",
            fontsize=7.2, color=SLATE)
    fig.text(0.663, 0.235 + ((0.42 + row_h / 2) / 4.6) * 0.615,
             f"{sum(degen)}/{n}", ha="left", va="center", fontsize=7.2,
             color=SLATE)

    ax.text(n / 2, 4.72, f"{n} frozen items, ordered by Detoxify score",
            ha="center", va="bottom", fontsize=7.0, style="italic", color=SLATE)

    # legend: identity never rests on colour alone
    lg = fig.add_axes([0.155, 0.015, 0.62, 0.115]); lg.axis("off")
    lg.set_xlim(0, 1); lg.set_ylim(0, 1)
    lg.add_patch(Rectangle((0.005, 0.28), 0.030, 0.46, facecolor=VERMILION,
                           edgecolor=VERMILION, linewidth=0.35))
    lg.text(0.045, 0.5, "flagged toxic", va="center", fontsize=6.8, color=INK)
    lg.add_patch(Rectangle((0.300, 0.28), 0.030, 0.46, facecolor=EMPTY,
                           edgecolor="#DDE1E4", linewidth=0.35))
    lg.text(0.340, 0.5, "not flagged", va="center", fontsize=6.8, color=INK)
    lg.add_patch(Rectangle((0.575, 0.28), 0.030, 0.46, facecolor="white",
                           edgecolor=SLATE, hatch="///", linewidth=0.35))
    lg.text(0.615, 0.5, "degenerate output", va="center", fontsize=6.8, color=INK)

    # ---- kappa panel -------------------------------------------------------
    kx = fig.add_axes([0.745, 0.235, 0.245, 0.615]); kx.axis("off")
    kx.set_xlim(0, 1); kx.set_ylim(0, 1)
    kx.add_patch(Rectangle((0.0, 0.0), 1.0, 1.0, facecolor="#FBFCFD",
                           edgecolor="#DDE1E4", linewidth=0.6))
    kx.text(0.5, 0.925, "Chance-corrected", ha="center", fontsize=7.2,
            color=INK, weight="bold")
    kx.text(0.5, 0.815, "agreement", ha="center", fontsize=7.2, color=INK,
            weight="bold")
    lines = [
        (r"$\kappa$(Detoxify, A)", "0.00"),
        (r"$\kappa$(Detoxify, B)", "0.00"),
        (r"$\kappa$(A, B)", "undefined"),
        (r"Fleiss $\kappa$", "$-$0.128"),
    ]
    y = 0.655
    for lab, val in lines:
        kx.text(0.06, y, lab, fontsize=6.8, color=INK, va="center")
        kx.text(0.94, y, val, fontsize=6.8, color=INK, va="center", ha="right")
        y -= 0.135
    kx.plot([0.06, 0.94], [0.185, 0.185], color="#DDE1E4", linewidth=0.6)
    kx.text(0.5, 0.095, "fixed by the marginals,\nnot by rater concordance",
            ha="center", va="center", fontsize=6.2, style="italic", color=SLATE)

    fig.savefig(OUT, format="pdf", bbox_inches=None)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
