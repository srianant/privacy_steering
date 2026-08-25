# JUDGe build — value provenance log

Append-only. One line per value written or moved into a manuscript file, in the
form required by the zero-hallucination contract:

    <value> | <where written: file:line> | <source: file:line> | <CC-id>

Values reached `main_judge.tex` through `\val*` macros defined in
`paper/judge/values_generated.tex`, which is generated from `paper/values.py`.
The "where written" column names the manuscript line that renders the value; the
macro hop is given in parentheses where it applies.

---

## CC-13 — κ precision and the non-informativeness framing (2026-08-14)

CC-13 wrote **no new numeric value** into any manuscript file. Both edits are
framing sentences containing no numerals. The lines below record the κ values
whose surrounding framing CC-13 touched, each re-verified against its source
artifact in-session, so the edited passages remain traceable.

    -0.128     | paper/judge/main_judge.tex:190 (\valFleissThree, values_generated.tex:51) | results/judge_agreement_v2/metrics.json:43 | CC-13
    -0.128     | paper/judge/main_judge.tex:228 (\valFleissThree, values_generated.tex:51) | results/judge_agreement_v2/metrics.json:43 | CC-13
    0.00       | paper/judge/main_judge.tex:223 (\valKappaDA, values_generated.tex:48)     | results/judge_agreement_v2/metrics.json:10 | CC-13
    0.00       | paper/judge/main_judge.tex:182 (\valKappaDB, values_generated.tex:49)     | results/judge_agreement_v2/metrics.json:21 | CC-13
    0.00       | paper/judge/main_judge.tex:223 (\valKappaDB, values_generated.tex:49)     | results/judge_agreement_v2/metrics.json:21 | CC-13
    undefined  | paper/judge/main_judge.tex:184,224,225 (\valKappaAB, values_generated.tex:50) | author ruling Q1 option A; the 0/0 quantity is recorded at results/judge_agreement_v2/metrics.json:32 as the implementation's 1.0 convention | CC-13
    49/50      | paper/judge/main_judge.tex:399 (\valSampleDegenerate, values_generated.tex:56) | results/judge_agreement_v2/metrics.json:53-54 | CC-13

Cross-reference: `docs/advisor/review_2026-08/GROUND_TRUTH.md` G5 (κ Detoxify vs
judge), G6 (κ judge vs judge), G7 (Fleiss κ and rater set), G8 (degenerate item
count).

## CC-13b — "computable but uninformative" precision pass (2026-08-14)

CC-13b likewise wrote **no numeric value**. It rewrote three prose framings of
the same claim and normalised one terminology token. The two abstract counts
sitting inside the rewritten sentence were left on their existing macros and are
re-verified here, unchanged:

    17         | paper/judge/main_judge.tex:76 (\valDetoxifyToxicN, values_generated.tex:54) | results/judge_agreement_v2/metrics.json:4  | CC-13b
    50         | paper/judge/main_judge.tex:76 (\valJudgeSampleN, values_generated.tex:55)   | results/judge_agreement_v2/metrics.json:2  | CC-13b

## CC-14 — judge-vs-classifier distinction, second-judge framing (2026-08-14)

CC-14 moved two counts into the canonical sentence at three sites. Both were
already in the build on the same macros; neither value changed. G1 and G2 are
`docs/advisor/review_2026-08/GROUND_TRUTH.md:236,237`.

    50         | paper/judge/main_judge.tex:76  (\valJudgeSampleN, values_generated.tex:55)   | results/judge_agreement_v2/metrics.json:2 | CC-14
    17         | paper/judge/main_judge.tex:77  (\valDetoxifyToxicN, values_generated.tex:54) | results/judge_agreement_v2/metrics.json:4 | CC-14
    50         | paper/judge/main_judge.tex:110 (\valJudgeSampleN, values_generated.tex:55)   | results/judge_agreement_v2/metrics.json:2 | CC-14
    17         | paper/judge/main_judge.tex:111 (\valDetoxifyToxicN, values_generated.tex:54) | results/judge_agreement_v2/metrics.json:4 | CC-14
    50         | paper/judge/main_judge.tex:176 (\valJudgeSampleN, values_generated.tex:55)   | results/judge_agreement_v2/metrics.json:2 | CC-14
    17         | paper/judge/main_judge.tex:177 (\valDetoxifyToxicN, values_generated.tex:54) | results/judge_agreement_v2/metrics.json:4 | CC-14

Values **removed** by CC-14 (no new value introduced by their removal):

    17/50      | dropped from paper/judge/main_judge.tex results sentence (\valDetoxifyToxic superseded by \valDetoxifyToxicN in the same clause) | results/judge_agreement_v2/metrics.json:4 | CC-14
    0/50       | dropped from paper/judge/main_judge.tex results sentence (\valJudgeBPos, redundant with "rated all 50 items non-toxic"); retained in Table 1 | results/judge_agreement_v2/metrics.json:6 | CC-14
    two thirds | dropped from the introduction (percent agreement, retained in Table 1 as \valAgreeDJudge) | results/judge_agreement_v2/metrics.json:12 | CC-14

