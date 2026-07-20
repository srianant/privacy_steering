#!/usr/bin/env python3
"""Generate main_acl.tex (ACL ARR two-column format) from ../main.tex.

Content is single-sourced in ../main.tex; this script applies mechanical
format transformations only — no wording, numeric, or claim changes:
  1. swap the arxiv preamble for the ACL one (review mode);
  2. move the Limitations section after Conclusion, before References
     (ACL convention; it stays numbered so \\ref{sec:limitations} resolves);
  3. star wide floats (figure* / table*) for the two-column layout and
     re-point single-column figure widths at \\columnwidth;
  4. stack Eq. 1's two formulas (gathered) so it fits a column;
  5. re-point \\graphicspath, bibliography path, and style.
Run from paper/acl/:  python3 build_acl.py
"""

import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "main.tex"
OUT = Path(__file__).resolve().parent / "main_acl.tex"

# Floats that span both columns in the two-column layout. fig:pipeline is
# already figure* in the source and passes through unchanged.
FULLWIDTH = {
    "fig:audit",          # Figure 3, audit flowchart
    "fig:length-hist",    # 2-panel corpus-length histograms
    "fig:joint-mode",     # 2-panel orthogonalisation summary
    "fig:heatmap",        # 2-panel layer/alpha decomposition
    "tab:positioning",    # Table 1
    "tab:privacyscalpel", # Table 2
    "tab:1b_matrix",      # Table 3 (overflows a single column by 163pt)
    "tab:rq-evidence",    # Table 4
    "tab:caseval-ablation",  # Table 5 (wide 4-column verdict table)
    "tab:degen",          # Table 6 (wide CI columns)
    "tab:detoxify",       # Table 7
}

PREAMBLE = r"""% ============================================================
% GENERATED FILE — do not edit by hand.
% Built by build_acl.py from ../main.tex (single content source).
% ============================================================
\documentclass[11pt]{article}

% Change "review" to "final" for the camera-ready version.
\usepackage[review]{acl}

\usepackage{times}
\usepackage{latexsym}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{microtype}

\usepackage{amsmath,amssymb,amsthm}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{xcolor}

\newtheorem{definition}{Definition}
\newtheorem{procedure}{Procedure}

\newcommand{\cmark}{\textcolor{green!55!black}{\checkmark}}
\newcommand{\xmark}{\textcolor{black!40}{\ensuremath{\times}}}

% Minimal algorithm environment (basictex has no algorithms package).
% Two-column adaptation: the float is a full-width figure*.
\newcounter{algcounter}
\newenvironment{algoblock}[1][tbp]
  {\begin{figure*}[#1]\refstepcounter{algcounter}}
  {\end{figure*}}
\newcommand{\algocaption}[1]{\caption*{\textbf{Algorithm \thealgcounter.}\ #1}}

\graphicspath{{../figs/}{../figures/}}

\title{CASEVal: A Cross-Corpus Audit Protocol for Activation-Steering Claims, with Privacy Steering as a Case Study}

% ARR anonymization: the real author block is intentionally absent from the
% ACL source tree for review. For the camera-ready (final mode), restore the
% four-author block from the \author{...} field of ../main.tex, converted to
% the ACL \author{... \And ...} format.
\author{Anonymous ACL submission \\
  \texttt{anonymous@example.com}}

\begin{document}
"""


def main() -> None:
    src = SRC.read_text()

    # --- body between \begin{document} and \end{document} -----------------
    m = re.search(r"\\begin\{document\}\n(.*)\\end\{document\}", src, re.S)
    if not m:
        sys.exit("build_acl.py: could not find document body in ../main.tex")
    body = m.group(1)

    # --- 1. move Limitations after Conclusion (before References) ---------
    lim = re.search(
        r"\\section\{Limitations\}.*?(?=\\section\{Conclusion\})", body, re.S
    )
    if not lim:
        sys.exit("build_acl.py: could not locate the Limitations section")
    lim_block = lim.group(0)
    body = body.replace(lim_block, "", 1)
    # insert after the Code Availability block, i.e. just before the
    # bibliography; acl.sty already issues \bibliographystyle{acl_natbib},
    # so the source's \bibliographystyle line is dropped, not replaced
    body = body.replace("\\bibliographystyle{plain}\n", lim_block + "\n", 1)
    body = body.replace(
        "\\bibliography{references}", "\\bibliography{../references}", 1
    )

    # --- 1b. ARR anonymization of the Code Availability statement ---------
    # TODO(author): create the anonymous.4open.science mirror of the repo
    # before ARR submission and substitute its real /r/ slug for XXXX below;
    # for the camera-ready, drop this transform so the de-anonymized GitHub
    # URL and repository sentence from ../main.tex flow through unchanged.
    body = re.sub(
        r"released at \\url\{https://github\.com/[^}]*\}; the repository "
        r"documents CASEVal as the headline contribution and links this "
        r"paper\.",
        "released at \\\\url{https://anonymous.4open.science/r/XXXX} "
        "(anonymized for review; de-anonymized on acceptance).",
        body,
        count=1,
    )
    if "github.com" in body:
        sys.exit("build_acl.py: un-anonymized GitHub URL survived the sweep")

    # --- 2. star wide floats; narrow the rest to \columnwidth -------------
    def transform_float(match: re.Match) -> str:
        env, block = match.group(1), match.group(0)
        if any(f"\\label{{{lab}}}" in block for lab in FULLWIDTH):
            block = block.replace(f"\\begin{{{env}}}[t]", f"\\begin{{{env}*}}[t]")
            block = block.replace(f"\\begin{{{env}}}", f"\\begin{{{env}*}}", 1)
            block = block.replace(f"\\end{{{env}}}", f"\\end{{{env}*}}")
            return block
        if env == "figure":
            block = re.sub(
                r"width=(?:[0-9.]+)?\\textwidth", r"width=\\columnwidth", block
            )
        return block

    body = re.sub(
        r"\\begin\{(figure|table)\}.*?\\end\{\1\}",
        transform_float,
        body,
        flags=re.S,
    )

    # --- 3. stack Eq. 1 so it fits a single column ------------------------
    body = body.replace(
        "\\begin{equation}\n\\bar{v}^{(l)}",
        "\\begin{equation}\n\\begin{gathered}\n\\bar{v}^{(l)}",
        1,
    ).replace(
        "\\qquad\n\\hat{v}^{(l)} = \\frac{\\bar{v}^{(l)}}{\\lVert \\bar{v}^{(l)} \\rVert_2},\n\\end{equation}",
        "\\\\\n\\hat{v}^{(l)} = \\frac{\\bar{v}^{(l)}}{\\lVert \\bar{v}^{(l)} \\rVert_2},\n\\end{gathered}\n\\end{equation}",
        1,
    )

    OUT.write_text(PREAMBLE + body + "\\end{document}\n")
    print(f"wrote {OUT.name} from {SRC}")


if __name__ == "__main__":
    main()
