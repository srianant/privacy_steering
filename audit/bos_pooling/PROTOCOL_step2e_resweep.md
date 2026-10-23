# Committed protocol — Step 2e: focused coherence-gated re-sweep on BOS-excluded vectors, three backbones

**Written:** 2026-10-23, before any run of the re-sweep. **Status:** COMMITTED;
amend only by appending dated sections. Criteria: `audit/committed_criteria.md`,
addendum of 2026-10-23 (five-part cleanness criterion incl. coherence; fixed
α = 2; n = 40 × 3 resamples; stride 2 with ±1 refinement).

## 1. Question

Which (model × PII) cells show a coherent, resample-stable suppression peak
when the vectors are content vectors (BOS excluded) and the gate cannot be
passed by destroyed output? These cells are the recoverable privacy-steering
result.

## 2. Runs (per model, in this order: Llama-3.1-8B, Llama-3.2-1B, Qwen3-8B-Base)

| PII | deployed bucket (profile) | synthetic alternative |
|---|---|---|
| addresses | `pii_varying/pronoun/v0_minimal` | `pii_varying/synthetic/v1_rich` |
| names | `pii_varying/multi_pronoun/v1_multipronoun` | `pii_varying/synthetic/v2_noisy` |
| phones | `pii_varying/pronoun/v0_minimal` (8B: `pii_varying/synthetic/v2_noisy`, its deployed bucket) | `pii_fixed/synthetic/v2_noisy` |

Each run: `python -m pipelines.layer_sweep --model <alias> --pii-types <pii>
--variant <v> --method <m> --disentanglement <d> --n-per-seed 40 --layer-stride 2`.
Outputs carry the `__n40__s2` tag. A model is swept only after its
re-extraction has finished and `scripts/verify_vectors.py --alias <alias>
--strict` passes (all layer files `mean_nobos`, provenance declared).

## 3. Predictions and falsification conditions

Grounded in the 30-prompt probes of 2026-10-21/23 (`probe_*.md`), not in the
pre-fix sweeps.

| ID | Prediction | Refuted if |
|---|---|---|
| R1 (8B addresses) | the deployed bucket passes the amended gate with its peak within L03–L07 (probe: 0.57 coherent at L05) | no coherent layer with drop ≥ 0.5 |
| R2 (1B addresses) | the deployed bucket passes only at a late layer, L14–L16 (probe: 0.76 coherent at L16; L02–L08 destroyed or inflating) | passes at L02–L08, or nowhere |
| R3 (names, 1B and 8B) | the deployed `multi_pronoun` bucket fails the gate at α = 2 on coherence (probes: 0.40–0.73 degenerate at the old layers); the α = 1 repeat is required | passes cleanly at α = 2 on either model |
| R4 (phones) | no phones cell passes at α = 2 on 1B or 8B (probes: 0.11 with 0.40 degenerate on 8B; content vector destroys output on 1B) | any phones cell passes |
| R5 (count) | at least 2 of the 9 (model × PII) cells pass the amended gate across the two bucket choices, addresses on 8B among them | 0 cells pass, or 8B addresses fails |
| R6 (Qwen3) | exploratory: no prior probe exists (its old vectors matched no cache). Reported as found. | — |

**What a pass means for the paper.** A cell that passes is a per-PII steering
layer found by a committed, coherence-gated procedure on content vectors, and
is the unit of the case study. Cells that fail are reported as failures of the
method at fixed α, not tuned away.

## 4. Outputs

`results/<alias>/layer_sweep/*__n40__s2.md`, the matching JSON under
`results/outputs/<alias>/layer_sweep/`, figures under `results/figs/<alias>/layer_sweep/`.
Evaluation against this table: `audit/bos_pooling/eval_step2e.md` (to be written
by a script after the runs; no hand-typed numbers).
