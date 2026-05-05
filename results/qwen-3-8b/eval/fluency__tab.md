# Fluency diagnostics — qwen-3-8b

Records analysed: **20**. Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__tab.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 173.5 | 177.1 | +3.6 |
| n tokens (per output) | 29.4 | 29.7 | +0.3 |
| avg chars per sentence | 69.4 | 80.6 | +11.2 |
| avg tokens per sentence | 11.8 | 13.6 | +1.7 |
| type-token ratio | 0.776 | 0.762 | -0.015 |
| max 4-gram repetition rate | 0.041 | 0.039 | -0.002 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
