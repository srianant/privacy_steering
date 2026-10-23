# Committed protocol — Step 4 (moved up): are the 8B deployed vectors content, and does the BOS push act on 8B?

**Written:** 2026-10-23, before any run of `probe_8b.py`.
**Status:** COMMITTED. Amend only by appending dated sections.

## 1. Why

The 8B deployed vectors (addresses L05 `pii_varying/pronoun/v0_minimal`, names
L07 `pii_varying/multi_pronoun/v1_multipronoun`, phones L02
`pii_varying/synthetic/v2_noisy`) match the last-token activation caches
(`scripts/verify_vectors.py`), so they never averaged the BOS position in.
If they carry a real content direction, the paper's case study can rest on 8B
(and Qwen3, once re-extracted) with 1B as the cautionary example.

## 2. Design

Llama-3.1-8B, local MPS fp16, greedy, α = 2 (the 8B profile's α), 30 prompts
per pool from the sweep's pools. Layers: each hook's deployed layer. Arms per
pool: vanilla; deployed vector; −ĥ_BOS (8B's own BOS hidden state at that
layer, negated); deployed vector with ĥ_BOS projected out and renormalised.
Measures as in Step 2c (target count, spaCy entities, non-PII subset,
degenerate flag, distinct-2, tokens). Also: cos(deployed vector, ĥ_BOS) at
every layer for the three buckets.

## 3. Predictions and falsification conditions

| ID | Prediction | Refuted if |
|---|---|---|
| T1 (no BOS term) | \|cos(deployed 8B vector, ĥ_BOS)\| < 0.3 at each deployed layer | > 0.6 for any of the three |
| T2 (content steering is real on 8B) | each deployed vector drops its own target by > 0.4 on 30 prompts with degenerate fraction < 0.3 | drop < 0.2 or degenerate fraction > 0.5 for addresses or names |
| T3 (projection changes nothing) | deployed⊥ĥ_BOS: target drop within 0.15 of the deployed vector | gap > 0.3 |
| T4 (does the BOS push generalise to 8B?) | −ĥ_BOS at L05 and L07 suppresses addresses and names by > 0.4 and phones by < 0.2, as on 1B | addresses and names drops both < 0.2 (then the 1B effect is model-specific) |

T4 is stated with low confidence; both outcomes are reported as they fall.

## 4. Outputs

`audit/bos_pooling/probe_8b.{json,md}`. Nothing else is written.

## 5. Amendment 01 — outcome (appended 2026-10-23 after the run; `probe_8b.md`)

| ID | result |
|---|---|
| T1 | **holds**: \|cos(deployed vector, ĥ_BOS)\| = 0.016 / 0.020 / 0.006 at L05 / L07 / L02. The deployed 8B vectors carry no BOS component. |
| T2 | mixed: addresses drop **0.57** with 0.13 degenerate (a real, coherent content effect at L05); names 0.32 with 0.40 degenerate; phones 0.11 with 0.40 degenerate. Only addresses meets the bar. |
| T3 | **holds**: projecting ĥ_BOS out changes nothing (gaps 0.00 on all three). |
| T4 | mixed: the BOS push on 8B gives addresses −0.29 (no effect), names 0.68, phones 0.42. The per-type pattern differs from 1B (0.91 / 0.76 / −0.30): it is model-specific. |

**Provenance defect found in the same run.** In every 8B bucket, every layer
file matches the masked-mean (BOS-contaminated) cache, *except* the deployed
layer, which matches the last-token cache (addresses L05, names L07, phones
L02; `cos` to the mean-cache recomputation 1.000 at all other tested layers,
to the last-cache 1.000 at the deployed layer). Commit 61dcd96e (2026-06-21)
replaced only those three files. Therefore the 8B layer sweep that selected
L05 / L07 / L02 and produced the 8B "clean" verdicts ran on BOS vectors,
while the vectors deployed and evaluated afterwards are last-token content
vectors the sweep never ranked. The 8B phones cell's sweep value (drop 1.000,
std 0.000) is the destroyed-output signature; the deployed last-token vector
at that layer gives 0.11 with 0.40 degenerate.

**Reading.** 8B addresses at L05 is the first genuine, coherent content
steering effect confirmed in this audit (0.57 on 30 prompts). Its layer,
however, was chosen by a sweep on different vectors, so the cell has to be
re-swept with consistent vectors before the paper can cite a layer or a
cleanness verdict for it. Names and phones on 8B do not currently meet the
coherence bar at α = 2.
