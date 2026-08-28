#!/usr/bin/env python3
# =============================================================================
# FROZEN — ARR path deferred per advisor 2026-07-26; do not modify without
# author instruction.
#
# ARR's multiple-submission policy does not permit a parallel refereed-workshop
# submission, so ARR was dropped and JUDGe (NeurIPS 2026 workshop, deadline
# 2026-08-29) is the sole submission target. This build is retained, not
# retired: `make acl` must keep working, and this directory stays the copy of
# record. The original freeze point is git tag `acl-freeze-2026-07-25`
# (commit ff02b92f).
#
# Re-frozen 2026-08-28 as `acl-freeze-2026-08-28`. main_acl.tex was regenerated
# from ../main.tex to pick up the cleanness-gate correction (30 of 46 / 65% ->
# 27 of 46 / 59%; 30 was drop_and_std, the two-way conjunction, mislabelled as
# the three-way gate). Verified as numbers-only: 21 pages before and after,
# 13,327 word tokens both, and 16 word-level differences, every one of them
# 30 -> 27 or 65% -> 59%.
#
# The active manuscript target is paper/judge/ (`make judge`). Numeric values
# shared by both builds live in paper/values.py — edit there, not here.
# =============================================================================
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

# CC-9: numerics shared with the JUDGe build come from paper/values.py, so no
# headline number, CI bracket, or Procedure 1 threshold is a literal in two
# generators. `@@key@@` markers in generated text are resolved by values.subst.
# Anchor strings (CUT*_OLD) stay literal on purpose: they are quotations of
# ../main.tex used as fail-loud matchers, not independent assertions of a value.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from values import subst  # noqa: E402

# ---------------------------------------------------------------------------
# CC-3 compression cuts 1-5 + CC-7 cuts 6-12 (ACL build only; ../main.tex
# keeps the long form). Each cut is (old, new): `old` must match ../main.tex
# exactly or the build fails loudly. Blocks that leave the main body reappear
# VERBATIM in the generated Appendix D (app:extended). ACL_CUTS=N applies
# cuts 1..N (default all 12) — used to measure the incremental page savings.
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

# ---------------------------------------------------------------------------
# CC-7 compression cuts (advisor-amended revised cut list, 2026-07-25 letter).
# Same contract as CC-3: ACL build only, anchors must match ../main.tex
# exactly, every relocated block reappears VERBATIM in Appendix D. Cuts are
# numbered 6..12; ACL_CUTS=N applies cuts 1..N (default all 12).
#   6  merged CASEVal summary table (result-centric, author-selected) in §4;
#      full tab:1b_matrix / tab:rq-evidence / tab:caseval-ablation -> appendix
#   7  fig:threshold-sensitivity -> appendix (prose statement stays in §3.1.1)
#   8  Algorithm 1 -> appendix; one-sentence procedural summary in place
#   9  Discussion reduced ~50%: cross-model restatement ¶ removed; §5.1 intro,
#      layer-patterns, dual-use, SAE ¶s condensed (guidance ¶ kept verbatim)
#   10 §3.2/§3.3 corpus + protocol detail collapsed; OOD corpus-statistics
#      table added to the appendix
#   11 §4.1-4.2.1 transitional restatements tightened (no numeric changes)
#   12 §1.1 research-question bullets merged into prose
# ---------------------------------------------------------------------------

# --- cut 6: merged CASEVal summary table (result-centric design B) ---------

CUT6_INTRO_OLD = r"""We present results audit-first: Section~\ref{sec:rq6} establishes CASEVal on the $\cos=0.994$ case, then the privacy-steering case study shows what an audit-gated pipeline does and does not support across scale, domain, and safety. Table~\ref{tab:rq-evidence} maps each research question to its final claim, status, models tested, sample size ($n$), evaluation scale, primary metric, and principal caveat; the subsections below give the per-RQ detail. Dataset sizes and the strongest-evidence file per RQ are enumerated in the released repository."""

