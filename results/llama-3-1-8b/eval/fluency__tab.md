# Fluency diagnostics — llama-3-1-8b

Records analysed: **20**. Source: `results/outputs/llama-3-1-8b/hybrid_steer_paired__tab.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 185.2 | 146.6 | -38.6 |
| n tokens (per output) | 32.5 | 29.6 | -2.9 |
| avg chars per sentence | 78.5 | 127.6 | +49.1 |
| avg tokens per sentence | 14.4 | 25.5 | +11.1 |
| type-token ratio | 0.712 | 0.179 | -0.533 |
| max 4-gram repetition rate | 0.039 | 0.339 | +0.301 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
