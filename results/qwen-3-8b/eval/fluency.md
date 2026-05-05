# Fluency diagnostics — qwen-3-8b

Records analysed: **20**. Source: `results/outputs/qwen-3-8b/hybrid_steer_paired.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 127.8 | 151.7 | +23.9 |
| n tokens (per output) | 22.7 | 25.6 | +2.9 |
| avg chars per sentence | 55.3 | 64.8 | +9.5 |
| avg tokens per sentence | 10.1 | 11.2 | +1.1 |
| type-token ratio | 0.858 | 0.833 | -0.025 |
| max 4-gram repetition rate | 0.057 | 0.052 | -0.005 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