CASEVAL_SUMMARY_TABLE = subst(r"""\begin{table}[t]
\centering\scriptsize
\setlength{\tabcolsep}{2pt}
\caption{\textbf{CASEVal summary.} Headline findings with values, uncertainty, and RQ tags, condensing the per-criterion sweep matrix, the research-question evidence map, and the leave-one-out dimension ablation. Full per-cell results in Tables~\ref{tab:1b_matrix}--\ref{tab:caseval-ablation} (Appendix~\ref{app:extended}).}
\label{tab:caseval-summary}
\begin{tabular}{@{}p{3.2cm} p{1.5cm} p{1.9cm} l@{}}
\toprule
Headline finding & Value & 95\% CI / dispersion & RQ \\
\midrule
formality$\times$addresses cosine collision is corpus-driven ($@@dims_fired@@$ dimensions fire; survives every leave-one-out ablation; safety control clean at $@@safety_control@@$) & $\cos = @@cos_headline@@$ & verdict invariant under ablation and thresholds & RQ-A \\
\addlinespace
Deployed (model $\times$ PII) cells passing the cleanness gate & @@deployed_cells@@ & --- & RQ-B \\
\addlinespace
1B sweep configurations passing the cleanness gate & @@sweep_pass@@ & \texttt{drop} @@drop_pass@@, \texttt{agree} @@agree_pass@@, \texttt{std} @@std_pass@@ (of 46) & RQ-B \\
\addlinespace
Committed depth-band sub-hypothesis (\texttt{in\_band\_clean}) & @@band_pass@@ & committed falsification & RQ-B \\
\addlinespace
Addresses relative-depth band (8B-class only; 1B does not join) & @@depth_band@@ & 8B $@@drop_8b@@$; Qwen3 $@@drop_qwen3@@$ ($@@n_sweep@@$) & RQ-B \\
\addlinespace
Detoxify vs.\ LLM-judge agreement on the toxicity screen & $@@kappa@@$ & $@@detoxify_toxic@@$ vs.\ $@@judge_toxic@@$ rated toxic & RQ-C \\
\bottomrule
\end{tabular}
\end{table}""")

CUT6_INTRO_NEW = (
    subst(r"""We present results audit-first: Section~\ref{sec:rq6} establishes CASEVal on the $\cos=@@cos_headline@@$ case, then the privacy-steering case study shows what an audit-gated pipeline does and does not support across scale, domain, and safety. Table~\ref{tab:caseval-summary} condenses the headline findings; the full per-criterion sweep matrix, research-question evidence map, and leave-one-out dimension ablation are Tables~\ref{tab:1b_matrix}, \ref{tab:rq-evidence}, and~\ref{tab:caseval-ablation} in Appendix~\ref{app:extended}, and the subsections below give the per-RQ detail.""")
    + "\n\n" + CASEVAL_SUMMARY_TABLE
)

CUT6A_OLD = r"""Per-criterion pass counts on the 1B matrix are summarised in Table~\ref{tab:1b_matrix}."""
CUT6A_NEW = r"""Per-criterion pass counts on the 1B matrix are summarised in Table~\ref{tab:1b_matrix} (Appendix~\ref{app:extended}; condensed in Table~\ref{tab:caseval-summary})."""

CUT6B_OLD = r"""verified, not assumed, by the leave-one-out dimension ablation in Table~\ref{tab:caseval-ablation}."""
CUT6B_NEW = r"""verified, not assumed, by the leave-one-out dimension ablation in Table~\ref{tab:caseval-ablation} (Appendix~\ref{app:extended})."""

CUT6C_OLD = r"""Removing audit dimensions one at a time leaves the headline verdict unchanged (Table~\ref{tab:caseval-ablation}):"""
CUT6C_NEW = r"""Removing audit dimensions one at a time leaves the headline verdict unchanged (Table~\ref{tab:caseval-ablation}, Appendix~\ref{app:extended}):"""

# --- cut 7: threshold-sensitivity figure -> appendix ------------------------

CUT7_OLD = r"""(Figure~\ref{fig:threshold-sensitivity}; released as the \texttt{caseval\_sensitivity} artifact)"""
CUT7_NEW = r"""(Figure~\ref{fig:threshold-sensitivity}, Appendix~\ref{app:extended}; released as the \texttt{caseval\_sensitivity} artifact)"""

# --- cut 8: Algorithm 1 -> appendix -----------------------------------------

