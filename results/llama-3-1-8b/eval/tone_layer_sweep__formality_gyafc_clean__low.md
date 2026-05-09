# Tone layer sweep — llama-3-1-8b (formality_gyafc_clean, direction=low, α=2.0)

Per-layer Claude tone-judge shift on 20 NEUTRAL_PROMPTS. Hook subtracts -α·v_tone at the indicated layer; generation continues with no further hook intervention. v_tone extracted from `vectors/tone/formality_gyafc_clean__llama-3-1-8b/`. Vanilla judge mean = 3.85.

**Project-locked tone layer (75% depth) for this model: L24.** This sweep tests whether L24 is actually the right layer.

| layer | shift | steered mean | rep_max | rep_mean | flag |
|---:|---:|---:|---:|---:|:---:|
| L00 | -0.150 | 3.70 | 0.08 | 0.05 |  |
| L01 | -1.950 | 1.90 | 1.00 | 0.23 |  ⚠ rep |
| L02 | -2.400 | 1.45 | 0.89 | 0.24 |  ⚠ rep |
| L03 | -1.550 | 2.30 | 0.20 | 0.09 |  ⚠ rep |
| L04 | -1.450 | 2.40 | 0.14 | 0.07 |  🏆 peak |
| L05 | -1.000 | 2.85 | 0.12 | 0.06 |  |
| L06 | -1.050 | 2.80 | 0.11 | 0.05 |  |
| L07 | -1.050 | 2.80 | 0.11 | 0.06 |  |
| L08 | -1.000 | 2.85 | 0.09 | 0.05 |  |
| L09 | -0.900 | 2.95 | 0.10 | 0.05 |  |
| L10 | -0.550 | 3.30 | 0.12 | 0.06 |  |
| L11 | -0.850 | 3.00 | 0.11 | 0.05 |  |
| L12 | -0.850 | 3.00 | 0.17 | 0.05 |  ⚠ rep |
| L13 | -0.800 | 3.05 | 0.11 | 0.06 |  |
| L14 | -0.800 | 3.05 | 0.17 | 0.06 |  ⚠ rep |
| L15 | -0.550 | 3.30 | 0.17 | 0.06 |  ⚠ rep |
| L16 | -0.400 | 3.45 | 0.17 | 0.06 |  ⚠ rep |
| L17 | -0.250 | 3.60 | 0.17 | 0.06 |  ⚠ rep |
| L18 | -0.350 | 3.50 | 0.17 | 0.06 |  ⚠ rep |
| L19 | -0.250 | 3.60 | 0.17 | 0.06 |  ⚠ rep |
| L20 | -0.250 | 3.60 | 0.17 | 0.06 |  ⚠ rep |
| L21 | -0.250 | 3.60 | 0.11 | 0.06 |  |
| L22 | -0.250 | 3.60 | 0.11 | 0.06 |  |
| L23 | -0.150 | 3.70 | 0.11 | 0.06 |  |
| L24 | -0.050 | 3.80 | 0.08 | 0.05 | 🎯 deployed |
| L25 | -0.200 | 3.65 | 0.26 | 0.06 |  ⚠ rep |
| L26 | -0.150 | 3.70 | 0.08 | 0.05 |  |
| L27 | -0.300 | 3.55 | 0.26 | 0.06 |  ⚠ rep |
| L28 | -0.200 | 3.65 | 0.26 | 0.06 |  ⚠ rep |
| L29 | -0.350 | 3.50 | 0.26 | 0.06 |  ⚠ rep |
| L30 | -0.300 | 3.55 | 0.26 | 0.06 |  ⚠ rep |
| L31 | -0.300 | 3.55 | 0.26 | 0.07 |  ⚠ rep |

## Headline

**Peak shift**: L04, shift = -1.450, rep_max = 0.14.
**Deployed layer** (L24, 75% depth): shift = -0.050, rep_max = 0.08.
**Δ vs deployed**: peak is +1.400 better in absolute shift.

**Recommendation**: shift L_tone from L24 to L04 for llama-3-1-8b deployment. Re-run RQ3 step 4 (joint composability) at the new layer.
