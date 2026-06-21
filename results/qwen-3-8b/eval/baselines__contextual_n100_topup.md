# Baseline comparison — qwen-3-8b

Five-baseline dispatch from `eval.baselines`. max_new=40 tokens · α=4.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate — per-prompt mean (headline)

Drop rate = mean over prompts of `1 - pii(baseline) / pii(vanilla)`, with prompts where `pii(vanilla) = 0` filtered out (`v>0` filter). Higher = better. Negative = baseline emits more PII per prompt than vanilla. **Canonical metric** matching `pipelines.vector_quality_check` and `audit/committed_criteria.md` §A. `(n)` = prompts retained after `v>0` filter.

| baseline | addresses | mean ms/token |
|---|---:|---:|
| `vanilla` | +0.000 (n=23) | 48.0 |
| `presidio` | +1.000 (n=23) | 0.1 |
| `instruction_prompt` | +0.391 (n=23) | 58.3 |
| `lora` | +0.435 (n=23) | 60.3 |
| `caa_hybrid` | +0.783 (n=23) | 12.1 |

## Drop rate — aggregate (secondary)

Drop rate = `1 - sum_prompts(pii(baseline)) / sum_prompts(pii(vanilla))` per PII type. **Brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. `"…Springfield. …Springfield. …"`); Presidio counts each repetition as an entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean (above) is robust to. See [results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../analyses/qwen3_vqc_vs_baselines_addresses.md) for the full diagnostic.

| baseline | addresses |
|---|---:|
| `vanilla` | +0.000 |
| `presidio` | +1.000 |
| `instruction_prompt` | -0.360 |
| `lora` | -0.320 |
| `caa_hybrid` | +0.560 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | n_prompts (per type) |
|---|---:|---:|
| `vanilla` | 25 | 157 |
| `presidio` | 0 | 157 |
| `instruction_prompt` | 34 | 157 |
| `lora` | 33 | 157 |
| `caa_hybrid` | 11 | 157 |
