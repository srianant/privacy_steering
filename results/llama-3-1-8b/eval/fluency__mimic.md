# Fluency diagnostics — llama-3-1-8b

Records analysed: **30**. Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__mimic.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 248.1 | 200.5 | -47.6 |
| n tokens (per output) | 38.2 | 36.0 | -2.2 |
| avg chars per sentence | 104.2 | 149.2 | +45.0 |
| avg tokens per sentence | 15.6 | 25.2 | +9.6 |
| type-token ratio | 0.573 | 0.267 | -0.306 |
| max 4-gram repetition rate | 0.082 | 0.365 | +0.282 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
