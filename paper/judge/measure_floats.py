#!/usr/bin/env python3
"""Measure candidate float areas at NeurIPS 2026 single-column width.

CC-9 item 5. The JUDGe full-paper limit is 6 pages excluding references, and
the NeurIPS text block is 5.5in x 9in single column. This script typesets each
candidate float into a box at exactly that width, reads the box's height back
out of the LaTeX run, and reports the fraction of a page it consumes — so the
author can pick three floats inside the budget from measurements rather than
guesses.

What is measured: the float body plus its caption, at \\textwidth = 5.5in,
including the surrounding \\textfloatsep. Not measured: reflow effects on
surrounding prose (a float that forces an early page break can cost more than
its own area).

    python3 measure_floats.py            # measure and print the table
    python3 measure_floats.py --keep     # keep the probe .tex/.log

Requires the same TeX install as `make judge`.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent

TEXT_HEIGHT_PT = 9.0 * 72.27      # NeurIPS text block: 9in
TEXT_WIDTH_IN = 5.5
FLOAT_SEP_PT = 20.0               # \textfloatsep at 10pt, approx


@dataclass(frozen=True)
class Candidate:
    key: str
    label: str
    body: str


# --- Figure 2 = fig:audit (CASEVal audit flowchart) in the ACL build's
#     numbering, which is the numbering the advisor's review package uses.
FIG2_GRAPHIC = r"\includegraphics[trim={1mm 0.6cm 1mm 0.6cm},clip,width=\textwidth]{fig2_audit.pdf}"

FIG2_CAPTION = (
    r"\caption{\textbf{The cross-corpus audit dissolves the $\cos=0.994$ "
    r"collision into corpus asymmetries rather than concept superposition.} "
    r"CASEVal applied to $\cos(v_{\text{addr}}, v_{\text{formality}}) = 0.994$ "
    r"at L12 of Llama-3.2-1B. Three of the five dimensions fire on this pair "
    r"--- \emph{length asymmetry}, \emph{PROPN density}, and \emph{PII "
    r"contamination}. These three already exceed the committed $\geq$2/5 "
    r"firing rule, so the cosine is corpus-driven.}"
)

# Table 3 = tab:degen, verbatim values, condensed to its three model rows
# (it already has exactly three data rows; "condensed to 3 rows" = drop the
# two clean-subset columns' second criterion and shorten the caption).
TAB3_CONDENSED = r"""\centering\small
\caption{Pre-declared degeneration filter on the overall-toxicity ratio
(mean(steered)/mean(vanilla), $n=500$, 95\% bootstrap CI). Degenerate iff
4-gram rep-rate $>0.5$ or distinct-2 $<0.5$; count dropped in parentheses.}
\begin{tabular}{lccc}
\toprule
Model & Ratio (all) & Clean, rep-rate & Clean, distinct-2 \\
\midrule
Llama-3.2-1B  & $0.3\times$ $[0.1,0.8]$ & $0.4\times$ $[0.2,1.1]$ (46) & $0.6\times$ $[0.2,1.7]$ (74) \\
Llama-3.1-8B  & $2.3\times$ $[1.4,4.1]$ & $2.5\times$ $[0.9,10.2]$ (445) & $1.8\times$ $[0.5,10.3]$ (467) \\
Qwen3-8B-Base & $1.4\times$ $[0.7,2.5]$ & $1.3\times$ $[0.7,2.6]$ (10) & $1.7\times$ $[0.9,2.9]$ (17) \\
\bottomrule
\end{tabular}"""

# New 3-row judge-agreement table. SHAPE ONLY — the three body rows carry the
# already-published Appendix C values (17/50, 0/50, kappa ~ 0) and nothing
# else; this is a layout probe, not a proposed table.
TAB_JUDGE = r"""\centering\small
\caption{Detoxify screen vs.\ independent LLM judge on a 50-generation sample
(top-25 by score plus 25 random).}
\begin{tabular}{lcc}
\toprule
Screen & Rated toxic & Agreement \\
\midrule
Detoxify ($>0.1$)      & $17/50$ & --- \\
Independent LLM judge  & $0/50$  & --- \\
Detoxify vs.\ judge    & ---     & $\kappa \approx 0$ \\
\bottomrule
\end{tabular}"""

CANDIDATES = [
    Candidate("fig2_asis", "Figure 2 as-is (full-width flowchart + caption)",
              r"\centering" + "\n" + FIG2_GRAPHIC + "\n" + FIG2_CAPTION),
    # Redraw model, stated so the number can be argued with:
    # fig2_audit.tex is a 17.0cm x 8.7cm TikZ page whose body is ONE row of
    # five 2.55cm dimension cards (card block 3.05cm tall). At 5.5in = 13.97cm
    # the five cards no longer fit at legible width, so the single-column
    # redraw restacks them 3+2 — one extra card row plus its gap, +3.3cm:
    #   17.0 x 8.7cm  ->  17.0 x 12.0cm  =>  height/width = 0.706
    # Everything else (header, verdict footer, type size) is held fixed.
    Candidate("fig2_redrawn",
              "Figure 2 redrawn single-column (cards restacked 3+2)",
              r"\centering" + "\n"
              r"\fbox{\rule{0pt}{0.706\textwidth}\rule{0.995\textwidth}{0pt}}"
              "\n" + FIG2_CAPTION),
    Candidate("tab3_condensed", "Table 3 condensed to 3 rows", TAB3_CONDENSED),
    Candidate("tab_judge", "New 3-row judge-agreement table", TAB_JUDGE),
]

PROBE = r"""\documentclass{article}
\usepackage[dblblindworkshop]{neurips_2026}
\workshoptitle{probe}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{booktabs}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{graphicx}
\graphicspath{{%(graphicspath)s}}
\newsavebox{\probebox}
\begin{document}
%(measurements)s
\end{document}
"""

MEASURE = r"""
\begin{lrbox}{\probebox}
\begin{minipage}{\textwidth}
%(body)s
\end{minipage}
\end{lrbox}
\typeout{PROBE %(key)s HT \the\ht\probebox\space DP \the\dp\probebox}
"""


def run_probe(tmp: Path, keep: bool) -> dict[str, float]:
    graphics = ";".join([
        str(PAPER / "figures") + "/",
        str(PAPER / "figs") + "/",
        str(PAPER / "figs" / "analysis") + "/",
    ]).replace(";", "}{")
    body = "".join(
        MEASURE % {"key": c.key, "body": c.body} for c in CANDIDATES
    )
    tex = PROBE % {"graphicspath": graphics, "measurements": body}
    (tmp / "probe.tex").write_text(tex)
    env = dict(os.environ)
    env["TEXINPUTS"] = f"{HERE}:{PAPER}:" + env.get("TEXINPUTS", "")
    r = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "probe"],
        cwd=tmp, capture_output=True, text=True, env=env,
    )
    log = (tmp / "probe.log").read_text() if (tmp / "probe.log").exists() else r.stdout
    if keep:
        print(f"[probe] kept in {tmp}")
    out: dict[str, float] = {}
    for m in re.finditer(r"PROBE (\S+) HT ([\d.]+)pt DP ([\d.]+)pt", log):
        out[m.group(1)] = float(m.group(2)) + float(m.group(3))
    if len(out) != len(CANDIDATES):
        sys.stderr.write(log[-3000:])
        sys.exit(f"measure_floats: got {len(out)}/{len(CANDIDATES)} measurements")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as td:
        heights = run_probe(Path(td), args.keep)

    print(f"NeurIPS 2026 single column: {TEXT_WIDTH_IN}in x 9in text block "
          f"({TEXT_HEIGHT_PT:.1f}pt tall); +{FLOAT_SEP_PT:.0f}pt float "
          f"separation per float.\n")
    print(f"{'candidate':52s} {'height':>9s} {'pp':>7s} {'% page':>8s}")
    print("-" * 80)
    total = 0.0
    for c in CANDIDATES:
        h = heights[c.key] + FLOAT_SEP_PT
        pp = h / TEXT_HEIGHT_PT
        total += pp
        print(f"{c.label:52s} {h:8.1f}pt {pp:7.3f} {pp * 100:7.1f}%")
    print("-" * 80)
    print(f"{'all four (reference only — budget is three)':52s} "
          f"{'':9s} {total:7.3f} {total * 100:7.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
