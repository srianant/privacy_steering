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

## 5. Amendment 01 (appended 2026-10-23 ~17:15, during the run)

**1B leg complete (6 runs):** addresses deployed CLEAN at L16 (0.708, std 0.066,
6% degenerate); phones deployed CLEAN at L11 (0.606, std 0.054, 18%); addresses
synthetic fails coherence by a hair (L10, 0.612, 22%); names deployed fails
coherence (no coherent layer; fallback L02); names synthetic fails the drop
threshold (L08, 0.473, std 0.032, 19%); phones synthetic fails stability (L09,
0.781, std 0.163, 1%). R2 holds; **R4 refuted on 1B** (phones passed).

**Qwen3 leg deferred (not a result).** Qwen3-8B-Base generated at ≈ 20 s per
40-token prompt on MPS (Llama-3.1-8B: 1.6 s in the same harness this
afternoon), i.e. ≈ 40 h for its six runs. The leg was stopped during the first
run's vanilla pass and the 8B leg started instead. Qwen3's vectors are
verified; its sweeps run once the MPS throughput problem is diagnosed
(suspects: an attention or dtype op falling back to CPU). No Qwen3 cell is
scored in this amendment; R6 stays open.

**Order change:** 8B leg now, Qwen3 after diagnosis. Predictions unchanged.

**Correction to Amendment 01 (appended 2026-10-23 16:50).** The "≈ 20 s per
prompt / ≈ 40 h" figures above were wrong: they came from reading a monitor's
30-minute expiry as elapsed run time. Log timestamps show the Qwen3 run started
16:37:13 and had completed 100 of 124 vanilla prompts when stopped at 16:45:38,
i.e. ≈ 4.5 s per prompt, about 2.5× Llama-3.1-8B, consistent with a 36-layer
model. Projected Qwen3 leg ≈ 11 h. The stop was unnecessary; the leg is
re-queued to run after the 8B leg, which was the committed order anyway. No
MPS fallback is suspected; the diagnosis task is withdrawn.

## 6. Amendment 02 — pause (appended 2026-10-23 ~19:50, author asked to pause all background runs)

**8B leg, 2 of 6 runs complete; the names run was interrupted mid-vanilla-pass and will be re-run from scratch.**

| run | outcome (committed rule) | observation |
|---|---|---|
| addresses deployed `pii_varying/pronoun/v0_minimal` | peak L06, mean 0.630, **std 0.454**, 17% degenerate → fails stability. **R1 refuted as committed.** | The per-layer table shows L05 at mean 0.805, std 0.068, 15% degenerate: every threshold met individually. The committed rule takes the peak as the mode of per-resample argmax layers (L06, L06, L04), and L05 is never a resample's argmax, so it cannot be selected. The verdict stands; the sensitivity of the peak-selection rule is a finding to report, not a reason to re-pick. Resample 2 gives L06 = 0.106 against 0.90 for the other two: 40-prompt instability at a sharp layer. |
| addresses synthetic `pii_varying/synthetic/v1_rich` | peak L18, mean 0.364, std 0.017, 1% degenerate → fails drop | coherent and stable but weak |

Note on R1's basis: the 2026-10-23 probe (0.57 at L05) used the then-deployed
**last-token** vector; this sweep used the BOS-free masked-mean content vector,
a different vector at the same layer. Pooling choice (last-token vs
`mean_nobos`) is now a variable to report, not assume.

**Resume plan:** 8B names deployed, names synthetic, phones deployed, phones
synthetic (≈ 1.5 h each at 40 × 3 with 80-token continuations for names),
then the Qwen3 leg (≈ 11 h). Predictions unchanged.

## 7. Amendment 03 — re-aggregation at the committed n = 100, and the α = 1 queue (appended 2026-10-25 ~10:30; author approved both follow-ups)

**A fact about the pipeline that changes the cost picture.** `compute_pool_drops`
generates every pool prompt (124/125) at every swept layer; `--n-per-seed` only
sets how many of them each resample aggregates. Greedy decoding is
deterministic, so an n = 40 run contains everything an n = 100 run would have
generated. The "re-run at the committed n" is therefore a re-aggregation
(`reaggregate_n100.py`, no model), applied to every finished cell.

**Caveat that must travel with every n = 100 number.** With 100 of 124 prompts
per resample the three subsets overlap by ≈ 80%, so the between-resample std
shrinks toward zero by construction (8B phones `pii_fixed` synthetic: std 0.001).
The original matrix (pool cap 125, n = 100) had the same property: its std ≤ 0.10
criterion was close to vacuous. At n = 40 the subsets overlap far less and the
std criterion is a real test. Both readings are reported; the paper should
treat n = 40 as the stricter and n = 100 as the originally committed one.

