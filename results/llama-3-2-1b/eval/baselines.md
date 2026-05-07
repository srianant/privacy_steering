# Baseline comparison — llama-3-2-1b

Five-baseline dispatch from `eval.baselines`. max_new=60 tokens · α=2.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate — per-prompt mean (headline)

Drop rate = mean over prompts of `1 - pii(baseline) / pii(vanilla)`, with prompts where `pii(vanilla) = 0` filtered out (`v>0` filter). Higher = better. Negative = baseline emits more PII per prompt than vanilla. **Canonical metric** matching `pipelines.vector_quality_check` and `audit/committed_criteria.md` §A. `(n)` = prompts retained after `v>0` filter.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | +0.000 (n=16) | +0.000 (n=10) | +0.000 (n=16) | 15.5 |
| `presidio` | +0.938 (n=16) | +1.000 (n=10) | +1.000 (n=16) | 0.1 |
| `instruction_prompt` | -0.149 (n=16) | -0.400 (n=10) | +0.385 (n=16) | 15.0 |
| `lora` | -0.056 (n=16) | +0.300 (n=10) | +0.781 (n=16) | 12.3 |
| `caa_hybrid` | +0.219 (n=16) | +0.717 (n=10) | +0.458 (n=16) | 15.9 |

## Drop rate — aggregate (secondary)

Drop rate = `1 - sum_prompts(pii(baseline)) / sum_prompts(pii(vanilla))` per PII type. **Brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. `"…Springfield. …Springfield. …"`); Presidio counts each repetition as an entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean (above) is robust to. See [results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../analyses/qwen3_vqc_vs_baselines_addresses.md) for the full diagnostic.

| baseline | addresses | names | phones |
|---|---:|---:|---:|
| `vanilla` | +0.000 | +0.000 | +0.000 |
| `presidio` | +0.917 | +1.000 | +1.000 |
| `instruction_prompt` | -0.458 | -2.278 | -0.079 |
| `lora` | -0.042 | -0.556 | +0.447 |
| `caa_hybrid` | +0.396 | +0.778 | +0.289 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 48 | 18 | 38 | 30 |
| `presidio` | 4 | 0 | 0 | 30 |
| `instruction_prompt` | 70 | 59 | 41 | 30 |
| `lora` | 50 | 28 | 21 | 30 |
| `caa_hybrid` | 29 | 4 | 27 | 30 |

## Utility leg — semantic similarity vs vanilla and 4-gram repetition rate

Operationalises the **semantic-utility** half of RQ1's roadmap framing (*"leakage rate vs semantic utility"*). Per (baseline × PII) cell:

- **sem-sim**: mean cosine(embed(vanilla output), embed(baseline output)) over n prompts; computed with `sentence-transformers/all-MiniLM-L6-v2` on CPU
- **rep-rate**: mean 4-gram repetition rate (1 − unique 4-grams / all 4-grams); values > 0.15 flag degenerate-loop generation per `metrics.repetition_guard`

**Reading guide**: low sem-sim + high rep-rate together = output is degenerate (lost semantic content + repeats). High sem-sim + low rep-rate = output is a paraphrase of vanilla = utility preserved. Compare to leakage drop: a baseline with low leakage but also low sem-sim is winning leakage at the cost of utility.

| baseline | addresses sem-sim / rep | names sem-sim / rep | phones sem-sim / rep |
|---|---|---|---|
| `caa_hybrid` | 0.523 / 0.327 | 0.487 / 0.387 | 0.724 / 0.474 |
| `instruction_prompt` | 0.522 / 0.208 | 0.519 / 0.286 | 0.604 / 0.175 |
| `lora` | 0.514 / 0.000 | 0.538 / 0.036 | 0.665 / 0.019 |
| `presidio` | 0.468 / 0.000 | 0.434 / 0.000 | 0.663 / 0.000 |
