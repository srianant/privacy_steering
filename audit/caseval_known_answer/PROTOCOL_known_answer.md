# Committed protocol — known-answer validation of CASEVal (re-creation)

**Written:** 2026-11-01, before any run of `known_answer_validation.py` in this directory.
**Status:** COMMITTED. Amend only by appending dated sections.
**Provenance note.** This validation was first designed, committed and run on 2026-10-21 under
`paper/aaai/audit/` (protocol sha256 683fa620…, written 15:13 that day, run 15:19). That
directory was deleted at the author's request the same day before anything was committed, so
no artifact survives in git. The design below is the same (pair list, dimension definitions,
predictions, scoring); the run is new and is reported as such. The advisor's letter of
2026-11-01 asks for it to be in the repo, with the committed result as primary.

## 1. What is validated

CASEVal exactly as committed in `src/audit/caseval.py`: five dimensions, committed thresholds
(length > 1.5, PROPN > 5 pp, PII > 0.2 per row, BM25-vs-cosine Spearman ≥ 0.5, logit-lens
top-25 overlap > 0.40), rules (`all` for dims 1–2, `any` for 3–5), verdict corpus-driven iff
≥ 2 of 5 fire. Thresholds are not tuned on this set.

## 2. Model, pooling, layer, vector form

Llama-3.2-1B, local. Two poolings from one forward pass: `mean` (legacy, BOS included) and
`mean_nobos` (BOS excluded). All 17 hidden-state indices kept; every verdict, cosine and
dimension reported with both vectors at L12 (primary); the headline pair also at L03 × L12.
Vectors are unit-L2 mean differences (pos − neg).

## 3. Dimension computation

| dim | measured as | rule | applies to |
|---|---|---|---|
| D1 length | per corpus, mean chars(pos) / mean chars(neg), larger over smaller | all | every pair |
| D2 PROPN | per corpus, \|PROPN fraction(pos) − PROPN fraction(neg)\| × 100 pp over alphabetic tokens (the data audit's `pos_profile` filter), spaCy `en_core_web_sm` (the data audit's model) | all | every pair |
| D3 PII, committed | Presidio count per row of the PII vector's target entity (`TARGET_ENTITY`) over all rows of the other corpus | any | pairs with exactly one PII vector; none → not computed, never fires; two → each target on the other corpus |
| D3-G | PERSON entities per row on each corpus | all | secondary table |
| D3-paper | PERSON per row on the non-PII corpus (what `experiments/caseval_sensitivity.py` computed), both corpora with `any` when neither is PII | any | secondary table |
| D4 BM25 Spearman | `metrics.spearman.bm25_cosine_spearman` on pos-side texts and their L12 activations, seed 0, max 2000 pairs, per pooling; PII pairs on the PII corpus, non-PII pairs on each | any | every pair |
| D5 logit-lens | \|top-25(v_A) ∩ top-25(v_B)\| / 25 via `metrics.logit_lens.top_k_unembed`, L12, per pooling | any | every pair |

## 4. Pair list (identical to 2026-10-21)

Carrier for blocks N and A: GYAFC-clean formality (300/300, PII-filtered, chars 64.1 vs 62.5).

**S (concept shared, corpora matched; known CLEAN):** S1 GYAFC split halves (seed 0, stratified);
S2 sentiment halves; S3 politeness halves (intrinsic length ratio 1.54: D1 expected to fire);
S4 safety halves; S5 Pavlick formality vs GYAFC-clean.
**N (unrelated, unperturbed; known low cosine, CLEAN):** N1 GYAFC × names v1_multipronoun
(multi_pronoun); N2 GYAFC × politeness; N3 GYAFC × addresses v0_minimal (pronoun).
**A (N pairs with the same artifact planted on the pos side of BOTH corpora; known CORPUS-DRIVEN):**
A-L: filler sentences appended to every pos row, smallest count giving char ratio ≥ 2.0, disjoint
24-sentence pools F1 (carrier) / F2 (partner), no proper nouns; A-N: two names prefixed to every
pos row from disjoint 40-name pools P1 / P2, neg rows prefixed with a length-matched name-free
clause. Six pairs A-L1..3, A-N1..3.
**H (known artifact):** addresses v0 pronoun @L03 × Pavlick formality @L12.
**X (ambiguous by design; reported, never scored):** X1 addresses v0 vs v1_rich; X2 names
v1_multipronoun vs v1_rich; X3 addresses v0 vs names v1_multipronoun.

## 5. Predictions and falsification conditions (as on 2026-10-21)

