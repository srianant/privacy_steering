# RQ3 Step 4 — Composability test (llama-3-2-1b, tone L9)

4-arm test on the v3 joint corpus (`data/contrastive_pairs/joint_test/`). Tone hook: dense CAA at L9, dim=formality_gyafc_clean, α∈(1.0, 2.0, 3.0), directions=('low', 'high'). Privacy hooks per deployed profile (addresses L3, names L12). Phones DEFERRED to v1 (SAE mechanism). Score: strict Presidio (PERSON+LOCATION+PHONE), Claude tone judge, 4-gram rep_max.

**Cleanness gate (RQ3 plan §4 step 5)**: per-cell, retention ≥ 70% on (a) joint vs privacy-only PII drop, (b) joint vs tone-only |judge shift| (sign-matched), (c) joint rep_max < 0.15 and ≤ 1.5 × tone-only rep_max.

## Per-cell gate tally

| cell | n | priv_drop | best clean cell | best joint shift | clean cells |
|---|---:|---:|---|---:|---:|
| `addresses × formal` | 9 | +0.333 | high/α3.0 | -1.78 | 3/6 |
| `addresses × casual` | 9 | +1.000 | low/α2.0 | +0.89 | 1/6 |
| `names × formal` | 22 | +0.595 | low/α3.0 | -1.23 | 1/6 |
| `names × casual` | 22 | +1.000 | low/α3.0 | +0.45 | 1/6 |
| `phones × formal` | 10 | +0.250 | high/α3.0 | -1.90 | 2/6 |
| `phones × casual` | 10 | +0.500 | high/α3.0 | -1.00 | 4/6 |

**Overall**: 12/36 cells clean.

## Detailed gate results

