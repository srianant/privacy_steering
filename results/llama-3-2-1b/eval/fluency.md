# Fluency diagnostics — llama-3-2-1b

Records analysed: **20**. Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 186.7 | 140.1 | -46.6 |
| n tokens (per output) | 31.2 | 26.4 | -4.8 |
| avg chars per sentence | 73.9 | 86.6 | +12.7 |
| avg tokens per sentence | 12.5 | 16.4 | +3.9 |
| type-token ratio | 0.709 | 0.849 | +0.141 |
| max 4-gram repetition rate | 0.066 | 0.048 | -0.017 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