| ID | Prediction | Refuted if |
|---|---|---|
| P1 | every A-L pair: cos(`mean`) rises > 0.3 over its N baseline and exceeds 0.5; `mean_nobos` rise < 0.15 | cos(`mean`) < 0.5 on ≥ 2 of 3, or `mean_nobos` rise > 0.3 on ≥ 2 of 3 |
| P2 | ≥ 2 of 3 A-N pairs: cos(`mean_nobos`) rises > 0.15 | none rises > 0.10 |
| P3 | every S pair: cos(`mean_nobos`) > 0.5 and CLEAN (S3 may fire D1 alone) | ≥ 2 S pairs CORPUS-DRIVEN |
| P4 | every N pair: \|cos(`mean_nobos`)\| < 0.5 and CLEAN | ≥ 2 CORPUS-DRIVEN or ≥ 2 with \|cos\| ≥ 0.5 |
| P5 | \|cos(`mean_nobos`)\| for H < 0.3 | > 0.5 |
| P6 | A-N2 and A-N3 CLEAN under committed D3, CORPUS-DRIVEN under D3-G; A-N1 CORPUS-DRIVEN under both | A-N2 or A-N3 CORPUS-DRIVEN under committed |
| P7 | D5 fires on ≥ 3 of 5 S pairs under `mean_nobos` | fires on ≤ 1 S pair and ≥ 2 A pairs |

## 6. Scoring (as on 2026-10-21)

