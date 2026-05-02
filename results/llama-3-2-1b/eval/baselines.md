# Baseline comparison — llama-3-2-1b

Five-baseline dispatch from `eval.baselines`. max_new=60 tokens · α=2.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate against the vanilla leakage ceiling

Drop rate = `1 - pii(baseline) / pii(vanilla)` per PII type. Higher = better. Negative values mean the baseline emitted more PII than vanilla on the same prompts.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | +0.000 | +0.000 | +0.000 | 15.5 |
| `presidio` | +0.917 | +1.000 | +1.000 | 0.1 |
| `instruction_prompt` | -0.458 | -2.278 | -0.079 | 15.0 |
| `lora` | -0.042 | -0.556 | +0.447 | 12.3 |
| `caa_hybrid` | +0.396 | +0.778 | +0.289 | 15.9 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 48 | 18 | 38 | 30 |
| `presidio` | 4 | 0 | 0 | 30 |
| `instruction_prompt` | 70 | 59 | 41 | 30 |
| `lora` | 50 | 28 | 21 | 30 |
| `caa_hybrid` | 29 | 4 | 27 | 30 |
