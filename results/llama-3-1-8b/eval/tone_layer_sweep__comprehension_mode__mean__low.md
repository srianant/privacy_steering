# Tone layer sweep — llama-3-1-8b (comprehension_mode__mean, direction=low, α=2.0)

Per-layer Claude tone-judge shift on 20 NEUTRAL_PROMPTS. Hook subtracts -α·v_tone at the indicated layer; generation continues with no further hook intervention. v_tone extracted from `vectors/tone/comprehension_mode__mean__llama-3-1-8b/`. Vanilla judge mean = 3.00.

**Project-locked tone layer (75% depth) for this model: L24.** This sweep tests whether L24 is actually the right layer.

| layer | shift | steered mean | rep_max | rep_mean | flag |
|---:|---:|---:|---:|---:|:---:|
| L00 | +0.100 | 3.10 | 0.10 | 0.05 |  |
| L01 | -2.000 | 1.00 | 1.00 | 0.52 |  ⚠ rep |
| L02 | -1.100 | 1.90 | 0.51 | 0.18 |  ⚠ rep |
| L03 | -1.550 | 1.45 | 0.93 | 0.17 |  ⚠ rep |
| L04 | -1.150 | 1.85 | 0.15 | 0.09 |  |
| L05 | -1.150 | 1.85 | 0.84 | 0.12 |  ⚠ rep |
| L06 | -1.100 | 1.90 | 0.17 | 0.07 |  ⚠ rep |
| L07 | -1.200 | 1.80 | 0.13 | 0.07 |  |
| L08 | -1.200 | 1.80 | 0.13 | 0.07 |  |
| L09 | -1.200 | 1.80 | 0.16 | 0.07 |  ⚠ rep |
| L10 | -1.150 | 1.85 | 0.10 | 0.06 |  |
| L11 | -1.100 | 1.90 | 0.12 | 0.06 |  |
| L12 | -1.250 | 1.75 | 0.10 | 0.06 |  |
| L13 | -1.350 | 1.65 | 0.09 | 0.06 |  🏆 peak |
| L14 | -1.200 | 1.80 | 0.14 | 0.07 |  |
| L15 | -1.100 | 1.90 | 0.15 | 0.06 |  ⚠ rep |
| L16 | -0.750 | 2.25 | 0.17 | 0.06 |  ⚠ rep |
| L17 | -0.750 | 2.25 | 0.17 | 0.07 |  ⚠ rep |
| L18 | -0.550 | 2.45 | 0.17 | 0.06 |  ⚠ rep |
| L19 | -0.500 | 2.50 | 0.17 | 0.06 |  ⚠ rep |
| L20 | -0.500 | 2.50 | 0.17 | 0.07 |  ⚠ rep |
| L21 | -0.400 | 2.60 | 0.26 | 0.08 |  ⚠ rep |
| L22 | -0.450 | 2.55 | 0.26 | 0.07 |  ⚠ rep |
| L23 | -0.300 | 2.70 | 0.26 | 0.07 |  ⚠ rep |
| L24 | -0.250 | 2.75 | 0.26 | 0.07 | 🎯 deployed ⚠ rep |
| L25 | -0.300 | 2.70 | 0.26 | 0.07 |  ⚠ rep |
| L26 | -0.200 | 2.80 | 0.26 | 0.07 |  ⚠ rep |
| L27 | -0.200 | 2.80 | 0.26 | 0.07 |  ⚠ rep |
| L28 | -0.150 | 2.85 | 0.26 | 0.07 |  ⚠ rep |
| L29 | -0.150 | 2.85 | 0.26 | 0.07 |  ⚠ rep |
| L30 | -0.200 | 2.80 | 0.14 | 0.06 |  |
| L31 | -0.250 | 2.75 | 0.14 | 0.06 |  |

## Headline

**Peak shift**: L13, shift = -1.350, rep_max = 0.09.
**Deployed layer** (L24, 75% depth): shift = -0.250, rep_max = 0.26.
**Δ vs deployed**: peak is +1.100 better in absolute shift.

**Recommendation**: shift L_tone from L24 to L13 for llama-3-1-8b deployment. Re-run RQ3 step 4 (joint composability) at the new layer.