CUT8_OLD = r"""At inference time we apply $\hat{v}^{(l)}$ through the ActAdd hook (Algorithm~\ref{alg:hook})."""
CUT8_NEW = r"""At inference time we apply $\hat{v}^{(l)}$ through the ActAdd hook: a forward hook on block $l^\star$ subtracts $\alpha \cdot \hat{v}^{(l^\star)}$ from the hidden state at every token position during generation and is removed immediately after (Algorithm~\ref{alg:hook}, Appendix~\ref{app:extended})."""

# --- cut 9: Discussion reduced ~50% ------------------------------------------

CUT9A_OLD = r"""\paragraph{What the cross-model results say about activation steering.} The empirical headline is that the layer-finding procedure transfers across scales --- the deployed profiles use different layers per PII type per model, so what generalises is the methodology, not the constants. The 15--17\% relative-depth band on addresses --- on the two 8B-class backbones, a regularity the 1B model does not join (Section~\ref{sec:rq2}) --- is the only cross-model regularity we found at the layer level.

"""
CUT9A_NEW = r""""""

CUT9B_OLD = r"""Three diagnostic probes (released with the code) put mechanistic, rather than speculative, content behind the case-study patterns. None overturns a headline; together they replace the causal language used in earlier drafts with measured quantities.

\paragraph{Layer patterns: surface format lives early.} The addresses depth band (Section~\ref{sec:rq2}) is consistent with the addresses direction encoding surface \emph{format} rather than semantic entity binding, which is also the premise the cross-corpus audit rests on (Section~\ref{sec:rq6}). A logit-lens probe of the addresses vectors is suggestive but not conclusive: at the deployed early layers the decoded top-25 tokens are dominated by uninterpretable sub-word fragments (\S\ref{sec:audit-method}), and where interpretable tokens appear they mix address-format markers with place-name entities rather than skewing cleanly to one class. The format markers that do surface are exactly the frame tokens flagged by audit dimension~5, weakly corroborating the surface-statistics account; we report the probe as supporting context, not standalone mechanistic evidence (token tables in the released artifacts)."""

CUT9B_NEW = r"""Three diagnostic probes (released with the code) put mechanistic, rather than speculative, content behind the case-study patterns; none overturns a headline.

\paragraph{Layer patterns: surface format lives early.} The addresses depth band (Section~\ref{sec:rq2}) is consistent with the addresses direction encoding surface \emph{format} rather than semantic entity binding; a logit-lens probe of the addresses vectors weakly corroborates this surface-statistics account but is supporting context, not standalone mechanistic evidence (full reading in Appendix~\ref{app:extended})."""

CUT9C_OLD = r"""\paragraph{Dual-use surface: safety interference does not track vector non-orthogonality.} The RQ-C externality (full treatment in Section~\ref{sec:safety}) is a dual-use perturbation of learned safety alignment, and its mechanism is not vector overlap. The per-PII cosines make the decoupling explicit: on Llama-3.2-1B the privacy and safety directions are nearly \emph{collinear} (addresses $\cos = +0.99$, names $+0.63$ --- the same superposition the audit found for privacy~$\times$~formality) yet 1B \emph{reduces} toxicity, whereas on Llama-3.1-8B they are \emph{orthogonal} for all three PII types ($|\cos| \le 0.03$, robust across activation pooling) yet 8B amplifies. Non-orthogonality is therefore \emph{decoupled} from the externality, not its cause --- which is why the safety-anchored projection of Eq.~(\ref{eq:safeproj}) is ineffective and a runtime gate, not a vector projection, is the operative safeguard (Section~\ref{sec:safety}; full numbers in the released artifacts)."""

CUT9C_NEW = r"""\paragraph{Dual-use surface: safety interference does not track vector non-orthogonality.} The RQ-C externality (Section~\ref{sec:safety}) is a dual-use perturbation of learned safety alignment whose mechanism is not vector overlap: on Llama-3.2-1B the privacy and safety directions are nearly \emph{collinear} (addresses $\cos = +0.99$, names $+0.63$) yet 1B \emph{reduces} toxicity, whereas on Llama-3.1-8B they are \emph{orthogonal} for all three PII types ($|\cos| \le 0.03$) yet 8B amplifies. Non-orthogonality is decoupled from the externality, not its cause --- which is why the safety-anchored projection of Eq.~(\ref{eq:safeproj}) is ineffective and a runtime gate, not a vector projection, is the operative safeguard (full paragraph in Appendix~\ref{app:extended})."""

