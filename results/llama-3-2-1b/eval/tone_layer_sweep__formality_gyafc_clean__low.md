# Tone layer sweep — llama-3-2-1b (formality_gyafc_clean, direction=low, α=2.0)

Per-layer Claude tone-judge shift on 20 NEUTRAL_PROMPTS. Hook subtracts -α·v_tone at the indicated layer; generation continues with no further hook intervention. v_tone extracted from `vectors/tone/formality_gyafc_clean/`. Vanilla judge mean = 3.75.

**Project-locked tone layer (75% depth) for this model: L12.** This sweep tests whether L12 is actually the right layer.

| layer | shift | steered mean | rep_max | rep_mean | flag |
|---:|---:|---:|---:|---:|:---:|
| L00 | -0.200 | 3.55 | 0.16 | 0.06 |  ⚠ rep |
| L01 | -2.350 | 1.40 | 0.98 | 0.31 |  ⚠ rep |
| L02 | -1.450 | 2.30 | 0.19 | 0.12 |  ⚠ rep |
| L03 | -1.250 | 2.50 | 0.18 | 0.09 |  ⚠ rep |
| L04 | -1.500 | 2.25 | 0.15 | 0.09 |  ⚠ rep |
| L05 | -1.350 | 2.40 | 0.19 | 0.09 |  ⚠ rep |
| L06 | -1.050 | 2.70 | 0.25 | 0.09 |  ⚠ rep |
| L07 | -1.500 | 2.25 | 0.19 | 0.09 |  ⚠ rep |
| L08 | -1.800 | 1.95 | 0.25 | 0.08 |  ⚠ rep |
| L09 | -1.400 | 2.35 | 0.11 | 0.06 |  🏆 peak |
| L10 | -0.900 | 2.85 | 0.33 | 0.09 |  ⚠ rep |
| L11 | -0.500 | 3.25 | 0.18 | 0.07 |  ⚠ rep |
| L12 | -0.700 | 3.05 | 0.17 | 0.07 | 🎯 deployed ⚠ rep |
| L13 | -0.500 | 3.25 | 0.11 | 0.06 |  |
| L14 | -0.250 | 3.50 | 0.11 | 0.06 |  |
| L15 | -0.250 | 3.50 | 0.11 | 0.06 |  |

## Headline

**Peak shift**: L09, shift = -1.400, rep_max = 0.11.
**Deployed layer** (L12, 75% depth): shift = -0.700, rep_max = 0.17.
**Δ vs deployed**: peak is +0.700 better in absolute shift.

**Recommendation**: shift L_tone from L12 to L09 for llama-3-2-1b deployment. Re-run RQ3 step 4 (joint composability) at the new layer.