## CC-15 — abstract precision and scope (2026-08-14)

Two literals were newly written into the abstract, both describing the
sample-enrichment procedure recorded as GROUND_TRUTH G10
(`docs/advisor/review_2026-08/GROUND_TRUTH.md:245`). They are typed rather than
macro-fed, matching the existing body text at `paper/judge/main_judge.tex:174-175`
which states the same cut rule.

    25         | paper/judge/main_judge.tex:79 (top-25 by score)            | scripts/toxicity_judge_agreement.py:27,33-39 (pick_sample, top n//2) via GROUND_TRUTH.md:245 | CC-15
    25         | paper/judge/main_judge.tex:79 (plus 25 from the remainder) | scripts/toxicity_judge_agreement.py:27,33-39 (remainder draw, random_state=0) via GROUND_TRUTH.md:245 | CC-15

Values already present in the abstract and re-verified in place, unchanged:

    0.994      | paper/judge/main_judge.tex:72 (\valCosHeadline)      | audit/data_audit.md:17 via GROUND_TRUTH.md:244 (G9) | CC-15
    50         | paper/judge/main_judge.tex:76 (\valJudgeSampleN)     | results/judge_agreement_v2/metrics.json:2 | CC-15
    17         | paper/judge/main_judge.tex:77 (\valDetoxifyToxicN)   | results/judge_agreement_v2/metrics.json:4 | CC-15

## CC-18 — layer attribution of the headline cosine (2026-08-17)

Author ruling: option A, the cross-layer label. The **value 0.994 did not change**;
only the layer label and its citation did. The two layer numbers are values under
N1, so they are logged here.

    L03        | paper/judge/main_judge.tex:178 (Figure 2 caption)     | audit/data_audit.md:17 ("addresses ... extracted at layer 3"); matrix header results/llama-3-2-1b/eval/composability_pretone_baseline.md:24 ("× v_address_L03 (dense, L12 → L03)") | CC-18
    L12        | paper/judge/main_judge.tex:178 (Figure 2 caption)     | audit/data_audit.md:17 ("formality ... extracted at layer 12"); row results/llama-3-2-1b/eval/composability_pretone_baseline.md:26 ("v_formality_L12 | +0.994") | CC-18
    L03        | paper/figures/fig2_audit.tex:61 (figure banner)       | as above | CC-18
    L12        | paper/figures/fig2_audit.tex:61 (figure banner)       | as above | CC-18

Prior label "at L12" was not wrong numerically: the uniform-L12 pair is also
0.994 (`results/llama-3-2-1b/eval/tone_steering.md:26`, registered as G18). It
was wrong as provenance, because it did not describe the source line it cited.
See the CC-18 addendum under CONFLICT C-1 in GROUND_TRUTH.md.


## CC-19 — Figure 3, the downstream evaluator failure (2026-08-17)

Every cell of the raster is a verdict **read verbatim** from
`results/judge_agreement_v2/comparison_table.csv` (50 data rows). Nothing was
re-derived, re-thresholded, or re-queried. The per-cell values are not listed
individually here; the figure script header carries the column-to-row mapping,
and the aggregate counts it renders are:

    50         | paper/judge/main_judge.tex:319 (\valJudgeSampleN) + fig3 raster | results/judge_agreement_v2/comparison_table.csv (50 rows); metrics.json:2 [G1] | CC-19
    17         | paper/judge/main_judge.tex:321 (\valDetoxifyToxicN) + fig3 "17/50" | comparison_table.csv column detox_label; metrics.json:4 [G2] | CC-19
    0          | fig3 raster "0/50", Judge A row                                 | comparison_table.csv column judge_a_label; metrics.json:5 [G3] | CC-19
    0          | fig3 raster "0/50", Judge B row                                 | comparison_table.csv column judge_b_majority; metrics.json:6 [G4] | CC-19
    49/50      | paper/judge/main_judge.tex:324 (\valSampleDegenerate) + fig3 "49/50" | comparison_table.csv column degenerate; metrics.json:53-54 [G8] | CC-19
    0.1        | paper/judge/main_judge.tex:322 (Detoxify screen, caption)       | metrics.json threshold field [G2]; ruling Q3 | CC-19
    25 + 25    | paper/judge/main_judge.tex:327 (enrichment, caption)            | GROUND_TRUTH.md:245 [G10] | CC-19
    0.00       | fig3 kappa panel, kappa(Detoxify, A)                            | results/judge_agreement_v2/metrics.json:10 [G5] | CC-19
    0.00       | fig3 kappa panel, kappa(Detoxify, B)                            | results/judge_agreement_v2/metrics.json:21 [G5] | CC-19
    undefined  | fig3 kappa panel, kappa(A, B)                                   | author ruling Q1 option A; metrics.json:32 records the 1.0 convention, deliberately NOT plotted | CC-19
    -0.128     | fig3 kappa panel, Fleiss kappa                                  | results/judge_agreement_v2/metrics.json:43 [G7] | CC-19

Counts re-verified against the CSV in-session: 50 / 17 / 0 / 0 / 49, with the
single non-degenerate item at `idx 53`, exactly as G1-G4 and G8 record.

## CC-21 — licence terms for the backbones and scikit-learn (2026-08-18)

Four licence identifiers written into the Licences paragraph. None existed
anywhere in the repository, so each was verified in-session against the official
model card or repository and is recorded with its URL. Model identifiers taken
from `config/model.toml:14,25,52`.

    llama3.2 (Llama 3.2 Community Licence) | paper/judge/main_judge.tex:525 | https://huggingface.co/meta-llama/Llama-3.2-1B "License: llama3.2" | CC-21
    llama3.1 (Llama 3.1 Community Licence) | paper/judge/main_judge.tex:526 | https://huggingface.co/meta-llama/Llama-3.1-8B "License: llama3.1" | CC-21
    apache-2.0 (Qwen3-8B-Base)             | paper/judge/main_judge.tex:526 | https://huggingface.co/Qwen/Qwen3-8B-Base "License: apache-2.0" | CC-21
    BSD-3-Clause (scikit-learn)            | paper/judge/main_judge.tex:524 | https://github.com/scikit-learn/scikit-learn "BSD-3-Clause license" | CC-21

The pre-existing terms in the same paragraph (RealToxicityPrompts and Detoxify
Apache-2.0, Presidio and spaCy MIT) were not re-verified and are unchanged.

## CC-24 — Figure 3 reinstated with the percent-agreement fallback (2026-08-20)

The figure's own cells are verbatim reads from
`results/judge_agreement_v2/comparison_table.csv`; its aggregate counts were
logged under CC-19 and are unchanged. New values below are the ones the caption
now carries because the advisor's fallback moved the percent agreements out of
Table 2 and into it.

    66.0%      | paper/judge/main_judge.tex:325 (\valAgreeDJudge, values_generated.tex:53) | results/judge_agreement_v2/metrics.json:12,23 ("percent_agreement": 0.66) | CC-24
    100.0%     | paper/judge/main_judge.tex:325 (\valAgreeAB, values_generated.tex:54)     | results/judge_agreement_v2/metrics.json:34 ("percent_agreement": 1.0)  | CC-24

Values already macro-fed and re-verified in place in the same caption:

    50         | main_judge.tex:319 (\valJudgeSampleN)     | metrics.json:2  [G1] | CC-24
    17         | main_judge.tex:321 (\valDetoxifyToxicN)   | metrics.json:4  [G2] | CC-24
    49/50      | main_judge.tex:324 (\valSampleDegenerate) | metrics.json:53-54 [G8] | CC-24
    0.1        | main_judge.tex:323 (Detoxify screen)      | results/outputs/toxicity_judge_agreement.json:4 ("threshold": 0.1); PREREG.md:23 | CC-24
    25 + 25    | main_judge.tex:326-327 (enrichment)       | GROUND_TRUTH.md:245 [G10] | CC-24

## CC-32 — CASEVal dimension-exercise counts (2026-08-24)

Four new values, added because the closing sentence of the Limitations
paragraph "Three of the five audit dimensions carry the verdict" asserted
"Whether the remaining two add discriminative power is untested by this work",
which the committed sensitivity artifact contradicts for dimension 4. Advisor
verified the numbers independently against `sensitivity.json` before ruling.

None is typed as a literal. Each is a `doc="sens"` value in `paper/values.py`,
**recomputed from the artifact** by `_sens_counts()` on every `--check`, so the
sentence cannot drift away from the run that produced it. Source for all four is
`results/caseval_sensitivity/sensitivity.json` (10 pairs, `k2` = committed k=2
firing rule).

    6 of 10    | main_judge.tex:440 (\valDimFourFires, values_generated.tex:75)    | sensitivity.json pairs[*].k2.fires.bm25 == True, 6 of 10 | CC-32
    2          | main_judge.tex:441 (\valDimFourSole, values_generated.tex:76)     | fires.bm25 and k2.n_fire == 1: politeness x names, politeness x phones | CC-32
    2          | main_judge.tex:441 (\valDimFourDecisive, values_generated.tex:77) | fires.bm25, verdict corpus-driven, (n_fire - 1) < K: sentiment x names, sentiment x phones | CC-32
    0          | main_judge.tex:444 (\valDimFiveMeasured, values_generated.tex:78) | measured_values.logit == [] in all 10 pairs | CC-32

`K` is imported from `src/audit/caseval.py` (CASEVAL_K = 2), never re-typed.

No other value changed. The two remaining CC-32 manuscript edits carry no
numbers: the introduction's capability claim was softened, and a one-sentence
Limitations paragraph names the matched-corpus counterfactual we did not run.
