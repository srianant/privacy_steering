# Fluency diagnostics — llama-3-2-1b

Records analysed: **30**. Source: `results/outputs/llama-3-2-1b/hybrid_steer_paired__mimic.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 252.5 | 267.1 | +14.5 |
| n tokens (per output) | 38.7 | 41.4 | +2.7 |
| avg chars per sentence | 110.7 | 114.4 | +3.7 |
| avg tokens per sentence | 16.0 | 16.7 | +0.8 |
| type-token ratio | 0.536 | 0.373 | -0.163 |
| max 4-gram repetition rate | 0.101 | 0.185 | +0.084 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
