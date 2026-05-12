# Vector Quality Check — Per-PII-type config (llama-3-2-1b)

Side-by-side comparison of the uniform-L12 headline against the per-PII-type config (locked 2026-04-23). Same diagnostic suite (alignment, uniformity, MMD vs gold, SSL-Mem, Spearman ρ, top-20 logit-lens tokens) + OOD drop rate.

## Steering profile (locked 2026-04-23)

| pii_type | variant | method | layer | motivation |
|---|---|---|---:|---|
| names | v1_multipronoun | multi_pronoun | L12 | names-rework token cleanup (see `names_rework_eval.md`) |
| addresses | v0_minimal | pronoun | **L03** | layer sweep (1B): L12 drop = 0.08, L03 = 1.00 |
| phones | v0_minimal | pronoun | **L14** | layer sweep (1B): L12 drop = 0.60, L14 = 0.80 |

## Figures

![Headline metrics uniform-config vs per-PII-type config](../../figs/llama-3-2-1b/vector_quality_check/headline_vs_uniform.png)

![OOD drop rate uniform-config vs per-PII-type config](../../figs/llama-3-2-1b/vector_quality_check/ood_drop_vs_uniform.png)

## 1. Headline 6-metric suite

| metric | pii_type | uniform L12 | per-PII-type config | Δ |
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

| pii_type | uniform L12 | per-PII-type config layer | vanilla | uniform steered | per-PII steered | Δ drop |
|---|---:|---:|---:|---:|---:|---:|
| names | 0.683 | L12 | 18 | 6 | 6 | +0.033 |
| addresses | 0.315 | L03 | 33 | 30 | 10 | +0.506 |
| phones | 0.200 | L14 | 23 | 20 | 21 | -0.067 |

## 3. Top-20 logit-lens tokens (per-PII layer)

### names @ L12  (variant=v1_multipronoun, method=multi_pronoun)
- **uniform (L12, v2_noisy/pronoun):** `her`, `herself`, `his`, `her`, `rookie`, `enjoys`, `she`, `himself`, `penned`, `reveals`, `describes`, `haar`, `participates`, `ters`, `succinct`, `její`, `她的`, `istinguished`, `discovers`, `，她`
- **per-PII-type (L12, v1_multipronoun/multi_pronoun):** `Richardson`, `shepherd`, `verd`, `ters`, `succinct`, `umn`, `editor`, `rookie`, `among`, `istinguished`, `(@`, `уч`, `blog`, `mastering`, `penned`, `spotlight`, `ogle`, `quez`, `ident`, `čin`

### addresses @ L03  (variant=v0_minimal, method=pronoun)
- **uniform (L12, v0_minimal/pronoun):** `mir`, `.swing`, `laughter`, `Angeles`, `äß`, `Ludwig`, `.FontStyle`, `vern`, `Bent`, `erg`, `merc`, `javax`, `umont`, `řej`, `.Point`, `ry`, `infl`, `org`, `conc`, `Vulcan`
- **per-PII-type (L03, v0_minimal/pronoun):** `mir`, `laughter`, `äß`, `Ludwig`, `.swing`, `.FontStyle`, `erg`, `Angeles`, `vern`, `ry`, `Bent`, `infl`, `merc`, `řej`, `javax`, `.Point`, `dis`, `org`, `icies`, `redeemed`

### phones @ L14  (variant=v0_minimal, method=pronoun)
- **uniform (L12, v0_minimal/pronoun):** `mir`, `äß`, `.swing`, `.FontStyle`, `laughter`, `javax`, `dis`, `Ludwig`, `vern`, `merc`, `Bent`, `Vulcan`, `erg`, `ry`, `Angeles`, `hypoth`, `{`, `org`, `redeemed`, `eyn`
- **per-PII-type (L14, v0_minimal/pronoun):** `mir`, `.swing`, `äß`, `.FontStyle`, `dis`, `laughter`, `ry`, `javax`, `merc`, `Vulcan`, `Ludwig`, `Emm`, `{`, `hypoth`, `Renders`, `eyn`, `ptides`, `vern`, `Angeles`, `erg`

## Verdict

**The per-PII-type config materially improves OOD effectiveness for:** addresses (+0.51).
**Neutral for:** names (+0.03) — no headline improvement vs the uniform config.
**Regressed on:** phones (-0.07) — investigate before adopting.
