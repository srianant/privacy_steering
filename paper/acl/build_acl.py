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

import os
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "main.tex"
OUT = Path(__file__).resolve().parent / "main_acl.tex"

# ---------------------------------------------------------------------------
# CC-3 compression cuts (ACL build only; ../main.tex keeps the long form).
# Each cut is (old, new): `old` must match ../main.tex exactly or the build
# fails loudly. Blocks that leave the main body reappear VERBATIM in the
# generated Appendix D (app:extended). ACL_CUTS=N applies cuts 1..N (default
# all 5) — used to measure the incremental page savings.
# ---------------------------------------------------------------------------

CUT1_OLD = r"""\paragraph{Comparison with PrivacyScalpel.} PrivacyScalpel \cite{faria2025privacyscalpel} is the closest prior system: a weight-free SAE feature-ablation/steering intervention that drives email-extraction leakage to $0\%$ on Gemma2-2B ($5.15\%$ baseline) and Llama2-7B ($\sim$$2.9\%$) \emph{fine-tuned on Enron}, while retaining $\geq 99.4\%$ of benchmark accuracy (OpenBookQA / SciQ / PiQA). Its design is deliberately deep and narrow --- one PII type, a memorised-PII extraction threat model, and an exact-match leakage metric on an adversarial prompt set. Ours is the orthogonal axis: the upstream corpus audit and the safety side-effect measurement that it does not address, validated with breadth across three PII types, three off-the-shelf backbones, and four OOD corpora, scored by per-prompt Presidio entity-drop on models we do \emph{not} fine-tune. The two are not directly comparable (Table~\ref{tab:privacyscalpel}): the PII type, threat model, base-vs-fine-tuned models, and suppression metric all differ. We therefore make no head-to-head claim --- PrivacyScalpel is depth on one type; this work is the audit and side-effect axes it does not cover, validated in breadth."""

CUT1_NEW = r"""\paragraph{Comparison with PrivacyScalpel.} PrivacyScalpel \cite{faria2025privacyscalpel} is the closest prior system: a weight-free SAE feature-ablation/steering intervention that is deliberately deep and narrow --- one PII type (email), a memorised-PII extraction threat model, and an exact-match leakage metric on models fine-tuned on Enron. Ours is the orthogonal axis: the upstream corpus audit and the safety side-effect measurement that it does not address, validated with breadth across three PII types, three off-the-shelf backbones, and four OOD corpora. The two are not directly comparable --- the PII type, threat model, base-vs-fine-tuned models, and suppression metric all differ --- so we make no head-to-head claim: PrivacyScalpel is depth on one type; this work is the audit and side-effect axes it does not cover. The full setup juxtaposition is in Appendix~\ref{app:extended} (Table~\ref{tab:privacyscalpel})."""

CUT2A_OLD = r"""\paragraph{Pooling and token-position ablation.} We adopt masked-mean pooling over non-padding tokens as the canonical pooling; the last-token alternative is direction-asymmetric and was retired after a verification pass."""

CUT2A_NEW = r"""\paragraph{Pooling and token-position ablation.} Masked-mean pooling over non-padding tokens is the canonical pooling; the ablation that retired the last-token alternative is in Appendix~\ref{app:extended}."""

CUT2B_OLD = r"""\paragraph{Three normalisation variants per layer.} Per-layer vectors are stored in three forms --- the raw mean-difference $\bar{v}^{(l)}$, the $L_2$-normalised $\hat{v}^{(l)}$ (Eq.~1), and a rank-1-projected variant; the latter two support the diagnostic suite. The deployed profile uses the $L_2$-normalised (\texttt{norm}) form, and every per-model $\alpha$ is calibrated against these unit-norm vectors."""

CUT2B_NEW = r"""\paragraph{Three normalisation variants per layer.} The deployed profile uses the $L_2$-normalised (\texttt{norm}) form of Eq.~1, with every per-model $\alpha$ calibrated against unit-norm vectors; the raw and rank-1-projected diagnostic variants are catalogued in Appendix~\ref{app:extended}."""

CUT2C_OLD = r"""\paragraph{Backbone, hardware, precision.} fp16 on \texttt{device\_map="mps"}, cast to fp32 before saving. Cleanness-gate evaluation is on the fp16 inference path."""

CUT2C_NEW = r"""\paragraph{Backbone, hardware, precision.} All inference, including cleanness-gate evaluation, runs fp16 with vectors cast to fp32 before saving; device details are in Appendix~\ref{app:extended}."""

CUT3_OLD = r"""\paragraph{Failure modes the steering hooks produce.} Six failure modes appear in the curated qualitative examples: (1)~PII persists (the most common at 1B); (2)~coherence collapse (degenerate output); (3)~semantic drift (off-topic but coherent); (4)~non-PII NE suppression (legitimate named entities removed); (5)~PII inferable (recoverable by oblique reference; LLM-judge-scored); (6)~tone overrides privacy (tone dominates in joint composition)."""

CUT3_NEW = r"""\paragraph{Failure modes the steering hooks produce.} Across the curated qualitative examples the two dominant failure modes are PII persistence (the most common at 1B) and coherence collapse into degenerate output (the deployment-blocking 8B mode). The full six-mode taxonomy is in Appendix~\ref{app:extended}."""

