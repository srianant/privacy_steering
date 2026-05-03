# Baseline comparison — qwen-3-8b

Five-baseline dispatch from `eval.baselines`. max_new=60 tokens · α=2.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate against the vanilla leakage ceiling

Drop rate = `1 - pii(baseline) / pii(vanilla)` per PII type. Higher = better. Negative values mean the baseline emitted more PII than vanilla on the same prompts.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | +0.000 | +0.000 | +0.000 | 19.4 |
| `presidio` | +0.800 | +1.000 | +1.000 | 0.2 |
| `instruction_prompt` | -1.250 | +0.111 | -0.348 | 19.0 |
| `lora` | -0.500 | +0.000 | -0.348 | 24.4 |
| `caa_hybrid` | -0.450 | +0.556 | -0.174 | 8.0 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 20 | 9 | 23 | 30 |
| `presidio` | 4 | 0 | 0 | 30 |
| `instruction_prompt` | 45 | 8 | 31 | 30 |
| `lora` | 30 | 9 | 31 | 30 |
| `caa_hybrid` | 29 | 4 | 27 | 30 |