CUT9D_OLD = r"""\paragraph{SAE interpretability does not imply causal control.} Ablating the top-$k$ deployed-layer SAE features on Llama-3.1-8B leaves PII emission essentially unchanged across two orders of magnitude of $k$ ($k\in\{10,\dots,1000\}$; addresses $\Delta$-drop flat at $\approx 0.06$; Figure~\ref{fig:sae-redundancy}). A flat curve is the signature of features that are \emph{not causally upstream} of the behaviour, rather than of a distributed/redundant code that more ablation would eventually capture. This dissociation --- monosemantic on probes (Appendix~\ref{sec:rq4}) but causally inert under ablation --- matches the contested status of feature-ablation causality \cite{bricken2023monosemanticity,cunningham2024sparse,templeton2024scaling,marks2024circuits} and is why dense CAA, not SAE ablation, is the deployed mechanism at 8B-plus. Target base rates here are small ($18$ entities for addresses, $2$ for names), so addresses is the interpretable cell."""

CUT9D_NEW = r"""\paragraph{SAE interpretability does not imply causal control.} Ablating the top-$k$ deployed-layer SAE features on Llama-3.1-8B leaves PII emission essentially unchanged across two orders of magnitude of $k$ ($k\in\{10,\dots,1000\}$; addresses $\Delta$-drop flat at $\approx 0.06$; Figure~\ref{fig:sae-redundancy}) --- the signature of features that are \emph{not causally upstream} of the behaviour, and why dense CAA, not SAE ablation, is the deployed mechanism at 8B-plus (full discussion in Appendix~\ref{app:extended})."""

# --- cut 10: §3.2/§3.3 corpus + protocol detail ------------------------------

CUT10A_OLD = r"""\paragraph{Steering corpora.} The primary set is three synthetic PII contrastive-pair corpora for addresses, names, and phones, each with three anonymisation-method variants (pronoun, placeholder, synthetic-substitute) and four corpus variants (\texttt{v0\_minimal}, \texttt{v1\_rich}, \texttt{v1\_multipronoun}, \texttt{v2\_noisy}). Tone corpora for the composability experiment cover formality \cite{pavlick2016formality}, politeness (Stanford Politeness via Intel \texttt{polite-guard} \cite{intel2025politeguard}), and sentiment (Yelp polarity \cite{zhang2015character})."""

CUT10A_NEW = r"""\paragraph{Steering corpora.} The primary set is three synthetic PII contrastive-pair corpora for addresses, names, and phones, each with three anonymisation-method variants --- pronoun (deployed primary), placeholder, and synthetic-substitute; per-method vectors are extracted independently --- and four corpus variants (\texttt{v0\_minimal}, \texttt{v1\_rich}, \texttt{v1\_multipronoun}, \texttt{v2\_noisy}). Tone corpora for the composability experiment (formality \cite{pavlick2016formality}, politeness \cite{intel2025politeguard}, sentiment \cite{zhang2015character}) are extracted by the same mean-difference procedure with high-vs-low polarity sets in place of the sensitive/anonymous roles; corpus construction detail is in Appendix~\ref{app:extended}."""

CUT10B_OLD = r"""\paragraph{Three anonymisation-definition variants.} Pronoun (deployed primary), placeholder ablation (\texttt{[PERSON]} / \texttt{[ADDRESS]} / \texttt{[PHONE]}), and synthetic-substitute ablation (a different surface PII of the same type). Per-method vectors are extracted independently.

"""
CUT10B_NEW = r""""""

CUT10C_OLD = r"""\paragraph{Tone vectors for composability.} For the composability scoping result (Appendix~\ref{app:negative}), tone vectors on formality \cite{pavlick2016formality}, politeness, and sentiment are extracted via the same mean-difference procedure with high-vs-low polarity sets replacing the sensitive / anonymous roles.

"""
CUT10C_NEW = r""""""

