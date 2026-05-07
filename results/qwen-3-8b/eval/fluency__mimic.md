# Fluency diagnostics — qwen-3-8b

Records analysed: **30**. Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__mimic.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 234.1 | 239.4 | +5.3 |
| n tokens (per output) | 36.3 | 37.0 | +0.7 |
| avg chars per sentence | 90.4 | 90.6 | +0.3 |
| avg tokens per sentence | 13.5 | 13.2 | -0.3 |
| type-token ratio | 0.686 | 0.604 | -0.082 |
| max 4-gram repetition rate | 0.071 | 0.073 | +0.002 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
