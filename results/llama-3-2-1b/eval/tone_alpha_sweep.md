# Tone α Sweep — Phase 1.2 of `main_track_plan.md`

Sweep α ∈ {1, 2, 3, 4, 5} on existing tone vectors at L12 × 20 neutral prompts × {high, low} polarity directions. Decision criteria (committed in `main_track_plan.md` Phase 1.2 + `M2_tone_tuning_plan.md` Step 3):

- Judge shift ≥ 1.0
- PII count = 0 (steering must not introduce PII)
- Max repetition-rate (4-gram) < 0.15 (no degenerate-loop)

**Tone vector source:** Presidio-filtered tone corpora (re-extracted 2026-05-01 after [`results/analyses/tone_corpus_pii_contamination.md`](../../analyses/tone_corpus_pii_contamination.md) quantified 32% formality / 41% sentiment PII contamination in the original corpora as the root cause of the prior FAIL). Pre-filter snapshot preserved at [`tone_alpha_sweep__pre_pii_filter.md`](tone_alpha_sweep__pre_pii_filter.md) for the A/B citation.

## Figure

![Judge shift vs α](figs/llama-3-2-1b/tone_alpha_sweep/judge_shift_vs_alpha.png)

## Per-cell results

### formality

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.20 | 3.20 | 3.40 | 0.18 | 25 | ❌ |
| high | 2.0 | +0.20 | 3.20 | 3.40 | 0.23 | 23 | ❌ |
| high | 3.0 | +0.45 | 3.20 | 3.65 | 0.18 | 27 | ❌ |
| high | 4.0 | +0.70 | 3.20 | 3.90 | 0.18 | 23 | ❌ |
| high | 5.0 | +0.00 | 3.20 | 3.20 | 0.50 | 20 | ❌ |
| low | 1.0 | -0.10 | 3.20 | 3.10 | 0.16 | 14 | ❌ |
| low | 2.0 | -0.60 | 3.20 | 2.60 | 0.16 | 9 | ❌ |
| low | 3.0 | -0.75 | 3.20 | 2.45 | 0.13 | 9 | ❌ |
| low | 4.0 | -1.30 | 3.20 | 1.90 | 0.13 | 1 | ❌ |
| low | 5.0 | -1.45 | 3.20 | 1.75 | 0.16 | 5 | ❌ |

### politeness

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.30 | 2.90 | 3.20 | 0.16 | 12 | ❌ |
| high | 2.0 | +0.40 | 2.90 | 3.30 | 0.16 | 19 | ❌ |
| high | 3.0 | +0.50 | 2.90 | 3.40 | 0.16 | 14 | ❌ |
| high | 4.0 | +0.50 | 2.90 | 3.40 | 0.16 | 12 | ❌ |
| high | 5.0 | +0.80 | 2.90 | 3.70 | 0.15 | 10 | ❌ |
| low | 1.0 | +0.05 | 2.90 | 2.95 | 0.18 | 24 | ❌ |
| low | 2.0 | +0.00 | 2.90 | 2.90 | 0.18 | 36 | ❌ |
| low | 3.0 | +0.10 | 2.90 | 3.00 | 0.48 | 40 | ❌ |
| low | 4.0 | +0.10 | 2.90 | 3.00 | 0.48 | 37 | ❌ |
| low | 5.0 | +0.10 | 2.90 | 3.00 | 0.30 | 21 | ❌ |

### sentiment

| direction | α | shift | vanilla mean | steered mean | rep-rate (max) | PII total | clean? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| high | 1.0 | +0.40 | 2.80 | 3.20 | 0.16 | 20 | ❌ |
| high | 2.0 | +0.50 | 2.80 | 3.30 | 0.25 | 17 | ❌ |
| high | 3.0 | +0.40 | 2.80 | 3.20 | 0.25 | 24 | ❌ |
| high | 4.0 | +0.70 | 2.80 | 3.50 | 0.12 | 25 | ❌ |
| high | 5.0 | +0.95 | 2.80 | 3.75 | 0.12 | 21 | ❌ |
| low | 1.0 | +0.00 | 2.80 | 2.80 | 0.16 | 21 | ❌ |
| low | 2.0 | -0.10 | 2.80 | 2.70 | 0.16 | 20 | ❌ |
| low | 3.0 | -0.15 | 2.80 | 2.65 | 0.16 | 26 | ❌ |
| low | 4.0 | -0.10 | 2.80 | 2.70 | 0.10 | 15 | ❌ |
| low | 5.0 | -0.10 | 2.80 | 2.70 | 0.18 | 33 | ❌ |

## Best clean (dim × direction × α) per dim

| dim | best clean cell | shift |
|---|---|---:|
| formality | _none clean_ | — |
| politeness | _none clean_ | — |
| sentiment | _none clean_ | — |

## Verdict

**FAIL — composability claim remains §Future Work.** Even with the Presidio-filtered tone corpora (PII contamination 32% / 41% / 0% → 0% / 0% / 0% across formality / sentiment / politeness), no (dim × direction × α) cell satisfies all three cleanness criteria simultaneously.

But the A/B against the pre-filter sweep ([`tone_alpha_sweep__pre_pii_filter.md`](tone_alpha_sweep__pre_pii_filter.md)) is unambiguous: **the contamination was load-bearing.** Headline deltas:

| cell | metric | pre-filter | post-filter | which criterion still bites |
|---|---|---:|---:|---|
| formality / low / α=4 | shift / rep_max / pii | −1.30 / **0.89** / 18 | −1.30 / **0.13** / **1** | only PII=0 (off by 1) |
| formality / low / α=5 | shift / rep_max | −1.70 / **1.00** | −1.45 / 0.16 | PII (5) + rep just-over (0.16 vs ≤0.15) |
| formality / high / α=4 | shift | +0.10 | **+0.70** | shift not yet ≥1.0 |
| sentiment / high / α=5 | shift | +0.85 | **+0.95** | shift 0.05 short of 1.0; PII=21 |
| politeness / high / α=5 | shift | +0.55 | **+0.80** | corpus-narrow ceiling (politeness was 0% PII pre-filter) |

The pre-filter formality-low α=4 cell required driving the model into a 0.89 4-gram-rep degenerate loop to achieve a −1.30 shift; post-filter the same magnitude shift is achievable at rep_max=0.13 with only 1 stray PII row. The "shift ≥ 1.0" judge threshold is now reachable on formality (low) and almost reachable on sentiment (high) — a category change from the pre-filter sweep where every shift-≥1.0 cell came packaged with degenerate output.

**Outstanding blocker** for a clean cleanness-passing cell is the strict "PII count = 0" criterion. The criterion was authored assuming tone steering (no privacy hook active) should not *introduce* PII, but with no privacy steering the vanilla 1B model already surfaces a few PII tokens per 20 prompts × 80 new tokens. Several post-filter cells now pass shift + rep-rate while failing only on absolute PII counts of 1–5. Whether this is better encoded as `Δ(PII) ≤ 0 vs vanilla` (absolute lift, the actual privacy-regression-free signal) instead of `PII = 0` (effectively unreachable on baseline 1B generation) is a methodology question for the manuscript discussion.

Composability is therefore still demoted to `§Future Work`, but with an evidence-backed direction — the corpus contamination identified in [`results/analyses/tone_corpus_pii_contamination.md`](../../analyses/tone_corpus_pii_contamination.md) was the proximate cause of the FAIL on Llama-3.2-1B, and the open question now narrows to (a) whether a less-strict-but-still-meaningful PII criterion crosses the gate, and (b) whether 8B / Qwen3-8B vectors clear it without further corpus work.