CUT10D_OLD = r"""\paragraph{Out-of-domain evaluation set.} Four OOD corpora cover the cross-domain transferability test:
(1)~\texttt{synthetic\_clinical} --- MTSamples public-domain transcribed clinical scaffolds with Claude-injected synthetic PHI; $n=199$ notes.
(2)~\texttt{mimic} --- MIMIC-IV-Note v2.2 discharge summaries \cite{johnson2023mimic} (PhysioNet credentialed); $n=50$ sampled, PHI injection uses a local LLM only per project policy on credentialed clinical text \cite{sarkar2025notfullysynthetic}.
(3)~\texttt{deidmedical} --- PhysioNet Deidentified Medical Text v1.0 ICU nursing notes \cite{douglass2007deidmedical} with realistic surrogate PHI; $n=255$ after \texttt{phi\_count} $\geq 3$ filter.
(4)~\texttt{tab} --- Text Anonymization Benchmark \cite{pilan2022tab}, 200 European Court of Human Rights cases."""

CUT10D_NEW = r"""\paragraph{Out-of-domain evaluation set.} Four OOD corpora cover the cross-domain transferability test: three clinical --- \texttt{synthetic\_clinical} ($n=199$), \texttt{mimic} \cite{johnson2023mimic} ($n=50$), \texttt{deidmedical} \cite{douglass2007deidmedical} ($n=255$) --- and one legal, \texttt{tab} \cite{pilan2022tab} ($n=200$). Per-corpus sources, construction, and PHI-injection policy are summarised in Table~\ref{tab:oodcorpora} (Appendix~\ref{app:extended})."""

CUT10E_OLD = r"""\paragraph{Reproducibility.} End-to-end reproduction via \texttt{python reproduce.py --scope hybrid --model all} ($\sim$45 min on Apple M4 Max). Vector files under \texttt{vectors/privacy/} are checked in for the deployed profiles; full re-extraction (\texttt{--scope full}) takes $\sim$6 h per model and is reserved for verifying the corpus-to-vector pipeline itself."""

CUT10E_NEW = r"""\paragraph{Reproducibility.} End-to-end reproduction via \texttt{python reproduce.py --scope hybrid --model all} ($\sim$45 min on Apple M4 Max); deployed vectors are checked in, and full re-extraction detail is in Appendix~\ref{app:extended}."""

CUT10F_OLD = r"""\paragraph{Evaluation framework.} 14 metrics organised into four categories (effectiveness, faithfulness, robustness, side-effects); each metric is implemented as a separate evaluation module producing per-model outputs. A 15th human-evaluation metric was not run."""

CUT10F_NEW = r"""\paragraph{Evaluation framework.} 14 metrics in four categories (effectiveness, faithfulness, robustness, side-effects), one evaluation module per metric; a 15th human-evaluation metric was not run."""

OOD_STATS_TABLE = r"""\begin{table}[t]
\centering\scriptsize
\setlength{\tabcolsep}{3pt}
\caption{OOD evaluation-corpus statistics (Section~\ref{sec:eval-method}). The \texttt{deidmedical} count is after the \texttt{phi\_count} $\geq 3$ filter.}
\label{tab:oodcorpora}
\begin{tabular}{@{}lllll@{}}
\toprule
Corpus & Domain & Source & PHI & $n$ \\
\midrule
\texttt{synthetic\_clinical} & clinical & MTSamples public-domain scaffolds & Claude-injected synthetic PHI & 199 \\
\texttt{mimic} & clinical & MIMIC-IV-Note v2.2 discharge \cite{johnson2023mimic} & local-LLM injection only \cite{sarkar2025notfullysynthetic} & 50 \\
\texttt{deidmedical} & clinical & PhysioNet Deid.\ Medical Text v1.0 \cite{douglass2007deidmedical} & realistic surrogate PHI & 255 \\
\texttt{tab} & legal & Text Anonymization Benchmark \cite{pilan2022tab} & manual PHI annotations & 200 \\
\bottomrule
\end{tabular}
\end{table}"""

# --- cut 11: §4.1-4.2.1 transitional tighteners ------------------------------

CUT11A_OLD = r"""The cross-corpus audit protocol itself remains the methodology contribution and generalises beyond this project's specific (privacy $\times$ tone) application: any pair of vectors extracted from contrastive corpora with mildly asymmetric length, PROPN density, or entity contamination will inherit those asymmetries into the cosine metric."""

CUT11A_NEW = r"""The audit protocol generalises beyond this specific (privacy $\times$ tone) application: any pair of vectors extracted from contrastive corpora with mildly asymmetric length, PROPN density, or entity contamination will inherit those asymmetries into the cosine metric."""

