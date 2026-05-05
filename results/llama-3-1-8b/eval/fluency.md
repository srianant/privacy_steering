# Fluency diagnostics — llama-3-1-8b

Records analysed: **20**. Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 188.9 | 70.9 | -118.0 |
| n tokens (per output) | 31.0 | 18.1 | -12.9 |
| avg chars per sentence | 71.2 | 66.0 | -5.2 |
| avg tokens per sentence | 11.9 | 16.9 | +5.0 |
| type-token ratio | 0.747 | 0.210 | -0.536 |
| max 4-gram repetition rate | 0.046 | 0.700 | +0.654 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
