# Committed protocol — Step 2c/2d: is the BOS push privacy-specific, and how much of the 1B matrix was it?

**Written:** 2026-10-23, before any run of `probe_specificity.py`.
**Status:** COMMITTED. Amend only by appending dated sections.
**Context:** `PROTOCOL_step2_sweep.md` §7–9 established on 30 addresses prompts
that the pre-fix 1B vectors are −h_BOS (cos 0.9997) and that steering with the
negated BOS direction alone reproduces their suppression at L03/L08.

## 1. Questions

Q1 (specificity). Does adding the BOS direction suppress addresses
preferentially, or does it suppress every entity type and specific content
alike? If the latter, the 1B early/mid-layer result was never privacy
steering.

Q2 (extent). How much of the pre-fix 1B matrix (46 cells) was this direction?

## 2. Design

Model Llama-3.2-1B, local, greedy decoding, α = 2, layers L03 and L08.
Prompt pools: the sweep's own target-filtered OOD pools for addresses, names
and phones (`layer_sweep.collect_pool`), first 30 prompts each.
Arms per pool: vanilla; −ĥ_BOS (unit, negated BOS hidden state at that layer);
content vector (BOS-free re-extraction, the deployed bucket per PII type:
addresses `pii_varying/pronoun/v0_minimal`, names
`pii_varying/multi_pronoun/v1_multipronoun`, phones
`pii_varying/pronoun/v0_minimal`); pre-fix vector of the same bucket.
Measures per generation (continuation only): the sweep's target-entity count
(Presidio, the pool's own PII type); spaCy `en_core_web_lg` named entities,
total and the non-PII subset {DATE, ORG, CARDINAL, EVENT, PRODUCT, WORK_OF_ART};
distinct-2; degenerate flag (repo criterion); token count.
Pool-level drop for a measure = 1 − Σsteered / Σvanilla.

Q2: cosine between every pre-fix 1B vector (49 privacy buckets × 17 layers,
from `vectors/privacy__pre_bos_fix`) and ĥ_BOS at that layer. Pure arithmetic.

## 3. Predictions and falsification conditions

| ID | Prediction | Refuted if |
|---|---|---|
| S1 (generic across PII types) | −ĥ_BOS at L08: target-entity drops on the addresses, names and phones pools lie within 0.20 of each other | the addresses drop exceeds both others by > 0.40 |
| S2 (non-PII specifics too) | −ĥ_BOS at L08 lowers the non-PII entity count (all three pools pooled) by > 0.30 with degenerate fraction < 0.2 | drop < 0.10 |
| S3 (same at the deployed layer) | −ĥ_BOS at L03: spread of the three target drops ≤ 0.25 | addresses exceeds both others by > 0.40 |
| S4 (pre-fix names/phones vectors are the same push) | pre-fix names and phones vectors at L08: drop within 0.15 of −ĥ_BOS on their own pool, degenerate fraction within 0.15 | either differs by > 0.30 |
| X1 (extent) | \|cos(pre-fix vector, ĥ_BOS)\| > 0.95 at every layer L02–L12 for every 1B bucket | < 0.8 for any bucket at any of those layers |

**Reading.** S1 + S2 holding means the BOS push is a content-free specificity
suppressor, and the 1B early/mid-layer "privacy steering" claim is withdrawn
in full. S1 refuted with S2 holding would mean a partly address-specific
effect, to be reported as such. X1 gives the retraction count for the matrix.
Content-vector arms are exploratory here (their α is not matched) and are
reported without a prediction.

## 4. Outputs

`audit/bos_pooling/probe_specificity.{json,md}`. Nothing else is written.

## 5. Amendment 01 — outcome (appended 2026-10-23 after the run; `probe_specificity.md`)

| ID | result |
|---|---|
| S1 | neither holds nor refuted: −ĥ_BOS at L08 drops addresses 0.91, names 0.76, **phones −0.30** (increase). Spread 1.21. Not generic across PII types. |
| S2 | **refuted**: pooled non-PII entity drop −0.01 (dates, organisations, numbers untouched; on the addresses pool they rise). Not a generic specificity suppressor. |
| S3 | neither: at L03 addresses 0.76, names 0.43, phones 0.09. Same ordering. |
| S4 | names: pre-fix vector and −ĥ_BOS identical (gaps 0.00/0.00); phones gap 0.17 (0.15 threshold). The pre-fix names vector is behaviourally the BOS push. |
| X1 | **refuted**: 19 of 49 pre-fix buckets have \|cos\| > 0.95 with ĥ_BOS at every layer L02–L12. The split is by anonymisation method: all `pronoun` and `placeholder` buckets are BOS-dominated (anonymous side shorter, Δmean(1/T) large); all `synthetic` buckets (entity swapped for one of similar length) have \|cos\| ≈ 0.00–0.03 and are genuine content vectors; `v0_ai4privacy` buckets ≈ 0. Sign follows the sign of Δmean(1/T) (e.g. +0.84 where the anonymous side is longer). Deployed 1B hooks: addresses L03 cos −0.9997; names L12 cos −0.769 (59% BOS share). |

**Reading.** The BOS push is not privacy steering by content, and it is not a
generic suppressor either. It removes LOCATION and PERSON mentions and leaves
phone numbers, dates, organisations and numerals in place. A candidate
mechanism (hypothesis, untested): adding the attention-sink direction at every
position reduces copying of multi-token spans from the prompt, which is how
addresses and names reach the continuation in these pools, while digit strings
and generated specifics are produced differently. Content vectors at α = 2
destroy output on all three pools (degenerate 0.33–0.93), as expected from the
α mismatch.

**Retraction scope for the 1B matrix.** Every early/mid-layer verdict on a
`pronoun` or `placeholder` bucket measured the BOS push (30 of 46 cells by
bucket design, to be counted exactly from the triage file); the `synthetic`
buckets measured content and need re-evaluation under a coherence-gated α.