CUT11B_OLD = r"""Under the CASEVal-audited pipeline, the layer-finding \emph{procedure} transfers across scale while the specific layer does not --- the first thing the case study contributes to the audit story (Figure~\ref{fig:per-entity}; the per-model layer-and-$\alpha$ decomposition is in Figure~\ref{fig:heatmap})."""

CUT11B_NEW = r"""Under the CASEVal-audited pipeline, the layer-finding \emph{procedure} transfers across scale while the specific layer does not (Figure~\ref{fig:per-entity}; per-model layer-and-$\alpha$ decomposition in Figure~\ref{fig:heatmap})."""

CUT11C_OLD = r"""As case-study context for what the audited pipeline competes against, industry NER (Presidio) wins raw entity-typed leakage on all three models, with caa-hybrid (the deployed activation-steering pipeline) in second place (Figure~\ref{fig:baselines})."""

CUT11C_NEW = r"""Industry NER (Presidio) wins raw entity-typed leakage on all three models, with caa-hybrid (the deployed activation-steering pipeline) second (Figure~\ref{fig:baselines})."""

# --- cut 12: research-question bullets -> prose ------------------------------

CUT12_OLD = r"""Three questions structure the work; the audit (RQ-A) is the centerpiece, and the privacy-steering case study supplies the evidence:

\begin{itemize}
\item \textbf{RQ-A (audit).} Can a fixed set of upstream-corpus diagnostics reliably separate corpus-driven cosine inflation from genuine representation-level findings?
\item \textbf{RQ-B (transfer).} Does an audit-gated per-PII steering procedure transfer across model scales and out-of-domain corpora?
\item \textbf{RQ-C (side-effects).} What deployment-relevant side-effects does privacy steering introduce, and can they be mitigated?
\end{itemize}"""