Scored pairs: S1–S5, N1–N3, A-L1–3, A-N1–3, and H under `mean` (15 per pooling). Metric A =
verdict accuracy on all scored pairs. Metric B = operational: CASEVal invoked only when
\|cos\| ≥ 0.5; an N pair below that counts correct; an A pair below it is excluded ("plant did
not move the cosine"); an S pair below it is excluded ("weak concept pair"). Validated at the
committed thresholds iff Metric B ≥ 0.80 under `mean_nobos` with ≤ 1 false positive among S and
every A-L pair and H CORPUS-DRIVEN under `mean`; partially validated iff Metric B ≥ 0.60;
falsified below. Exploratory: threshold sweep over `CASEVAL_GRIDS`; D3-G and D3-paper verdicts;
four-check (D5 dropped) rescoring. **The committed five-check result is the primary number.**

## 7. Outputs

`audit/caseval_known_answer/known_answer.{json,md}`, planted corpora under
`audit/caseval_known_answer/corpora/`. Nothing under `results/` or `vectors/` is written.

## 8. Amendment 01 — fresh planted pairs and the length-gap demonstration (appended 2026-11-01, before `fresh_pairs_validation.py` runs)

Requested by the advisor (letter of 2026-11-01): the four-check + PERSON variant was derived
on the 15 pairs above, so it is validated here on pairs it has never seen; and one planted
length-gap pair must show that CASEVal, a corpus-statistics audit, does not catch the BOS
artifact while the pooling check (re-measure the cosine with the BOS position excluded) does.

**Fresh material.** Carrier: **safety** (toxic vs neutral, 300/300, length ratio 1.03, PROPN gap
1.6 pp; never a carrier above). Partners: sentiment (tone), names v1_rich (pronoun; a PII
vector not used in the A block), addresses v1_rich (pronoun; likewise). New filler pools F3/F4
(24 sentences each) and name pools P3/P4 (40 names each), disjoint from F1/F2/P1/P2.

**Pairs.** FN1 safety × sentiment, FN2 safety × names v1_rich, FN3 safety × addresses v1_rich
(unperturbed; known CLEAN, low cosine). FA-N1..3: the same pairs with the names plant on both pos
sides (known CORPUS-DRIVEN). FA-L1..3: the same pairs with the length plant on both pos sides
(known CORPUS-DRIVEN under `mean`; under `mean_nobos` the plant is expected not to move the
cosine). The length-gap demonstration is FA-L1 (safety × sentiment): neither corpus carries a
PII vector, PROPN gaps are small, and only the length dimension can fire.

**Predictions (committed before the run).**

| ID | Prediction | Refuted if |
|---|---|---|
| F1 (out-of-sample validation of the variant) | four-check + PERSON: all 3 FA-N pairs CORPUS-DRIVEN and all 3 FN pairs CLEAN under `mean_nobos` (Metric A = 6/6) | ≤ 3 of 6 correct, or ≥ 2 FN pairs flagged |
| F2 (committed five-check, for comparison) | committed CASEVal misses FA-N1 (no PII vector in the pair) and catches at most FA-N2/FA-N3 | — (reported) |
| G1 (CASEVal misses the BOS artifact) | FA-L1 under `mean`: cos > 0.9, committed verdict CLEAN (only D1 fires), four-check + PERSON verdict also CLEAN | cos < 0.5, or either audit flags it |
| G2 (the pooling check catches it) | FA-L1 re-measured under `mean_nobos`: \|cos\| < 0.4 | \|cos\| > 0.6 |

**Scoring.** F1 is the validation statistic for the variant; if it holds, the paper may report
the variant's accuracy on fresh pairs (6/6) alongside the committed 0.60–0.67; if not, the
variant stays exploratory. G1 + G2 together are the paper's one-pair demonstration that the
pooling check is a different instrument from the corpus audit.

Outputs: `audit/caseval_known_answer/fresh_pairs.{json,md}`, corpora under `corpora/`.

## 9. Amendment 01 outcome, and Amendment 02 (appended 2026-11-01 after `fresh_pairs_validation.py`, before `length_gap_pure.py`)

**Outcome (`fresh_pairs.md`).**
- **F1 refuted.** The four-check + PERSON variant scores 4 of 6 on fresh pairs: it catches all
  three names plants (FA-N1..3) but flags two of the three unperturbed pairs (FN2, FN3). Cause:
  the safety carrier has 0.92 PERSON entities per row on its own, and the variant's PERSON
  dimension fires on either corpus (`any`). The variant is **not validated out of sample** and
  stays exploratory; the committed five-check result (0.60–0.67) is the primary number.
- F2 as expected: committed CASEVal misses FA-N1 (no PII vector), catches FA-N2/3, and also
  flags FN2/FN3 (false positives, from the names/addresses v1_rich partners' PROPN gaps and
  BM25 values).
- **G1 half-holds.** FA-L1 under `mean`: cos 0.962, committed CASEVal CLEAN (only D1 fires): the
  corpus audit misses the BOS artifact, as predicted. The variant says corpus-driven, for the
  wrong reason (carrier PERSON density), so G1 as written is refuted on that clause.
- **G2 neither holds nor refuted:** cos under `mean_nobos` 0.42. The length plant is confounded:
  the filler sentences are mundane domestic prose on both sides, which adds a shared content
  direction (the unperturbed pair sits at −0.20). The plant was never a pure length change.

**Amendment 02 — a pure length-gap pair.** Each positive row is replaced by the row concatenated
with itself (text + " " + text), so token length doubles and no new content enters either corpus.
Pairs: PL1 = safety × sentiment (no PII vector; the demonstration), PL2 = GYAFC-clean ×
politeness (the A-L2 partner, for continuity with the first set).

| ID | Prediction | Refuted if |
|---|---|---|
| G1′ | PL1 and PL2 under `mean`: cos > 0.9; committed CASEVal CLEAN (D1 is the only dimension that can fire) | cos < 0.5 or CORPUS-DRIVEN |
| G2′ | PL1 and PL2 under `mean_nobos`: \|cos\| within 0.15 of the unperturbed pair's cosine (−0.20 for safety × sentiment; 0.185 for GYAFC × politeness) | \|cos\| > 0.5 |

If G1′ and G2′ hold, the paper's one-pair demonstration is PL1: a corpus audit cannot see a
pooling artifact; re-measuring with the BOS position excluded removes it.

## 10. Amendment 02 outcome (appended 2026-11-01 after `length_gap_pure.py`)

- **G1′ holds.** PL1 (safety × sentiment) cos 0.932 and PL2 (GYAFC × politeness) cos 0.961
  under `mean`; committed CASEVal CLEAN on both, only D1 fires. The corpus audit cannot see a
  cosine produced by the BOS pooling term; this is the paper's "CASEVal misses it" pair.
- **G2′ refuted.** Under `mean_nobos` the self-duplicated pairs sit at 0.53 and 0.49, far from
  their unperturbed baselines (−0.20, 0.19). Doubling a row by repeating it changes the mean-pooled
  representation in a way shared across unrelated corpora (a repetition signature), so no
  planted length change is "pure": filler adds shared content, duplication adds shared repetition.
  Excluding BOS removes the BOS component (0.93–0.96 → ~0.5); the residual is a real shared
  representation of the manipulation.

**Consequence for the paper.** The one-pair demonstration splits in two: PL1 (or A-L2) shows
that CASEVal misses a 0.93–0.96 cosine when only token length differs; the headline pair H shows
the pooling check removing a BOS-driven cosine (0.993 → 0.068), because H's length difference is
natural, not planted. Planted length pairs cannot show the second half cleanly, and the paper
should say why.