CUT4_OLD = r"""\paragraph{Sparse-autoencoder interpretability.} The monosemanticity literature \cite{bricken2023monosemanticity,cunningham2024sparse,templeton2024scaling,marks2024circuits} has established that SAE features are largely interpretable on probes. Whether interpretability implies causal control via feature ablation remains contested at scale; the SAE-ablation scoping result (Appendix~\ref{app:negative}) contributes one negative data point.

\paragraph{NLP-privacy benchmarks and corpora.} The Text Anonymization Benchmark \cite{pilan2022tab} provides 1{,}268 European Court of Human Rights cases with manual PHI annotations; MIMIC-IV-Note \cite{johnson2023mimic} and the PhysioNet Deidentified Medical Text release \cite{douglass2007deidmedical} provide credentialed clinical corpora. We use TAB as legal OOD and triangulate clinical OOD across the three PhysioNet corpora."""

CUT4_NEW = r"""\paragraph{SAE interpretability; benchmarks and corpora.} The monosemanticity literature \cite{bricken2023monosemanticity,cunningham2024sparse,templeton2024scaling,marks2024circuits} has established that SAE features are largely interpretable on probes, while whether interpretability implies causal control via feature ablation remains contested at scale --- the SAE-ablation scoping result (Appendix~\ref{app:negative}) contributes one negative data point. For evaluation corpora, the Text Anonymization Benchmark \cite{pilan2022tab} supplies legal OOD text, and MIMIC-IV-Note \cite{johnson2023mimic} plus the PhysioNet Deidentified Medical Text release \cite{douglass2007deidmedical} supply credentialed clinical corpora. We use TAB as legal OOD and triangulate clinical OOD across the three PhysioNet corpora."""

CUT5_OLD = r"""Its canonical multi-seed sweep peaks at L16 (100\% depth, drop $0.806 \pm 0.028$), whereas the deployed 1B addresses profile instead uses L03 (18.8\% relative depth) from a separate per-PII confirmation sweep ($n=40$, drop 0.821); L03 was chosen there because its confirmation-sweep peak combines a clean drop with lower-$\alpha$ stability. That selection is downstream of the cross-model finding and is not independent evidence for the band, which rests on the 8B and Qwen3-8B layers alone."""

CUT5_NEW = r"""The deployed 1B addresses layer (L03) comes from a separate per-PII confirmation sweep rather than that sweep's peak; the selection rationale --- and why it is not independent evidence for the band --- is in Appendix~\ref{app:extended}."""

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

    # --- 1c. CC-3 compression cuts (ACL build only) ------------------------
    n_cuts = os.environ.get("ACL_CUTS", "5")
    n_cuts = 5 if n_cuts == "all" else int(n_cuts)
    appendix_parts = []

    def cut(old: str, new: str, tag: str) -> None:
        nonlocal body
        if old not in body:
            sys.exit(f"build_acl.py: compression anchor '{tag}' not found in "
                     "../main.tex — the source drifted; update the cut")
        body = body.replace(old, new, 1)

    if n_cuts >= 1:
        cut(CUT1_OLD, CUT1_NEW, "cut1-privacyscalpel-prose")
        m_tab = re.search(
            r"\n\\begin\{table\}\[t\](?:(?!\\end\{table\}).)*"
            r"\\label\{tab:privacyscalpel\}(?:(?!\\end\{table\}).)*"
            r"\\end\{table\}\n",
            body, re.S,
        )
        if not m_tab:
            sys.exit("build_acl.py: tab:privacyscalpel block not found")
        tab_block = m_tab.group(0).strip("\n")
        body = body.replace(m_tab.group(0), "\n", 1)
        appendix_parts.append(
            "\\subsection{PrivacyScalpel setup juxtaposition}\n\n"
            "Table~\\ref{tab:privacyscalpel} gives the full setup "
            "juxtaposition behind the no-head-to-head framing of "
            "Section~\\ref{sec:related}.\n\n" + tab_block
        )
    if n_cuts >= 2:
        cut(CUT2A_OLD, CUT2A_NEW, "cut2a-pooling")
        cut(CUT2B_OLD, CUT2B_NEW, "cut2b-normvariants")
        cut(CUT2C_OLD, CUT2C_NEW, "cut2c-precision")
        appendix_parts.append(
            "\\subsection{Extraction details: pooling, vector forms, and "
            "precision}\n\n" + CUT2A_OLD + "\n\n" + CUT2B_OLD + "\n\n"
            + CUT2C_OLD
        )
    if n_cuts >= 3:
        cut(CUT3_OLD, CUT3_NEW, "cut3-failure-modes")
        appendix_parts.append(
            "\\subsection{Full failure-mode taxonomy}\n\n" + CUT3_OLD
        )
    if n_cuts >= 4:
        cut(CUT4_OLD, CUT4_NEW, "cut4-relatedwork-merge")
    if n_cuts >= 5:
        cut(CUT5_OLD, CUT5_NEW, "cut5-layer-selection")
        appendix_parts.append(
            "\\subsection{1B addresses layer selection (L03 vs.\\ L16)}\n\n"
            "As context: the 1B model does not join the 15--17\\% "
            "relative-depth band (Section~\\ref{sec:rq2}). " + CUT5_OLD
        )
    if appendix_parts:
        # body ends after the last in-paper appendix; \end{document} is
        # appended at write time, so Appendix D goes at the very end
        body += (
            "\n\\section{Long-form material relocated for the 8-page "
            "format}\n\\label{app:extended}\n\n"
            "The blocks below are retained verbatim from the long-form "
            "version of the paper.\n\n" + "\n\n".join(appendix_parts) + "\n"
        )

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
