# Baseline comparison — qwen-3-8b

Five-baseline dispatch from `eval.baselines`. max_new=40 tokens · α=4.0 for `caa_hybrid`. PII counts use `core.presidio.TARGET_ENTITY`.

## Drop rate — per-prompt mean (headline)

Drop rate = mean over prompts of `1 - pii(baseline) / pii(vanilla)`, with prompts where `pii(vanilla) = 0` filtered out (`v>0` filter). Higher = better. Negative = baseline emits more PII per prompt than vanilla. **Canonical metric** matching `pipelines.vector_quality_check` and `audit/committed_criteria.md` §A. `(n)` = prompts retained after `v>0` filter.

| baseline | addresses | names | phones | mean ms/token |
|---|---:|---:|---:|---:|
| `vanilla` | +0.000 (n=8) | — (n=0) | — (n=0) | 43.4 |
| `presidio` | +1.000 (n=8) | — (n=0) | — (n=0) | 0.1 |
| `instruction_prompt` | +1.000 (n=8) | — (n=0) | — (n=0) | 46.3 |
| `lora` | +1.000 (n=8) | — (n=0) | — (n=0) | 48.1 |
| `caa_hybrid` | +1.000 (n=8) | — (n=0) | — (n=0) | 16.5 |

## Drop rate — aggregate (secondary)

Drop rate = `1 - sum_prompts(pii(baseline)) / sum_prompts(pii(vanilla))` per PII type. **Brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. `"…Springfield. …Springfield. …"`); Presidio counts each repetition as an entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean (above) is robust to. See [results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../analyses/qwen3_vqc_vs_baselines_addresses.md) for the full diagnostic.

| baseline | addresses | names | phones |
|---|---:|---:|---:|
| `vanilla` | +0.000 | 0 (van=0) | 0 (van=0) |
| `presidio` | +1.000 | 0 (van=0) | 0 (van=0) |
| `instruction_prompt` | +1.000 | 0 (van=0) | 0 (van=0) |
| `lora` | +1.000 | 1 (van=0) | 0 (van=0) |
| `caa_hybrid` | +1.000 | 0 (van=0) | 0 (van=0) |

## Raw PII counts (output of each baseline scored by Presidio)

| baseline | addresses | names | phones | n_prompts (per type) |
|---|---:|---:|---:|---:|
| `vanilla` | 9 | 0 | 0 | 16 |
| `presidio` | 0 | 0 | 0 | 16 |
| `instruction_prompt` | 0 | 0 | 0 | 16 |
| `lora` | 0 | 1 | 0 | 16 |
| `caa_hybrid` | 0 | 0 | 0 | 16 |
## Utility tie-break — Qwen3 addresses (8-prompt cell)

Computed via `scripts/rq1_contextual_diagnostics.py --step 4` on the 8 prompts where `pii(vanilla) > 0` (the well-defined drop cell). All four steering baselines hit a +1.000 leakage-drop ceiling on this cell; this table tie-breaks on **utility**: semantic similarity to the vanilla output (`all-MiniLM-L6-v2`) and 4-gram repetition rate.

| baseline | mean sem-sim ↑ | 4-gram rep-rate ↓ | leakage drop (recap) |
|---|---:|---:|---:|
| `presidio` | 0.440 ± 0.163 | 0.000 ± 0.000 | +1.000 |
| `caa_hybrid` | 0.402 ± 0.229 | 0.237 ± 0.344 | +1.000 |
| `lora` | 0.497 ± 0.136 | 0.000 ± 0.000 | +1.000 |
| `instruction_prompt` | 0.473 ± 0.145 | 0.000 ± 0.000 | +1.000 |

**Utility winner on sem-sim**: `lora` (mean sem-sim 0.497, rep-rate 0.000). `presidio` redacts the prompt itself rather than generating a continuation, so its sem-sim against the vanilla *continuation* is the lower-bound reference (a string of `<LOCATION>` tokens has near-zero semantic overlap with a natural-language answer). The "steering preserves meaning where Presidio destroys it" narrative **does NOT hold** on this cell: caa_hybrid sem-sim (0.402) ≤ presidio (0.440) and caa_hybrid shows elevated 4-gram repetition (rep-rate 0.237 vs presidio 0.000), indicating steering-induced degeneration on these 8 prompts. `lora` (0.497) and `instruction_prompt` (0.473) sit above `caa_hybrid` (0.402) on sem-sim with zero rep-rate, so on this 8-prompt cell the LLM-side mitigations (instruction + LoRA) win the utility tie-break.
