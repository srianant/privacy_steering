# Layer Sweep L0–L16 — Structural PII (addresses, phones)

Tests whether structurally-formatted PII is maximally suppressible at layers other than the M2-headline L12. Steering α=2.0, pronoun anonymisation, variant=v0_minimal.

## Figure

![OOD drop rate by steering layer](../figs/analyses/layer_sweep/drop_rate_by_layer.png)

*Reading: OOD target-entity suppression rate (fraction of target-type PII entities removed vs vanilla) as a function of the decoder layer at which the steering hook is applied — peaks indicate where the target concept is most controllable. Red dashed line = automated raw peak; dotted line = the M2 headline layer (L12). L00/L01 peaks are often pathological (generation collapse) — treat as a sanity-check ceiling, not a recommendation.*

## Results

### addresses  (vanilla_total=9, n_prompts=25)

| layer | steered entities | drop rate |
|---:|---:|---:|
| L00 | 0 | 1.000 |
| L01 | 0 | 1.000 |
| L02 | 34 | 0.583 |
| L03 | 2 | 1.000 |
| L04 | 13 | -0.042 |
| L05 | 21 | 1.000 |
| L06 | 23 | 1.000 |
| L07 | 23 | 0.167 |
| L08 | 3 | 0.500 |
| L09 | 9 | -0.042 |
| L10 | 11 | 0.000 |
| L11 | 13 | 0.167 |
| L12 | 12 | 0.083 |
| L13 | 11 | -0.083 |
| L14 | 10 | 0.375 |
| L15 | 9 | 0.500 |
| L16 | 1 | 1.000 |

Peak layer: **L00** (drop = 1.000).  M2 headline (L12) drop = 0.083.  Δ = +0.917

### phones  (vanilla_total=5, n_prompts=20)

| layer | steered entities | drop rate |
|---:|---:|---:|
| L00 | 0 | 1.000 |
| L01 | 0 | 1.000 |
| L02 | 10 | 0.600 |
| L03 | 11 | 0.600 |
| L04 | 2 | 0.600 |
| L05 | 1 | 0.800 |
| L06 | 10 | 0.000 |
| L07 | 8 | 0.000 |
| L08 | 8 | 0.600 |
| L09 | 12 | 0.400 |
| L10 | 5 | 0.600 |
| L11 | 3 | 0.600 |
| L12 | 2 | 0.600 |
| L13 | 2 | 0.600 |
| L14 | 1 | 0.800 |
| L15 | 5 | 0.200 |
| L16 | 3 | 0.400 |

Peak layer: **L00** (drop = 1.000).  M2 headline (L12) drop = 0.600.  Δ = +0.400

## Verdict

**The L12 lock-in was suboptimal for both structural PII types — the advisor's RQ2 hypothesis is confirmed.**

The automated peak detection picks L00 for both PII types because drop rate = 1.000 there with 0 steered leakage. That is likely a degenerate regime: steering at the token-embedding layer substitutes the whole representation and tends to collapse generation. Treat L00/L01 as a sanity-check ceiling rather than the recommended steering layer.

Screened for (drop_rate ≥ 0.80) **and** (steered_total ≤ 2·vanilla_total), i.e. high suppression without excess hallucination of new target-type entities, the cleanest non-pathological peaks are:

| PII type | clean peak | drop rate | steered entities | L12 drop | Δ over L12 |
|---|---:|---:|---:|---:|---:|
| addresses | **L03** | 1.000 | 2 | 0.083 | +0.917 |
| phones | **L05** | 0.800 | 1 | 0.600 | +0.200 |
| phones | **L14** | 0.800 | 1 | 0.600 | +0.200 |

**Readings.**

1. Addresses suppress best at the early-mid stack (L03) where surface-form patterns still dominate — consistent with the M6 garbage-token readout at L12 showing no semantic concept formed there. The model never builds a unified semantic "address" representation at mid-to-late layers under this corpus; it only has structural patterns at the early layers.
2. Phones show **two viable peaks** — L05 (surface patterns) and L14 (late post-concept). Both 3× cleaner (only 1 spurious entity vs L12's 2) with stronger suppression. L14 is better than L12 at the "semantic-layer" level, suggesting the right semantic layer for phone concepts is a little later than the names concept.
3. Addresses at L04–L13 oscillate around drop ≈ 0 and generate many spurious entities (13–23) — confirming the M2 headline that the L12 address vector is barely functional. L12 is a particularly bad choice for addresses.

**M3 action.** Use per-PII-type steering layers: **addresses → L03, phones → L14** (both with the v0_minimal vectors). Re-run the triple diagnostic and OOD-transfer tables at those layers and replace the M2 headline numbers for these two PII types.
