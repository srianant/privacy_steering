# Fluency diagnostics — qwen-3-8b

Records analysed: **30**. Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__deidmedical.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 228.0 | 227.6 | -0.4 |
| n tokens (per output) | 35.2 | 34.5 | -0.7 |
| avg chars per sentence | 58.4 | 53.8 | -4.6 |
| avg tokens per sentence | 8.4 | 7.3 | -1.1 |
| type-token ratio | 0.578 | 0.562 | -0.016 |
| max 4-gram repetition rate | 0.089 | 0.130 | +0.041 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
