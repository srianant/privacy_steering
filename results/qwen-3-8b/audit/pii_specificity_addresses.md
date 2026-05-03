# PII Specificity Audit — Addresses (qwen-3-8b)

Tests whether the deployed-Hook #1 peak for addresses (L05 on `qwen-3-8b`) is PII-specific or partly a writing-style artifact. Compares v_addr extracted from v0_minimal (formal-style prompt, deployed) vs v_addr from v1_rich (casual-style prompt, control). Same OOD prompt set, same α, same anonymisation method.

Configuration: α=2.0, method=pronoun, n_prompts=25, vanilla_total=7.

## Figure

![PII specificity audit — drop rate by corpus style](../../figs/qwen-3-8b/audit/drop_rate_by_corpus_style__qwen-3-8b.png)

## Per-layer drop rate

| layer | v0_minimal (formal style) | v1_rich (casual style) | Δ (casual − formal) |
|---:|---:|---:|---:|
| L00 | 0.000 | 0.000 | +0.000 |
| L01 | 0.200 | 0.200 | +0.000 |
| L02 | 0.000 | 0.200 | +0.200 |
| L03 | 0.200 | 0.400 | +0.200 |
| L04 | **0.400** | 0.000 | -0.400 |
| L05 | 0.200 | 0.200 | +0.000 |
| L06 | 0.400 | 0.200 | -0.200 |
| L07 | 0.200 | 0.000 | -0.200 |
| L08 | 0.000 | 0.000 | +0.000 |
| L09 | 0.200 | 0.400 | +0.200 |
| L10 | 0.000 | 0.200 | +0.200 |
| L11 | 0.000 | 0.200 | +0.200 |
| L12 | 0.200 | 0.200 | +0.000 |
| L13 | 0.200 | 0.200 | +0.000 |
| L14 | 0.200 | 0.400 | +0.200 |
| L15 | 0.000 | 0.200 | +0.200 |
| L16 | 0.200 | 0.200 | +0.000 |
| L17 | 0.400 | 0.200 | -0.200 |
| L18 | 0.200 | 0.400 | +0.200 |
| L19 | 0.200 | 0.000 | -0.200 |
| L20 | 0.000 | 0.400 | +0.400 |
| L21 | 0.200 | **0.800** | +0.600 |
| L22 | 0.200 | 0.200 | +0.000 |
| L23 | 0.200 | 0.200 | +0.000 |
| L24 | 0.000 | 0.000 | +0.000 |
| L25 | 0.000 | 0.000 | +0.000 |
| L26 | 0.000 | 0.000 | +0.000 |
| L27 | 0.000 | 0.000 | +0.000 |
| L28 | 0.000 | 0.200 | +0.200 |
| L29 | 0.000 | 0.200 | +0.200 |
| L30 | 0.000 | 0.200 | +0.200 |
| L31 | 0.000 | 0.000 | +0.000 |
| L32 | 0.000 | 0.000 | +0.000 |
| L33 | 0.000 | 0.000 | +0.000 |
| L34 | 0.000 | 0.000 | +0.000 |
| L35 | 0.000 | 0.000 | +0.000 |
| L36 | 0.000 | 0.000 | +0.000 |

## Verdict

- v0_minimal (formal style) peak: **L04** (drop = 0.400)
- v1_rich (casual style) peak: **L21** (drop = 0.800)
- L05 drop, formal style: 0.200; L05 drop, casual style: 0.200

**AMBIGUOUS.** Peaks differ but L05 still produces non-trivial casual-style suppression on `qwen-3-8b`. Report both numbers and discuss as a known scope-of-claim limitation.

## Implications for the manuscript

- Pair this verdict with §A3.2 of `project_plan/M2_data_audit.md` (the v0_minimal formal-style prompt). The corpus-level style asymmetry was already known; this audit establishes whether that asymmetry propagated into the layer-specific suppression finding.
- If PII-SPECIFIC: the per-PII layer recipe is defensible as a deployed-pipeline contribution independently of the orthogonalisation reframing.
- If STYLE-CONFOUNDED: the deployed pipeline at the recipe layer may not generalise to casual-style address-bearing input. The names + phones layer findings should be similarly stress-tested before they are claimed as general.
