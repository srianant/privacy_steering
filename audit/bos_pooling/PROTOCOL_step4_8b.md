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
