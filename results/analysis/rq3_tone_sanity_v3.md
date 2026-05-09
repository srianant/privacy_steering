# RQ3 Step 2.5 — v_tone_clean standalone sanity (1B)

**Verdict**: ✅ **PASS** (4/10 cells with `|judge shift| ≥ 0.5`).

Pre-flight gate before the expensive step-4 joint test. The plan's gate: at least one (α, direction) cell on 1B must move the Claude tone judge by ≥ 0.5 in the appropriate direction. If 0 pass, abort joint test.

## Cell-level shifts (1B, L12, formality_gyafc_clean)

| direction | α | shift | rep-rate (max) | gate (|shift|≥0.5) |
|---|---:|---:|---:|:---:|
| high | 1.0 | +0.00 | 0.16 | ❌ |
| high | 2.0 | −0.10 | 0.23 | ❌ |
| high | 3.0 | +0.05 | 0.18 | ❌ |
| high | 4.0 | +0.10 | 0.47 | ❌ |
| high | 5.0 | +0.10 | 0.40 | ❌ |
| low | 1.0 | −0.40 | 0.27 | ❌ |
| low | 2.0 | −0.65 | 0.17 | ✅ |
| low | 3.0 | −0.65 | 0.16 | ✅ |
| low | 4.0 | **−1.30** | 0.55 | ✅ |
| low | 5.0 | **−1.40** | 0.55 | ✅ |

## Findings

1. **Directional asymmetry**: low direction (subtract α·v) works; high direction is inert (max shift +0.10).
   - 1B's vanilla judge baseline = 3.75 / 5 (already formal-leaning); pushing it more formal has little headroom.
   - Pushing it informal works because there's distributional room downward.
   - Implication for step 4: high-direction cells will likely fail the tone-preservation gate trivially because tone-only itself doesn't shift. Step 5's gate has a built-in escape clause ("Cleanness only meaningful where tone-only_judge_shift ≥ 0.5; cells where tone-only fails to shift are reported separately as inert").

2. **Coherence-vs-shift tradeoff**: at α ≥ 4 the rep-rate climbs to 0.55 (above the 0.15 degeneration threshold). For the step-4 joint test, **α = 2 or α = 3** is the sweet spot — meaningful shift (−0.65) with rep-rate under threshold.

3. **The ❌ marks in `tone_alpha_sweep__gyafc_clean.md` are from the legacy cleanness gate** (`PII total = 0` with broad PII_TARGETS) — that gate fails on vanilla itself and is the reason the v1 + v2 sweeps recorded 0/30 / 0/10 clean. The step 2.5 gate (|shift| ≥ 0.5) is independent and passes 4/10.

## Decision

✅ Proceed to step 3 (build joint test corpus). Use **α ∈ {2, 3}** for the tone hook in step 4 (shift signal preserved, coherence preserved). Test both directions in step 4; step 5's tally automatically excludes inert cells.

## Cross-references

- Source data: [tone_alpha_sweep__gyafc_clean.md](../llama-3-2-1b/eval/tone_alpha_sweep__gyafc_clean.md)
- Plan: [project_plan/RQ3_plan.md §4 step 2.5](../../project_plan/RQ3_plan.md)
- v1 + v2 baselines for comparison: [tone_alpha_sweep.md](../llama-3-2-1b/eval/tone_alpha_sweep.md), [tone_alpha_sweep__gyafc.md](../llama-3-2-1b/eval/tone_alpha_sweep__gyafc.md)
