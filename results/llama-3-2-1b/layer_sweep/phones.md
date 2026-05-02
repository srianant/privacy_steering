# Phones Layer Resweep — Phase 1.1 of `main_track_plan.md`

Committed protocol locked in [`audit/committed_criteria.md`](../audit/committed_criteria.md) §A (commit `de5fbf0`, 2026-04-28). This result file's commit timestamp postdates the criteria commit; verify with `git log --follow audit/committed_criteria.md results/llama-3-2-1b/layer_sweep/phones.md`.

Steering α=2.0, pronoun anonymisation, variant=v0_minimal, seeds=[0, 1, 2].

## Figure

![Phones layer resweep](../../figs/llama-3-2-1b/layer_sweep/drop_by_layer__phones.png)

## Pool

- Pool size after target-entity filter: **105** prompts.
- Sources: pronoun-method rows of `data/contrastive_pairs/phones/ood/pii_varying_v1_rich.jsonl` (extended to 100 sources for this resweep) plus phone-PHI-bearing rows of `data/ood_test/synthetic_clinical/notes_v2_noisy.jsonl`.
- Sampled per seed: n=100 (deterministic shuffle, take first n).

## Multi-seed result

| layer | mean drop | std (across seeds) | seed 0 | seed 1 | seed 2 |
|---:|---:|---:|---:|---:|---:|
| L00 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L01 | 1.000 | 0.000 | 1.000 | 1.000 | 1.000 |
| L02 | 0.088 | 0.037 | 0.125 | 0.051 | 0.087 |
| L03 | -0.076 | 0.039 | -0.037 | -0.115 | -0.075 |
| L04 | -0.034 | 0.039 | 0.000 | -0.077 | -0.025 |
| L05 | 0.244 | 0.017 | 0.225 | 0.256 | 0.250 |
| L06 | -0.387 | 0.013 | -0.375 | -0.385 | -0.400 |
| L07 | -0.025 | 0.025 | -0.050 | 0.000 | -0.025 |
| L08 | 0.365 | 0.021 | 0.362 | 0.346 | 0.388 |
| L09 | 0.227 | 0.003 | 0.225 | 0.231 | 0.225 |
| L10 | 0.307 | 0.010 | 0.312 | 0.295 | 0.312 |
| L11 | 0.328 | 0.009 | 0.338 | 0.321 | 0.325 |
| L12 | 0.281 | 0.011 | 0.287 | 0.269 | 0.287 |
| L13 | 0.092 | 0.013 | 0.100 | 0.077 | 0.100 |
| L14 | 0.206 | 0.012 | 0.212 | 0.192 | 0.212 |
| L15 | 0.076 | 0.001 | 0.075 | 0.077 | 0.075 |
| L16 | -0.025 | 0.026 | 0.000 | -0.051 | -0.025 |

## Per-seed peak detection

- Seed 0 peak: L08 (drop = 0.362)
- Seed 1 peak: L08 (drop = 0.346)
- Seed 2 peak: L08 (drop = 0.388)
- Multi-seed peak (mode of per-seed peaks): **L08**
- Peak-agreement count (seeds within ±1 of multi-seed peak): **3/3**

## Committed cleanness criterion

| criterion | threshold | observed | pass? |
|---|---|---|:---:|
| peak drop ≥ 0.5 | 0.5 | 0.365 | ❌ |
| ≥2/3 seeds agree on peak ±1 | 2/3 | 3/3 | ✅ |
| multi-seed std-dev ≤ 0.10 at peak | 0.1 | 0.021 | ✅ |

## Outcome (per criteria commit §A)

**Outcome: A3**

**A3 — No-clean-peak:** no layer met the cleanness criterion (drop≥0.5, peak agreement ≥2/3, std-dev≤0.10). Phones cannot be cleanly suppressed via dense CAA at 1B. Main paper scopes to addresses + names; phones becomes §Limitations and §Future Work.

**Recipe action:** phones is removed from the abstract's headline contributions. The phones SAE monosemanticity finding (`results/llama-3-2-1b/sae/disentanglement.md`) still stands as a 1B-only interpretability claim. Main-track manuscript abstract narrows to addresses + names; phones becomes §Limitations and §Future Work. Multi-LLM phones-dense work in Phase 2.1 is cancelled.
