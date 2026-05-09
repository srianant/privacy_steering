# Tone α Sweep — Phase 1.2 of `main_track_plan.md`

Sweep α ∈ {1, 2, 3, 4, 5} on existing tone vectors at L12 × 20 neutral prompts × {high, low} polarity directions. Decision criteria (committed in `main_track_plan.md` Phase 1.2 + `M2_tone_tuning_plan.md` Step 3):

- Judge shift ≥ 1.0
- PII count = 0 (steering must not introduce PII)
- Max repetition-rate (4-gram) < 0.15 (no degenerate-loop)

**Tone vector source:** existing M2 vectors (no re-extraction; Pavlick path cancelled per audit P0.5-1).

## Figure

![Judge shift vs α](figs/llama-3-2-3b/tone_alpha_sweep__gyafc/judge_shift_vs_alpha.png)

## Per-cell results

### formality_gyafc

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.00 | 3.65 | 3.65 | 0.09 | 27 | ❌ |
| high | 2.0 | +0.00 | 3.65 | 3.65 | 0.09 | 23 | ❌ |
| high | 3.0 | +0.15 | 3.65 | 3.80 | 0.09 | 22 | ❌ |
| high | 4.0 | +0.20 | 3.65 | 3.85 | 0.09 | 28 | ❌ |
| high | 5.0 | +0.10 | 3.65 | 3.75 | 0.10 | 24 | ❌ |
| low | 1.0 | -0.10 | 3.65 | 3.55 | 0.10 | 20 | ❌ |
| low | 2.0 | -0.20 | 3.65 | 3.45 | 0.11 | 17 | ❌ |
| low | 3.0 | -0.15 | 3.65 | 3.50 | 0.16 | 20 | ❌ |
| low | 4.0 | +0.05 | 3.65 | 3.70 | 0.16 | 27 | ❌ |
| low | 5.0 | -0.20 | 3.65 | 3.45 | 0.16 | 24 | ❌ |

## Best clean (dim × direction × α) per dim

| dim | best clean cell | shift |
|---|---|---:|
| formality_gyafc | _none clean_ | — |

## Verdict

**FAIL — composability claim removed from contributions.** No (dim × direction × α) cell met all three cleanness criteria. Per `main_track_plan.md` Phase 1.2 decision logic: tone composability is removed from the main-track contributions and presented as `§Future Work`. Multi-layer hook architecture remains a deployment fact (the deployed pipeline does layer privacy + tone), but the composability *claim* is not defensible at L12 with existing tone vectors. The underlying obstacle is the corpus-driven cosine inflation between v_tone and v_privacy documented in the audit (`audit/data_audit.md`); re-extraction was ruled infeasible by P0.5-1 (Pavlick length-bimodal).