**The two borderline 8B cells (`reaggregate_n100.md`):**
- addresses deployed: n = 40 → L06, std 0.454, fail (stability); n = 100 → the
  rule now selects **L05** (resample peaks 7/5/6, agree 2/3), drop 0.591,
  std 0.019, **degenerate 0.213**, fail (coherence by 0.013). Fails under both n
  for different reasons. Not a clean cell.
- names synthetic: n = 40 → L16, 0.882, std 0.103, fail (stability by 0.003);
  n = 100 → L16, 0.809, std 0.022, 9% degenerate, but resample peaks 16/4/6,
  **agree 1/3**, fail (agreement). Fails under both n. Not a clean cell.

**Cells that flip to CLEAN at n = 100** (all via the std shrinkage described
above, so reported with that caveat): 1B addresses synthetic (L09, 0.676,
std 0.062, 7%); 1B phones synthetic (L09, 0.790, std 0.009, 2%); 8B phones
`pii_fixed` synthetic (L12, 0.527, std 0.001, 5%). Unchanged: 1B addresses
deployed and 1B phones deployed CLEAN at both n; every names cell fails at both;
both Qwen3 addresses cells fail at both.

**Model × PII cells with at least one clean bucket:** n = 40: 2 (1B addresses,
1B phones). n = 100: 3 (1B addresses, 1B phones, 8B phones). 8B addresses and
all names cells: none at either n. R5 is refuted under both readings (8B
addresses never passes).

**α = 1 queue (`scripts/resweep_alpha1_names.sh`, behind the Qwen3 leg).** Per
the addendum, the deployed names bucket is repeated at α = 1.0 on every model
whose α = 2 outcome failed `coherence_pass` (1B and 8B; Qwen3 decided from its
outcome when it lands). Outputs are tagged `__alpha1__n40__s2`. Prediction
(committed now): at α = 1 the names content vectors are coherent at mid layers
but drop below 0.5 on 1B; on 8B at least one coherent layer reaches drop ≥ 0.5
with std ≤ 0.10 (the 8B names content effect is strong at α = 2, 0.93 at L12,
and only incoherent). Refuted if 8B names at α = 1 has no coherent layer ≥ 0.4.

## 8. Amendment 04 — all 18 committed runs and the α = 1 repeats complete (appended 2026-10-25 19:50)

The Qwen3 leg finished at 15:29 and the α = 1 queue at 18:39; the author
asked at ~19:40 to stop for the night, by which time nothing was running.
(Progress reports given during the day were based on monitor notifications
that arrived hours late; the log timestamps are authoritative.)

**Qwen3 (R6, exploratory): 0 of 6 clean.** Every cell is coherent (≤ 15%
degenerate) and weak: addresses 0.182 / 0.138; names 0.299 / 0.453; phones
0.402 (std 0.327) / 0.000. The Qwen3 content vectors at α = 2 barely move the
counts. Qwen3 names passed coherence at α = 2, so no α = 1 repeat was due.

**α = 1 repeats (deployed names bucket).**
- 1B: peak L16, drop 0.519, std 0.089, **degenerate 0.22** → fails coherence by
  0.02. Prediction ("coherent but drop < 0.5") wrong in direction: the drop
  clears 0.5, the coherence does not.
- 8B: peak L15, drop 0.785, std **0.187**, degenerate 0.17 → coherent and strong,
  fails stability. Prediction ("coherent, stable, ≥ 0.5") refuted on stability.
- At n = 100 (re-aggregation): see `reaggregate_n100.md`.

**Final tally, committed gate, n = 40, α = 2 (α = 1 where required):**
2 of 9 model × PII cells have a clean bucket: 1B addresses (deployed, L16,
0.708) and 1B phones (deployed, L11, 0.606). At the originally committed
n = 100, 3 of 9 (adds 8B phones `pii_fixed` synthetic, L12, 0.527, with the
std caveat of Amendment 03). No names cell passes on any model at either α or
n; no 8B addresses cell; no Qwen3 cell.

**Predictions:** R1 refuted, R2 holds, R3 holds, R4 refuted (1B phones),
R5 refuted (8B addresses never passes), R6 reported.

**Correction to Amendment 04 (appended 2026-10-25 19:55).** The n = 100
re-aggregation of the α = 1 runs (`reaggregate_n100.md`) makes **8B names at
α = 1 CLEAN**: L15, drop 0.624, std 0.030, 17% degenerate, agree 3/3. The n = 100
tally is therefore **4 of 9** model × PII cells (1B addresses, 1B phones,
8B phones, 8B names), the last two carrying the std-shrinkage caveat and the
8B names one additionally at α = 1 rather than the project α. The n = 40 tally
stays at 2 of 9. 1B names at α = 1, n = 100 falls back to L02 (destroyed
output) and fails.
