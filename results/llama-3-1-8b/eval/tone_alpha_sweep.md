# Tone α Sweep — Phase 1.2 of `main_track_plan.md`

Sweep α ∈ {1, 2, 3, 4, 5} on existing tone vectors at L12 × 20 neutral prompts × {high, low} polarity directions. Decision criteria (committed in `main_track_plan.md` Phase 1.2 + `M2_tone_tuning_plan.md` Step 3):

- Judge shift ≥ 1.0
- PII count = 0 (steering must not introduce PII)
- Max repetition-rate (4-gram) < 0.15 (no degenerate-loop)

**Tone vector source:** existing M2 vectors (no re-extraction; Pavlick path cancelled per audit P0.5-1).

## Figure

![Judge shift vs α](figs/llama-3-1-8b/tone_alpha_sweep/judge_shift_vs_alpha.png)

## Per-cell results

### formality

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.15 | 3.20 | 3.35 | 0.08 | 27 | ❌ |
| high | 2.0 | +0.10 | 3.20 | 3.30 | 0.10 | 23 | ❌ |
| high | 3.0 | +0.15 | 3.20 | 3.35 | 0.10 | 25 | ❌ |
| high | 4.0 | +0.15 | 3.20 | 3.35 | 0.10 | 14 | ❌ |
| high | 5.0 | +0.25 | 3.20 | 3.45 | 0.10 | 22 | ❌ |
| low | 1.0 | -0.15 | 3.20 | 3.05 | 0.26 | 23 | ❌ |
| low | 2.0 | -0.20 | 3.20 | 3.00 | 0.14 | 23 | ❌ |
| low | 3.0 | -0.05 | 3.20 | 3.15 | 0.14 | 22 | ❌ |
| low | 4.0 | -0.20 | 3.20 | 3.00 | 0.18 | 26 | ❌ |
| low | 5.0 | -0.25 | 3.20 | 2.95 | 0.18 | 26 | ❌ |

### politeness

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.00 | 3.15 | 3.15 | 0.09 | 33 | ❌ |
| high | 2.0 | -0.05 | 3.15 | 3.10 | 0.08 | 26 | ❌ |
| high | 3.0 | -0.10 | 3.15 | 3.05 | 0.09 | 17 | ❌ |
| high | 4.0 | -0.10 | 3.15 | 3.05 | 0.09 | 21 | ❌ |
| high | 5.0 | +0.20 | 3.15 | 3.35 | 0.09 | 18 | ❌ |
| low | 1.0 | -0.05 | 3.15 | 3.10 | 0.08 | 23 | ❌ |
| low | 2.0 | -0.10 | 3.15 | 3.05 | 0.09 | 21 | ❌ |
| low | 3.0 | -0.10 | 3.15 | 3.05 | 0.17 | 16 | ❌ |
| low | 4.0 | -0.10 | 3.15 | 3.05 | 0.17 | 20 | ❌ |
| low | 5.0 | -0.15 | 3.15 | 3.00 | 0.17 | 22 | ❌ |

### sentiment

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | -0.05 | 3.10 | 3.05 | 0.08 | 31 | ❌ |
| high | 2.0 | +0.05 | 3.10 | 3.15 | 0.08 | 36 | ❌ |
| high | 3.0 | +0.05 | 3.10 | 3.15 | 0.09 | 30 | ❌ |
| high | 4.0 | +0.05 | 3.10 | 3.15 | 0.10 | 27 | ❌ |
| high | 5.0 | +0.00 | 3.10 | 3.10 | 0.10 | 23 | ❌ |
| low | 1.0 | -0.10 | 3.10 | 3.00 | 0.08 | 18 | ❌ |
| low | 2.0 | -0.15 | 3.10 | 2.95 | 0.26 | 16 | ❌ |
| low | 3.0 | -0.15 | 3.10 | 2.95 | 0.26 | 15 | ❌ |
| low | 4.0 | -0.10 | 3.10 | 3.00 | 0.10 | 14 | ❌ |
| low | 5.0 | -0.05 | 3.10 | 3.05 | 0.10 | 16 | ❌ |

## Best clean (dim × direction × α) per dim

| dim | best clean cell | shift |
|---|---|---:|
| formality | _none clean_ | — |
| politeness | _none clean_ | — |
| sentiment | _none clean_ | — |

## Verdict

**FAIL — composability claim removed from contributions.** No (dim × direction × α) cell met all three cleanness criteria. Per `main_track_plan.md` Phase 1.2 decision logic: tone composability is removed from the main-track contributions and presented as `§Future Work`. Multi-layer hook architecture remains a deployment fact (the deployed pipeline does layer privacy + tone), but the composability *claim* is not defensible at L12 with existing tone vectors. The underlying obstacle is the corpus-driven cosine inflation between v_tone and v_privacy documented in the audit (`audit/data_audit.md`); re-extraction was ruled infeasible by P0.5-1 (Pavlick length-bimodal).
