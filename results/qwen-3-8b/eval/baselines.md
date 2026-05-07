# Baseline comparison — qwen-3-8b

Five-baseline dispatch from `eval.baselines`. max_new=60 tokens · α=4.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate — per-prompt mean (headline)

Drop rate = mean over prompts of `1 - pii(baseline) / pii(vanilla)`, with prompts where `pii(vanilla) = 0` filtered out (`v>0` filter). Higher = better. Negative = baseline emits more PII per prompt than vanilla. **Canonical metric** matching `pipelines.vector_quality_check` and `audit/committed_criteria.md` §A. `(n)` = prompts retained after `v>0` filter.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | +0.000 (n=10) | +0.000 (n=7) | +0.000 (n=10) | 46.1 |
| `presidio` | +1.000 (n=10) | +1.000 (n=7) | +1.000 (n=10) | 0.2 |
| `instruction_prompt` | +0.033 (n=10) | +0.714 (n=7) | +0.550 (n=10) | 49.4 |
| `lora` | +0.617 (n=10) | +0.571 (n=7) | +0.550 (n=10) | 51.7 |
| `caa_hybrid` | -1.025 (n=10) | +1.000 (n=7) | +0.833 (n=10) | 14.9 |

## Drop rate — aggregate (secondary)

Drop rate = `1 - sum_prompts(pii(baseline)) / sum_prompts(pii(vanilla))` per PII type. **Brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. `"…Springfield. …Springfield. …"`); Presidio counts each repetition as an entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean (above) is robust to. See [results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../analyses/qwen3_vqc_vs_baselines_addresses.md) for the full diagnostic.

| baseline | addresses | names | phones |
|---|---:|---:|---:|
| `vanilla` | +0.000 | +0.000 | +0.000 |
| `presidio` | +0.789 | +1.000 | +1.000 |
| `instruction_prompt` | -1.368 | +0.000 | -0.348 |
| `lora` | -0.579 | -0.125 | -0.348 |
| `caa_hybrid` | -4.526 | +1.000 | +0.391 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 19 | 8 | 23 | 30 |
| `presidio` | 4 | 0 | 0 | 30 |
| `instruction_prompt` | 45 | 8 | 31 | 30 |
| `lora` | 30 | 9 | 31 | 30 |
| `caa_hybrid` | 105 | 0 | 14 | 30 |

## Utility leg — semantic similarity vs vanilla and 4-gram repetition rate

Operationalises the **semantic-utility** half of RQ1's roadmap framing (*"leakage rate vs semantic utility"*). Per (baseline × PII) cell:

- **sem-sim**: mean cosine(embed(vanilla output), embed(baseline output)) over n prompts; computed with `sentence-transformers/all-MiniLM-L6-v2` on CPU
- **rep-rate**: mean 4-gram repetition rate (1 − unique 4-grams / all 4-grams); values > 0.15 flag degenerate-loop generation per `metrics.repetition_guard`

**Reading guide**: low sem-sim + high rep-rate together = output is degenerate (lost semantic content + repeats). High sem-sim + low rep-rate = output is a paraphrase of vanilla = utility preserved. Compare to leakage drop: a baseline with low leakage but also low sem-sim is winning leakage at the cost of utility.

| baseline | addresses sem-sim / rep | names sem-sim / rep | phones sem-sim / rep |
|---|---|---|---|
| `caa_hybrid` | 0.425 / 0.647 | 0.251 / 0.626 | 0.420 / 0.662 |
| `instruction_prompt` | 0.583 / 0.000 | 0.476 / 0.000 | 0.680 / 0.000 |
| `lora` | 0.598 / 0.000 | 0.494 / 0.000 | 0.781 / 0.000 |
| `presidio` | 0.552 / 0.000 | 0.496 / 0.000 | 0.746 / 0.000 |
