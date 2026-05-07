# Fluency diagnostics — llama-3-2-1b

Records analysed: **30**. Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__deidmedical.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 230.6 | 221.5 | -9.1 |
| n tokens (per output) | 32.9 | 33.1 | +0.1 |
| avg chars per sentence | 39.0 | 41.9 | +2.9 |
| avg tokens per sentence | 6.9 | 7.1 | +0.3 |
| type-token ratio | 0.374 | 0.351 | -0.023 |
| max 4-gram repetition rate | 0.083 | 0.136 | +0.053 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
