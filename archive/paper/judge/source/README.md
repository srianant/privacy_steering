# Source material for the JUDGe rewrite

**Verbatim** slices of `paper/main.tex`, carved out by
`paper/judge/extract_source.py` (CC-9 item 4). Nothing here is edited,
reflowed, or renumbered — these are the committed wordings the author rewrites
from, not draft prose.

Regenerate / re-verify:

```bash
cd paper/judge
python3 extract_source.py            # rewrite source/*.tex from ../main.tex
python3 extract_source.py --verify   # assert each file is still verbatim
```

`--verify` fails if `main.tex` drifts, so a stale extract cannot go unnoticed.
It runs as the first step of `make judge`.

## Inventory

| File | CC-9 item | What it is | Why JUDGe wants it |
|---|---|---|---|
| `a_appendix_c_measurement.tex` | (a) | Appendix C in full — `\section{Toxicity measurement details}` through the last sentence | Power analysis (3.8× at n=50 vs 1.6× at n=500), Kish ESS (44/500 at 8B, 10/500 at 1B, 8/500 at Qwen3-8B), the Detoxify measurement-model paragraph, and the judge-agreement check (LLM judge 0/50 vs Detoxify 17/50 at the 0.1 screen, Cohen's κ ≈ 0). The paper's own judge-validity evidence. |
| `b_eval_protocol_divergence.tex` | (b) | §3.3 `\paragraph{Evaluation protocol.}` | Per-prompt mean vs the aggregate alternative diverge **by up to 5×** on degeneration cells — the metric definition, not the model, decides the headline. |
| `c_procedure1_thresholds.tex` | (c1) | §3.1 `\subsection{Cross-corpus audit protocol (CASEVal)}` incl. Procedure 1, plus §3.1.1 threshold sensitivity | The five committed dimensions and the ≥2/5 firing rule, plus the sweep showing the verdict does not hinge on threshold choice. |
| `c_ablation_table.tex` | (c2) | Table 8 leave-one-out ablation + its lead-in paragraph | The audit rule audited: headline verdict survives every single-dimension removal; adjusted (≥2/4) and unadjusted rules coincide in every cell. |
| `d_degeneration_entanglement.tex` | (d) | Table 3 (pre-declared degeneration filter) + the §4.3 entanglement prose around it | 89–93% of 8B steered outputs are repetition loops; on the non-degenerate remainder the amplification interval includes 1.0. A measurement artifact entangled with the behavioural claim. |
| `e_fig_baselines_caption.tex` | (e) | Figure 4 caption (`fig:baselines`) | *"Negative bars (e.g. Qwen3-8B addresses) are steering-induced degeneration that emits more entities than vanilla."* The metric inverts because the intervention emits more of what is counted. |
| `f_depth_band_falsification.tex` | (f) | §4.2 `\paragraph{The committed depth-band sub-hypothesis falsified cleanly.}` | **0 of 46** — a committed a-priori sub-hypothesis that failed and is reported as failed. |

## Superseded on one point (CC-9c, 2026-08-01)

`a_appendix_c_measurement.tex` contains the sentence "(Cohen's κ ≈ 0)". The
second-judge experiment established that this κ is **exactly** 0 by
construction — the judge returned an all-negative verdict, so observed and
chance agreement coincide identically and the coefficient is fixed by its
margins rather than measured. A second, cross-vendor judge reproduced the same
all-negative marginal, so the degeneracy is not judge-specific.

The extract is **not edited** — it is a verbatim quotation of `../main.tex`,
and `extract_source.py --verify` requires it to stay that way. The corrected
framing lives in `main_judge.tex` §"Evaluator failure modes observed" and
Table `tab:judge-agreement`, which lead with percent agreement rather than κ.
Do not carry the κ ≈ 0 wording forward from this extract into new prose.
Evidence: `results/judge_agreement_v2/RESULTS.md`.

## Caveats for the rewrite

- **Cross-references do not resolve.** Every `\ref{...}` / `\cite{...}` points
  at preprint labels (`tab:detoxify`, `sec:safety`, `app:toxmeasure`, …) that
  do not exist in the JUDGe skeleton. Rewriting them is part of the author's
  pass; the JUDGe build does not `\input` these files.
- **Numerics are literals here, by design.** These are verbatim quotations. In
  rewritten JUDGe prose, use the macros from `paper/values.py`
  (`\valTox8b`, `\valKappa`, …) so nothing is duplicated — see
  `paper/judge/README.md`.
- **Nothing was renumbered.** "Table 3", "Table 8", "Figure 4" are the
  *preprint* numbers (`paper/main.pdf`); the ACL build numbers some of these
  differently.
