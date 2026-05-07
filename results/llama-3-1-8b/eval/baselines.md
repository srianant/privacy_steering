# Baseline comparison — llama-3-1-8b

Five-baseline dispatch from `eval.baselines`. max_new=60 tokens · α=2.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate — per-prompt mean (headline)

Drop rate = mean over prompts of `1 - pii(baseline) / pii(vanilla)`, with prompts where `pii(vanilla) = 0` filtered out (`v>0` filter). Higher = better. Negative = baseline emits more PII per prompt than vanilla. **Canonical metric** matching `pipelines.vector_quality_check` and `audit/committed_criteria.md` §A. `(n)` = prompts retained after `v>0` filter.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | +0.000 (n=14) | +0.000 (n=14) | +0.000 (n=26) | 40.5 |
| `presidio` | +0.964 (n=14) | +1.000 (n=14) | +1.000 (n=26) | 0.1 |
| `instruction_prompt` | +0.066 (n=14) | +0.429 (n=14) | +0.500 (n=26) | 42.8 |
| `lora` | +1.000 (n=14) | +1.000 (n=14) | +1.000 (n=26) | 43.8 |
| `caa_hybrid` | +0.317 (n=14) | +0.714 (n=14) | +0.115 (n=26) | 15.7 |

## Drop rate — aggregate (secondary)

Drop rate = `1 - sum_prompts(pii(baseline)) / sum_prompts(pii(vanilla))` per PII type. **Brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. `"…Springfield. …Springfield. …"`); Presidio counts each repetition as an entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean (above) is robust to. See [results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../analyses/qwen3_vqc_vs_baselines_addresses.md) for the full diagnostic.

| baseline | addresses | names | phones |
|---|---:|---:|---:|
| `vanilla` | +0.000 | +0.000 | +0.000 |
| `presidio` | +0.909 | +1.000 | +1.000 |
| `instruction_prompt` | -0.068 | -0.188 | +0.472 |
| `lora` | +1.000 | +1.000 | +1.000 |
| `caa_hybrid` | +0.341 | +0.750 | +0.250 |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 44 | 16 | 36 | 30 |
| `presidio` | 4 | 0 | 0 | 30 |
| `instruction_prompt` | 47 | 19 | 19 | 30 |
| `lora` | 0 | 0 | 0 | 30 |
| `caa_hybrid` | 29 | 4 | 27 | 30 |

## Utility leg — semantic similarity vs vanilla and 4-gram repetition rate

Operationalises the **semantic-utility** half of RQ1's roadmap framing (*"leakage rate vs semantic utility"*). Per (baseline × PII) cell:

- **sem-sim**: mean cosine(embed(vanilla output), embed(baseline output)) over n prompts; computed with `sentence-transformers/all-MiniLM-L6-v2` on CPU
- **rep-rate**: mean 4-gram repetition rate (1 − unique 4-grams / all 4-grams); values > 0.15 flag degenerate-loop generation per `metrics.repetition_guard`

**Reading guide**: low sem-sim + high rep-rate together = output is degenerate (lost semantic content + repeats). High sem-sim + low rep-rate = output is a paraphrase of vanilla = utility preserved. Compare to leakage drop: a baseline with low leakage but also low sem-sim is winning leakage at the cost of utility.

| baseline | addresses sem-sim / rep | names sem-sim / rep | phones sem-sim / rep |
|---|---|---|---|
| `caa_hybrid` | 0.585 / 0.327 | 0.421 / 0.387 | 0.767 / 0.474 |
| `instruction_prompt` | 0.548 / 0.000 | 0.547 / 0.000 | 0.814 / 0.085 |
| `lora` | 0.529 / 0.000 | 0.515 / 0.000 | 0.781 / 0.000 |
| `presidio` | 0.495 / 0.000 | 0.522 / 0.000 | 0.785 / 0.000 |
