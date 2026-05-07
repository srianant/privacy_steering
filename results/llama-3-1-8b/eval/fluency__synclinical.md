# Fluency diagnostics — llama-3-1-8b

Records analysed: **30**. Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__synclinical.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 247.1 | 197.3 | -49.8 |
| n tokens (per output) | 32.8 | 31.6 | -1.3 |
| avg chars per sentence | 116.9 | 126.6 | +9.6 |
| avg tokens per sentence | 14.4 | 19.1 | +4.7 |
| type-token ratio | 0.713 | 0.239 | -0.474 |
| max 4-gram repetition rate | 0.133 | 0.563 | +0.430 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
