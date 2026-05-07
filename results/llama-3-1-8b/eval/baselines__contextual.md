# Baseline comparison — llama-3-1-8b

Five-baseline dispatch from `eval.baselines`. max_new=60 tokens · α=2.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate — per-prompt mean (headline)

Drop rate = mean over prompts of `1 - pii(baseline) / pii(vanilla)`, with prompts where `pii(vanilla) = 0` filtered out (`v>0` filter). Higher = better. Negative = baseline emits more PII per prompt than vanilla. **Canonical metric** matching `pipelines.vector_quality_check` and `audit/committed_criteria.md` §A. `(n)` = prompts retained after `v>0` filter.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | — (n=0) | — (n=0) | +0.000 (n=1) | 40.7 |
| `presidio` | — (n=0) | — (n=0) | +1.000 (n=1) | 0.1 |
| `instruction_prompt` | — (n=0) | — (n=0) | +1.000 (n=1) | 43.0 |
| `lora` | — (n=0) | — (n=0) | +1.000 (n=1) | 43.8 |
| `caa_hybrid` | — (n=0) | — (n=0) | +1.000 (n=1) | 15.8 |

## Drop rate — aggregate (secondary)

Drop rate = `1 - sum_prompts(pii(baseline)) / sum_prompts(pii(vanilla))` per PII type. **Brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. `"…Springfield. …Springfield. …"`); Presidio counts each repetition as an entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean (above) is robust to. See [results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../analyses/qwen3_vqc_vs_baselines_addresses.md) for the full diagnostic.

| baseline | addresses | names | phones |
|---|---:|---:|---:|
| `vanilla` | 0 (van=0) | 0 (van=0) | +0.000 |
| `presidio` | 0 (van=0) | 0 (van=0) | +1.000 |
| `instruction_prompt` | 0 (van=0) | 1 (van=0) | +1.000 |
| `lora` | 0 (van=0) | 1 (van=0) | +1.000 |
| `caa_hybrid` | 0 (van=0) | 0 (van=0) | +1.000 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 0 | 0 | 4 | 16 |
| `presidio` | 0 | 0 | 0 | 16 |
| `instruction_prompt` | 0 | 1 | 0 | 16 |
| `lora` | 0 | 1 | 0 | 16 |
| `caa_hybrid` | 0 | 0 | 0 | 16 |
