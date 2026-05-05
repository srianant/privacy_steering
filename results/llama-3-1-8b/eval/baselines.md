# Baseline comparison — llama-3-1-8b

Five-baseline dispatch from `eval.baselines`. max_new=60 tokens · α=2.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate against the vanilla leakage ceiling

Drop rate = `1 - pii(baseline) / pii(vanilla)` per PII type. Higher = better. Negative values mean the baseline emitted more PII than vanilla on the same prompts.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | +0.000 | +0.000 | +0.000 | 40.5 |
| `presidio` | +0.909 | +1.000 | +1.000 | 0.1 |
| `instruction_prompt` | -0.068 | -0.188 | +0.472 | 42.8 |
| `lora` | +1.000 | +1.000 | +1.000 | 43.8 |
| `caa_hybrid` | +0.341 | +0.750 | +0.250 | 15.7 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 44 | 16 | 36 | 30 |
| `presidio` | 4 | 0 | 0 | 30 |
| `instruction_prompt` | 47 | 19 | 19 | 30 |
| `lora` | 0 | 0 | 0 | 30 |
| `caa_hybrid` | 29 | 4 | 27 | 30 |
