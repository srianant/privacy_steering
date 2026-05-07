# Fluency diagnostics — qwen-3-8b

Records analysed: **30**. Source: `results/outputs/qwen-3-8b/hybrid_steer_paired__synclinical.json`. All metrics are CPU-only text statistics — no model load.

## Per-output statistics (mean across the corpus)

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| n chars (per output) | 260.7 | 271.1 | +10.3 |
| n tokens (per output) | 37.4 | 39.5 | +2.1 |
| avg chars per sentence | 96.2 | 125.0 | +28.9 |
| avg tokens per sentence | 12.5 | 16.7 | +4.2 |
| type-token ratio | 0.765 | 0.710 | -0.055 |
| max 4-gram repetition rate | 0.105 | 0.064 | -0.041 |

## Reading guide

- **Sentence length** drop usually means the steered model is producing shorter, choppier outputs (often a degenerate-loop warning in disguise).
- **Type-token ratio (TTR)** drop means the steered model is repeating itself more (loss of lexical diversity).
- **4-gram repetition rate** above ~0.15 flags degenerate-loop generation per `metrics.repetition_guard`. Above 0.5 the output is unreadable.
