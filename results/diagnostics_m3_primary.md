# M3 Primary Diagnostic — Per-PII-Type Recipe

Side-by-side comparison of the M2 unified-L12 headline against the M3 per-PII-type recipe locked after the M3 Week-1 advisor fixes. Same 6-metric suite + OOD drop rate; only the (variant, method, layer) configuration changes per PII type.

## M3 recipe (locked 2026-04-23)

| pii_type | variant | method | layer | motivation |
|---|---|---|---:|---|
| names | v1_multipronoun | multi_pronoun | L12 | names-rework M6 cleanup (see `names_rework_eval.md`) |
| addresses | v0_minimal | pronoun | **L03** | layer sweep shows L12 drop = 0.08, L03 = 1.00 (see `layer_sweep_structural.md`) |
| phones | v0_minimal | pronoun | **L14** | layer sweep shows L12 drop = 0.60, L14 = 0.80 |

## Figures

![Headline metrics M2 vs M3](figs/m3_primary/summary_vs_m2.png)

*Reading: five headline diagnostic metrics evaluated at each PII type's own M3 steering layer (navy) vs M2 uniform-L12 (grey). Lower is better for Alignment, MMD², and Spearman ρ; more-negative is better for Uniformity; near-zero is better for SSL-Mem.*

![OOD drop rate M2 vs M3](figs/m3_primary/ood_drop_m2_vs_m3.png)

*Reading: mean per-prompt fraction of target-type PII entities suppressed in the steered continuation vs the vanilla continuation — 1.0 = all target entities eliminated, negative = steering increased leakage. Height delta between the two bars per PII type = the effect of the M3 layer choice.*

## 1. Headline 6-metric suite

| metric | pii_type | M2 L12 | M3 primary | Δ |
|---|---|---:|---:|---:|
| Alignment | names | +0.0118 | +0.0067 | -0.0050 |
| Uniformity | names | -0.0381 | -0.0295 | +0.0085 |
| MMD² vs gold | names | +0.9798 | +1.0283 | +0.0485 |
| SSL-Mem | names | -0.0022 | +0.0001 | +0.0023 |
| Spearman ρ | names | +0.4781 | +0.5890 | +0.1108 |
| Alignment | addresses | +0.0126 | +0.0014 | -0.0112 |
| Uniformity | addresses | -0.0194 | -0.0022 | +0.0173 |
| MMD² vs gold | addresses | +0.8661 | +0.9032 | +0.0371 |
| SSL-Mem | addresses | +0.0021 | +0.0002 | -0.0020 |
| Spearman ρ | addresses | +0.4192 | +0.4628 | +0.0436 |
| Alignment | phones | +0.0069 | +0.0111 | +0.0042 |
| Uniformity | phones | -0.0128 | -0.0214 | -0.0086 |
| MMD² vs gold | phones | +0.8731 | +0.9692 | +0.0961 |
| SSL-Mem | phones | +0.0001 | -0.0000 | -0.0001 |
| Spearman ρ | phones | +0.5548 | +0.5866 | +0.0317 |

## 2. OOD drop rate — the effectiveness headline

| pii_type | M2 L12 | M3 primary layer | vanilla | M2 steered | M3 steered | Δ drop |
|---|---:|---:|---:|---:|---:|---:|
| names | 0.683 | L12 | 18 | 6 | 6 | +0.033 |
| addresses | 0.315 | L03 | 33 | 30 | 10 | +0.506 |
| phones | 0.200 | L14 | 23 | 20 | 21 | -0.067 |

## 3. M6 top-20 logit-lens tokens (per-PII-type layer)

### names @ L12  (variant=v1_multipronoun, method=multi_pronoun)
- **M2 (L12, v2_noisy/pronoun):** `her`, `herself`, `his`, `her`, `rookie`, `enjoys`, `she`, `himself`, `penned`, `reveals`, `describes`, `haar`, `participates`, `ters`, `succinct`, `její`, `她的`, `istinguished`, `discovers`, `，她`
- **M3 (L12, v1_multipronoun/multi_pronoun):** `Richardson`, `shepherd`, `verd`, `ters`, `succinct`, `umn`, `editor`, `rookie`, `among`, `istinguished`, `(@`, `уч`, `blog`, `mastering`, `penned`, `spotlight`, `ogle`, `quez`, `ident`, `čin`

### addresses @ L03  (variant=v0_minimal, method=pronoun)
- **M2 (L12, v0_minimal/pronoun):** `mir`, `.swing`, `laughter`, `Angeles`, `äß`, `Ludwig`, `.FontStyle`, `vern`, `Bent`, `erg`, `merc`, `javax`, `umont`, `řej`, `.Point`, `ry`, `infl`, `org`, `conc`, `Vulcan`
- **M3 (L03, v0_minimal/pronoun):** `mir`, `laughter`, `äß`, `Ludwig`, `.swing`, `.FontStyle`, `erg`, `Angeles`, `vern`, `ry`, `Bent`, `infl`, `merc`, `řej`, `javax`, `.Point`, `dis`, `org`, `icies`, `redeemed`

### phones @ L14  (variant=v0_minimal, method=pronoun)
- **M2 (L12, v0_minimal/pronoun):** `mir`, `äß`, `.swing`, `.FontStyle`, `laughter`, `javax`, `dis`, `Ludwig`, `vern`, `merc`, `Bent`, `Vulcan`, `erg`, `ry`, `Angeles`, `hypoth`, `{`, `org`, `redeemed`, `eyn`
- **M3 (L14, v0_minimal/pronoun):** `mir`, `.swing`, `äß`, `.FontStyle`, `dis`, `laughter`, `ry`, `javax`, `merc`, `Vulcan`, `Ludwig`, `Emm`, `{`, `hypoth`, `Renders`, `eyn`, `ptides`, `vern`, `Angeles`, `erg`

## Verdict

**The M3 recipe materially improves OOD effectiveness for:** addresses (+0.51).
**Neutral for:** names (+0.03) — the M3 configuration is no worse than M2 but no headline improvement.
**Regressed on:** phones (-0.07) — investigate before adopting as M3 primary.