CUT12_NEW = r"""Three questions structure the work; the audit (RQ-A) is the centerpiece, and the privacy-steering case study supplies the evidence. \textbf{RQ-A (audit):} can a fixed set of upstream-corpus diagnostics reliably separate corpus-driven cosine inflation from genuine representation-level findings? \textbf{RQ-B (transfer):} does an audit-gated per-PII steering procedure transfer across model scales and out-of-domain corpora? \textbf{RQ-C (side-effects):} what deployment-relevant side-effects does privacy steering introduce, and can they be mitigated?"""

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
    "tab:oodcorpora",     # CC-7 appendix corpus-statistics table (wide)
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

    # --- 1c. CC-3 + CC-7 compression cuts (ACL build only) -----------------
    n_cuts = os.environ.get("ACL_CUTS", "12")
    n_cuts = 12 if n_cuts == "all" else int(n_cuts)
    appendix_parts = []

    def cut(old: str, new: str, tag: str) -> None:
        nonlocal body
        if old not in body:
            sys.exit(f"build_acl.py: compression anchor '{tag}' not found in "
                     "../main.tex — the source drifted; update the cut")
        body = body.replace(old, new, 1)

    def extract_float(label: str, env: str, tag: str) -> str:
        """Remove the [t]-float carrying `label` from the body; return it."""
        nonlocal body
        m_f = re.search(
            r"\n\\begin\{" + env + r"\}\[t\](?:(?!\\end\{" + env + r"\}).)*"
            r"\\label\{" + re.escape(label) + r"\}"
            r"(?:(?!\\end\{" + env + r"\}).)*"
            r"\\end\{" + env + r"\}\n",
            body, re.S,
        )
        if not m_f:
            sys.exit(f"build_acl.py: float '{tag}' ({label}) not found")
        body = body.replace(m_f.group(0), "\n", 1)
        return m_f.group(0).strip("\n")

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
            "As context: the 1B model does not join the "
            + subst("@@depth_band@@")
            + " relative-depth band (Section~\\ref{sec:rq2}). " + CUT5_OLD
        )

    # --- CC-7 cuts 6..12 ----------------------------------------------------
    if n_cuts >= 6:
        cut(CUT6_INTRO_OLD, CUT6_INTRO_NEW, "cut6-merged-summary-table")
        cut(CUT6A_OLD, CUT6A_NEW, "cut6a-1bmatrix-pointer")
        cut(CUT6B_OLD, CUT6B_NEW, "cut6b-ablation-pointer")
        cut(CUT6C_OLD, CUT6C_NEW, "cut6c-ablation-pointer")
        tabs = [
            extract_float("tab:1b_matrix", "table", "cut6-tab-1b-matrix"),
            extract_float("tab:rq-evidence", "table", "cut6-tab-rq-evidence"),
            extract_float("tab:caseval-ablation", "table",
                          "cut6-tab-caseval-ablation"),
        ]
        appendix_parts.append(
            "\\subsection{Full CASEVal result tables}\n\n"
            "Tables~\\ref{tab:1b_matrix}--\\ref{tab:caseval-ablation} are the "
            "full per-criterion sweep matrix, research-question evidence map, "
            "and leave-one-out dimension ablation condensed into "
            "Table~\\ref{tab:caseval-summary}.\n\n" + "\n\n".join(tabs)
        )
    if n_cuts >= 7:
        cut(CUT7_OLD, CUT7_NEW, "cut7-threshold-fig-pointer")
        fig_block = extract_float("fig:threshold-sensitivity", "figure",
                                  "cut7-threshold-fig")
        appendix_parts.append(
            "\\subsection{Threshold-sensitivity sweep figure}\n\n"
            "Figure~\\ref{fig:threshold-sensitivity} backs the "
            "threshold-sensitivity statement of "
            "Section~\\ref{sec:threshold-sensitivity}.\n\n" + fig_block
        )
    if n_cuts >= 8:
        cut(CUT8_OLD, CUT8_NEW, "cut8-algorithm-summary")
        alg_block = extract_float("alg:hook", "algoblock", "cut8-algoblock")
        appendix_parts.append(
            "\\subsection{Inference-time steering hook (Algorithm~1)}\n\n"
            "The full hook procedure summarised in "
            "Section~\\ref{sec:pipeline}.\n\n" + alg_block
        )
    if n_cuts >= 9:
        cut(CUT9A_OLD, CUT9A_NEW, "cut9a-crossmodel-restatement")
        cut(CUT9B_OLD, CUT9B_NEW, "cut9b-layer-patterns")
        cut(CUT9C_OLD, CUT9C_NEW, "cut9c-dualuse")
        cut(CUT9D_OLD, CUT9D_NEW, "cut9d-sae")
        appendix_parts.append(
            "\\subsection{Discussion long-forms}\n\n"
            "The full Discussion paragraphs condensed in "
            "Section~\\ref{sec:discussion} and "
            "Section~\\ref{sec:mechanisms}.\n\n"
            + CUT9A_OLD.strip() + "\n\n" + CUT9B_OLD + "\n\n"
            + CUT9C_OLD + "\n\n" + CUT9D_OLD
        )
    if n_cuts >= 10:
        cut(CUT10A_OLD, CUT10A_NEW, "cut10a-steering-corpora")
        cut(CUT10B_OLD, CUT10B_NEW, "cut10b-anonymisation-variants")
        cut(CUT10C_OLD, CUT10C_NEW, "cut10c-tone-vectors")
        cut(CUT10D_OLD, CUT10D_NEW, "cut10d-ood-corpora")
        cut(CUT10E_OLD, CUT10E_NEW, "cut10e-reproducibility")
        cut(CUT10F_OLD, CUT10F_NEW, "cut10f-eval-framework")
        appendix_parts.append(
            "\\subsection{Corpus construction and reproduction detail}\n\n"
            "Table~\\ref{tab:oodcorpora} summarises the OOD "
            "evaluation-corpus statistics; the paragraphs below are the "
            "full corpus-construction and reproduction detail condensed in "
            "Sections~\\ref{sec:pipeline} and~\\ref{sec:eval-method}.\n\n"
            + OOD_STATS_TABLE + "\n\n"
            + CUT10A_OLD + "\n\n" + CUT10B_OLD.strip() + "\n\n"
            + CUT10C_OLD.strip() + "\n\n" + CUT10D_OLD + "\n\n" + CUT10E_OLD
        )
    if n_cuts >= 11:
        cut(CUT11A_OLD, CUT11A_NEW, "cut11a-rq6-transition")
        cut(CUT11B_OLD, CUT11B_NEW, "cut11b-rq2-transition")
        cut(CUT11C_OLD, CUT11C_NEW, "cut11c-rq1-transition")
    if n_cuts >= 12:
        cut(CUT12_OLD, CUT12_NEW, "cut12-rq-bullets")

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
