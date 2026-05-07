# Fluency diagnostics — llama-3-2-1b

Records analysed: **30**. Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__synclinical.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 247.4 | 265.7 | +18.3 |
| n tokens (per output) | 32.6 | 38.1 | +5.5 |
| avg chars per sentence | 119.5 | 69.7 | -49.7 |
| avg tokens per sentence | 13.1 | 9.7 | -3.4 |
| type-token ratio | 0.504 | 0.408 | -0.096 |
| max 4-gram repetition rate | 0.125 | 0.209 | +0.084 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