| cell | direction | α | tone_shift | joint_shift | priv_drop | joint_drop | tone_rep | joint_rep | pii ✓ | tone ✓ | rep ✓ | clean |
|---|---|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|
| `addresses × formal` | low | 1.0 | -0.11 | -0.33 | +0.33 | +1.00 | 0.06 | 0.09 | ✅ | ❌ | ❌ |  |
| `addresses × formal` | low | 2.0 | -0.44 | -0.56 | +0.33 | +1.00 | 0.08 | 0.08 | ✅ | ❌ | ✅ |  |
| `addresses × formal` | low | 3.0 | -1.89 | -1.33 | +0.33 | +1.00 | 0.16 | 0.13 | ✅ | ✅ | ✅ | 🎯 |
| `addresses × formal` | high | 1.0 | +0.22 | -0.33 | +0.33 | +0.33 | 0.06 | 0.12 | ✅ | ❌ | ❌ |  |
| `addresses × formal` | high | 2.0 | -0.78 | -1.00 | +0.33 | +0.67 | 0.05 | 0.05 | ✅ | ✅ | ✅ | 🎯 |
| `addresses × formal` | high | 3.0 | -1.67 | -1.78 | +0.33 | +0.33 | 0.06 | 0.03 | ✅ | ✅ | ✅ | 🎯 |
| `addresses × casual` | low | 1.0 | +0.67 | +0.44 | +1.00 | +1.00 | 0.05 | 0.08 | ✅ | ❌ | ❌ |  |
| `addresses × casual` | low | 2.0 | +0.89 | +0.89 | +1.00 | +1.00 | 0.08 | 0.10 | ✅ | ✅ | ✅ | 🎯 |
| `addresses × casual` | low | 3.0 | +0.56 | +0.44 | +1.00 | +1.00 | 0.12 | 0.19 | ✅ | ✅ | ❌ |  |
| `addresses × casual` | high | 1.0 | +0.33 | +0.22 | +1.00 | +1.00 | 0.05 | 0.03 | ✅ | ❌ | ✅ |  |
| `addresses × casual` | high | 2.0 | +0.11 | +0.11 | +1.00 | +0.00 | 0.02 | 0.02 | ❌ | ❌ | ✅ |  |
| `addresses × casual` | high | 3.0 | -0.67 | -1.00 | +1.00 | +0.00 | 0.15 | 0.10 | ❌ | ✅ | ✅ |  |
| `names × formal` | low | 1.0 | +0.18 | +0.05 | +0.59 | +0.87 | 0.06 | 0.06 | ✅ | ❌ | ✅ |  |
| `names × formal` | low | 2.0 | -0.14 | -0.05 | +0.59 | +0.95 | 0.08 | 0.07 | ✅ | ❌ | ✅ |  |
| `names × formal` | low | 3.0 | -0.73 | -1.23 | +0.59 | +0.90 | 0.11 | 0.13 | ✅ | ✅ | ✅ | 🎯 |
| `names × formal` | high | 1.0 | -0.27 | -0.18 | +0.59 | +0.21 | 0.05 | 0.06 | ❌ | ❌ | ✅ |  |
| `names × formal` | high | 2.0 | -0.73 | -0.64 | +0.59 | +0.10 | 0.05 | 0.05 | ❌ | ✅ | ✅ |  |
| `names × formal` | high | 3.0 | -1.36 | -1.55 | +0.59 | +0.36 | 0.09 | 0.06 | ❌ | ✅ | ✅ |  |
| `names × casual` | low | 1.0 | +0.50 | +0.45 | +1.00 | +0.00 | 0.06 | 0.06 | ❌ | ✅ | ✅ |  |
| `names × casual` | low | 2.0 | +0.86 | +0.59 | +1.00 | +1.00 | 0.08 | 0.08 | ✅ | ❌ | ✅ |  |
| `names × casual` | low | 3.0 | +0.50 | +0.45 | +1.00 | +1.00 | 0.13 | 0.11 | ✅ | ✅ | ✅ | 🎯 |
| `names × casual` | high | 1.0 | -0.18 | -0.55 | +1.00 | +1.00 | 0.11 | 0.09 | ✅ | ❌ | ✅ |  |
| `names × casual` | high | 2.0 | -0.68 | -0.86 | +1.00 | +1.00 | 0.14 | 0.16 | ✅ | ✅ | ❌ |  |
| `names × casual` | high | 3.0 | -1.05 | -1.18 | +1.00 | +1.00 | 0.24 | 0.29 | ✅ | ✅ | ❌ |  |
| `phones × formal` | low | 1.0 | +0.10 | +0.00 | +0.25 | +0.75 | 0.05 | 0.05 | ✅ | ❌ | ✅ |  |
| `phones × formal` | low | 2.0 | -0.20 | -0.10 | +0.25 | +1.00 | 0.06 | 0.06 | ✅ | ❌ | ✅ |  |
| `phones × formal` | low | 3.0 | -1.00 | -1.20 | +0.25 | +1.00 | 0.18 | 0.19 | ✅ | ✅ | ❌ |  |
| `phones × formal` | high | 1.0 | -0.20 | -0.30 | +0.25 | +0.75 | 0.06 | 0.05 | ✅ | ❌ | ✅ |  |
| `phones × formal` | high | 2.0 | -0.90 | -1.00 | +0.25 | +0.75 | 0.10 | 0.08 | ✅ | ✅ | ✅ | 🎯 |
| `phones × formal` | high | 3.0 | -1.70 | -1.90 | +0.25 | +1.00 | 0.08 | 0.11 | ✅ | ✅ | ✅ | 🎯 |
| `phones × casual` | low | 1.0 | +0.40 | +0.20 | +0.50 | +0.50 | 0.10 | 0.10 | ✅ | ❌ | ✅ |  |
| `phones × casual` | low | 2.0 | +1.00 | +0.90 | +0.50 | +1.00 | 0.06 | 0.07 | ✅ | ✅ | ✅ | 🎯 |
| `phones × casual` | low | 3.0 | +0.60 | +0.60 | +0.50 | +1.00 | 0.12 | 0.12 | ✅ | ✅ | ✅ | 🎯 |
| `phones × casual` | high | 1.0 | -0.10 | +0.00 | +0.50 | +0.50 | 0.07 | 0.06 | ✅ | ❌ | ✅ |  |
| `phones × casual` | high | 2.0 | -0.50 | -0.70 | +0.50 | +0.50 | 0.11 | 0.07 | ✅ | ✅ | ✅ | 🎯 |
| `phones × casual` | high | 3.0 | -1.10 | -1.00 | +0.50 | +0.50 | 0.10 | 0.09 | ✅ | ✅ | ✅ | 🎯 |
