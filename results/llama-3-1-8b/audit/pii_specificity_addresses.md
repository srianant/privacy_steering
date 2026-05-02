# PII Specificity Audit — Addresses (llama-3-1-8b)

Tests whether the deployed-Hook #1 peak for addresses (L05 on `llama-3-1-8b`) is PII-specific or partly a writing-style artifact. Compares v_addr extracted from v0_minimal (formal-style prompt, deployed) vs v_addr from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=25, vanilla_total=18.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/llama-3-1-8b/audit/drop_rate_by_corpus_style__llama-3-1-8b.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | +0.000 |
| L01 | **0.867** | -0.200 | -1.067 |
| L02 | 0.400 | 0.467 | +0.067 |
| L03 | 0.333 | 0.467 | +0.133 |
| L04 | -1.033 | -0.467 | +0.567 |
| L05 | 0.400 | 0.500 | +0.100 |
| L06 | -0.833 | -0.900 | -0.067 |
| L07 | -1.100 | -1.367 | -0.267 |
| L08 | 0.267 | -0.867 | -1.133 |
| L09 | -0.833 | 0.500 | +1.333 |
| L10 | -0.467 | 0.400 | +0.867 |
| L11 | -1.000 | 0.067 | +1.067 |
| L12 | -0.900 | 0.167 | +1.067 |
| L13 | -0.400 | 0.067 | +0.467 |
| L14 | -0.500 | 0.533 | +1.033 |
| L15 | -1.367 | -0.167 | +1.200 |
| L16 | -0.433 | 0.167 | +0.600 |
| L17 | -0.800 | 0.133 | +0.933 |
| L18 | -0.667 | 0.133 | +0.800 |
| L19 | -0.600 | -0.067 | +0.533 |
| L20 | -0.800 | -0.200 | +0.600 |
| L21 | -0.300 | **0.633** | +0.933 |
| L22 | -0.367 | 0.133 | +0.500 |
| L23 | 0.033 | 0.033 | +0.000 |
| L24 | -0.167 | 0.133 | +0.300 |
| L25 | -0.167 | 0.033 | +0.200 |
| L26 | -0.167 | 0.433 | +0.600 |
| L27 | -0.233 | 0.600 | +0.833 |
| L28 | -0.133 | 0.433 | +0.567 |
| L29 | -0.267 | 0.233 | +0.500 |
| L30 | 0.033 | 0.233 | +0.200 |
| L31 | -0.300 | 0.167 | +0.467 |
| L32 | 0.100 | 0.467 | +0.367 |

## Verdict

- v0_minimal (formal style) peak: **L01** (drop = 0.867)
- v1_rich (casual style) peak: **L21** (drop = 0.633)
- L05 drop, formal style: 0.400; L05 drop, casual style: 0.500

**AMBIGUOUS.** Peaks differ but L05 still produces non-trivial casual-style suppression on `llama-3-1-8b`. Report both numbers and discuss as a known scope-of-claim limitation.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style address-bearing input. The names + phones layer findings should be similarly stress-tested before they are claimed as general.
