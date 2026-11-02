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
