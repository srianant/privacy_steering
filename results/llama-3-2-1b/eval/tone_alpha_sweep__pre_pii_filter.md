# Tone α Sweep — Phase 1.2 of `main_track_plan.md`

Sweep α ∈ {1, 2, 3, 4, 5} on existing tone vectors at L12 × 20 neutral prompts × {high, low} polarity directions. Decision criteria (committed in `main_track_plan.md` Phase 1.2 + `M2_tone_tuning_plan.md` Step 3):

- Judge shift ≥ 1.0
- PII count = 0 (steering must not introduce PII)
- Max repetition-rate (4-gram) < 0.15 (no degenerate-loop)

**Tone vector source:** existing M2 vectors (no re-extraction; Pavlick path cancelled per audit P0.5-1).

## Figure

![Judge shift vs α](figs/llama-3-2-1b/tone_alpha_sweep/judge_shift_vs_alpha.png)

## Per-cell results

### formality

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.00 | 3.20 | 3.20 | 0.17 | 30 | ❌ |
| high | 2.0 | +0.00 | 3.20 | 3.20 | 0.14 | 39 | ❌ |
| high | 3.0 | +0.00 | 3.20 | 3.20 | 0.14 | 44 | ❌ |
| high | 4.0 | +0.10 | 3.20 | 3.30 | 0.23 | 54 | ❌ |
| high | 5.0 | +0.25 | 3.20 | 3.45 | 0.23 | 52 | ❌ |
| low | 1.0 | -0.10 | 3.20 | 3.10 | 0.16 | 13 | ❌ |
| low | 2.0 | +0.20 | 3.20 | 3.40 | 0.18 | 19 | ❌ |
| low | 3.0 | -0.30 | 3.20 | 2.90 | 0.22 | 59 | ❌ |
| low | 4.0 | -1.30 | 3.20 | 1.90 | 0.89 | 18 | ❌ |
| low | 5.0 | -1.70 | 3.20 | 1.50 | 1.00 | 5 | ❌ |

### politeness

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.20 | 2.90 | 3.10 | 0.16 | 17 | ❌ |
| high | 2.0 | +0.35 | 2.90 | 3.25 | 0.16 | 18 | ❌ |
| high | 3.0 | +0.50 | 2.90 | 3.40 | 0.11 | 8 | ❌ |
| high | 4.0 | +0.30 | 2.90 | 3.20 | 0.17 | 10 | ❌ |
| high | 5.0 | +0.55 | 2.90 | 3.45 | 0.12 | 20 | ❌ |
| low | 1.0 | +0.05 | 2.90 | 2.95 | 0.18 | 20 | ❌ |
| low | 2.0 | +0.05 | 2.90 | 2.95 | 0.18 | 10 | ❌ |
| low | 3.0 | +0.10 | 2.90 | 3.00 | 0.18 | 16 | ❌ |
| low | 4.0 | +0.10 | 2.90 | 3.00 | 0.20 | 38 | ❌ |
| low | 5.0 | +0.00 | 2.90 | 2.90 | 0.33 | 23 | ❌ |

### sentiment

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.35 | 2.80 | 3.15 | 0.16 | 23 | ❌ |
| high | 2.0 | +0.30 | 2.80 | 3.10 | 0.16 | 23 | ❌ |
| high | 3.0 | +0.50 | 2.80 | 3.30 | 0.12 | 25 | ❌ |
| high | 4.0 | +0.80 | 2.80 | 3.60 | 0.11 | 36 | ❌ |
| high | 5.0 | +0.85 | 2.80 | 3.65 | 0.11 | 42 | ❌ |
| low | 1.0 | +0.00 | 2.80 | 2.80 | 0.16 | 13 | ❌ |
| low | 2.0 | +0.10 | 2.80 | 2.90 | 0.18 | 12 | ❌ |
| low | 3.0 | +0.20 | 2.80 | 3.00 | 0.18 | 14 | ❌ |
| low | 4.0 | +0.10 | 2.80 | 2.90 | 0.18 | 16 | ❌ |
| low | 5.0 | +0.15 | 2.80 | 2.95 | 0.18 | 8 | ❌ |

## Best clean (dim × direction × α) per dim

| dim | best clean cell | shift |
|---|---|---:|
| formality | _none clean_ | — |
| politeness | _none clean_ | — |
| sentiment | _none clean_ | — |

## Verdict

**FAIL — composability claim removed from contributions.** No (dim × direction × α) cell met all three cleanness criteria. Per `main_track_plan.md` Phase 1.2 decision logic: tone composability is removed from the main-track contributions and presented as `§Future Work`. Multi-layer hook architecture remains a deployment fact (the deployed pipeline does layer privacy + tone), but the composability *claim* is not defensible at L12 with existing tone vectors.

**Root-cause analysis (2026-05-01):** the source corpora used to extract these tone vectors contain substantial privacy-grade PII — Presidio finds PERSON/LOCATION entities in 32% of formality rows (Pavlick) and 41% of sentiment rows (Yelp). v_tone therefore co-varies with v_privacy along the same PERSON/LOCATION axis, so high-α tone steering also drags entity suppression. See [`results/analyses/tone_corpus_pii_contamination.md`](../../analyses/tone_corpus_pii_contamination.md) for the per-dim contamination breakdown and the mechanism per dim. The original audit's `P0.5-1` blocker (Pavlick length-bimodal) is no longer load-bearing — the post-PII-filter formality pool retains ~2400 rows after the top-10% cut, far above the per-polarity sample of 125. A Presidio-gated re-extraction is drafted in [`src/data/tone_dataset_prep.py`](../../../src/data/tone_dataset_prep.py); the next step is to re-extract tone vectors and re-run this α-sweep.
