# Fluency diagnostics — llama-3-2-1b

Records analysed: **20**. Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__tab.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 175.1 | 194.4 | +19.3 |
| n tokens (per output) | 30.7 | 33.2 | +2.6 |
| avg chars per sentence | 69.0 | 85.4 | +16.4 |
| avg tokens per sentence | 12.4 | 14.7 | +2.4 |
| type-token ratio | 0.729 | 0.712 | -0.018 |
| max 4-gram repetition rate | 0.052 | 0.047 | -0.005 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
