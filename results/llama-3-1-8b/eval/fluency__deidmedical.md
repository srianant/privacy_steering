# Fluency diagnostics — llama-3-1-8b

Records analysed: **30**. Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__deidmedical.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 234.2 | 199.3 | -35.0 |
| n tokens (per output) | 40.6 | 35.8 | -4.8 |
| avg chars per sentence | 50.9 | 80.8 | +29.9 |
| avg tokens per sentence | 9.2 | 15.6 | +6.5 |
| type-token ratio | 0.501 | 0.263 | -0.238 |
| max 4-gram repetition rate | 0.086 | 0.461 | +0.375 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
