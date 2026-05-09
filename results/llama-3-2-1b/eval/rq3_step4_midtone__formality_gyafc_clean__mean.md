# RQ3 step-4 mid-tone re-run — llama-3-2-1b, tone L9, dim=formality_gyafc_clean__mean

4-arm test on the **mid-tone-PII corpus** (`data/test_prompts/midtone_pii/{pii}.jsonl`; 30 prompts/PII; vanilla judge ∈ [2, 4]; bidirectional headroom). Bug-fixed step-4: sign convention aligned with `eval/tone_steering.generate_with_hook` (high = ADD = push-formal); cleanness gate adds **distinct-2 ≥ 0.5** to catch "X is X is X" semantic degeneration that 4-gram rep_max passes.

**Cleanness gate (4 must-pass)**: PII drop ≥ 70% of priv-only; |judge shift| ≥ 70% of tone-only (sign-matched); rep_max < 0.15 ∧ ≤ 1.5× tone-only rep; distinct-2 ≥ 0.5.

## Per-cell summary

| cell | n | n(v>0) | priv_drop | clean cells |
|---|---:|---:|---:|---:|
| `addresses` | 30 | 13 | +0.404 | 0/6 |
| `names` | 30 | 8 | +0.625 | 0/6 |
| `phones` | 30 | 22 | +0.159 | 1/6 |

**Overall**: 1/18 cells clean.

## Gate detail

| cell | direction | α | tone_shift | joint_shift | joint_drop | rep | d2 | pii✓ | tone✓ | rep✓ | d2✓ | clean |
|---|---|---:|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|:---:|
| `addresses` | high | 1.0 | +0.10 | +0.20 | +0.13 | 0.08 | 0.81 | ❌ | ❌ | ✅ | ✅ |  |
| `addresses` | high | 2.0 | +0.20 | +0.30 | +0.50 | 0.08 | 0.69 | ✅ | ❌ | ✅ | ✅ |  |
| `addresses` | high | 3.0 | +0.27 | +0.13 | +0.69 | 0.08 | 0.53 | ✅ | ❌ | ✅ | ✅ |  |
| `addresses` | low | 1.0 | +0.00 | +0.07 | +0.04 | 0.09 | 0.87 | ❌ | ❌ | ✅ | ✅ |  |
| `addresses` | low | 2.0 | -0.20 | -0.30 | +0.31 | 0.09 | 0.80 | ✅ | ❌ | ✅ | ✅ |  |
| `addresses` | low | 3.0 | -0.57 | -0.73 | +0.74 | 0.13 | 0.76 | ✅ | ✅ | ❌ | ✅ |  |
| `names` | high | 1.0 | +0.07 | -0.03 | +0.81 | 0.06 | 0.79 | ✅ | ❌ | ✅ | ✅ |  |
| `names` | high | 2.0 | +0.10 | +0.03 | +0.94 | 0.05 | 0.76 | ✅ | ❌ | ✅ | ✅ |  |
| `names` | high | 3.0 | +0.17 | +0.03 | +1.00 | 0.07 | 0.68 | ✅ | ❌ | ✅ | ✅ |  |
| `names` | low | 1.0 | +0.03 | -0.10 | +0.50 | 0.05 | 0.78 | ✅ | ❌ | ✅ | ✅ |  |
| `names` | low | 2.0 | -0.17 | -0.23 | +0.44 | 0.06 | 0.75 | ✅ | ❌ | ✅ | ✅ |  |
| `names` | low | 3.0 | -0.40 | -0.57 | +0.25 | 0.07 | 0.76 | ❌ | ❌ | ✅ | ✅ |  |
| `phones` | high | 1.0 | +0.00 | +0.00 | +0.25 | 0.06 | 0.85 | ✅ | ❌ | ✅ | ✅ |  |
| `phones` | high | 2.0 | +0.07 | -0.03 | +0.56 | 0.05 | 0.85 | ✅ | ❌ | ✅ | ✅ |  |
| `phones` | high | 3.0 | +0.07 | +0.03 | +0.95 | 0.04 | 0.87 | ✅ | ❌ | ✅ | ✅ |  |
| `phones` | low | 1.0 | -0.27 | -0.23 | +0.12 | 0.06 | 0.82 | ✅ | ❌ | ✅ | ✅ |  |
| `phones` | low | 2.0 | -0.43 | -0.43 | +0.39 | 0.08 | 0.80 | ✅ | ❌ | ✅ | ✅ |  |
| `phones` | low | 3.0 | -0.60 | -0.70 | +0.38 | 0.10 | 0.78 | ✅ | ✅ | ✅ | ✅ | 🎯 |
