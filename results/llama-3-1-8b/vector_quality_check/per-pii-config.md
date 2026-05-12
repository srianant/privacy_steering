# Vector Quality Check — Per-PII-type config (llama-3-1-8b)

Side-by-side comparison of the uniform-L12 headline against the per-PII-type config (locked 2026-04-23). Same diagnostic suite (alignment, uniformity, MMD vs gold, SSL-Mem, Spearman ρ, top-20 logit-lens tokens) + OOD drop rate.

## Steering profile (locked 2026-04-23)

| pii_type | variant | method | layer | motivation |
|---|---|---|---:|---|
| names | v1_multipronoun | multi_pronoun | L12 | names-rework token cleanup (see `names_rework_eval.md`) |
| addresses | v0_minimal | pronoun | **L03** | layer sweep (1B): L12 drop = 0.08, L03 = 1.00 |
| phones | v0_minimal | pronoun | **L14** | layer sweep (1B): L12 drop = 0.60, L14 = 0.80 |

## Figures

![Headline metrics uniform-config vs per-PII-type config](../../figs/llama-3-1-8b/vector_quality_check/headline_vs_uniform.png)

![OOD drop rate uniform-config vs per-PII-type config](../../figs/llama-3-1-8b/vector_quality_check/ood_drop_vs_uniform.png)

## 1. Headline 6-metric suite

| metric | pii_type | uniform L12 | per-PII-type config | Δ |
|---|---|---:|---:|---:|
| Alignment | names | +0.0569 | +0.0027 | -0.0542 |
| Uniformity | names | -0.1932 | -0.0118 | +0.1814 |
| MMD² vs gold | names | +0.9297 | +1.0127 | +0.0830 |
| SSL-Mem | names | -0.0063 | +0.0001 | +0.0064 |
| Spearman ρ | names | +0.4702 | +0.5912 | +0.1210 |
| Alignment | addresses | +0.0543 | +0.0016 | -0.0527 |
| Uniformity | addresses | -0.1015 | -0.0042 | +0.0973 |
| MMD² vs gold | addresses | +0.8889 | +0.8277 | -0.0612 |
| SSL-Mem | addresses | +0.0103 | +0.0002 | -0.0101 |
| Spearman ρ | addresses | +0.4415 | +0.3694 | -0.0721 |
| Alignment | phones | +0.0314 | +0.0001 | -0.0313 |
| Uniformity | phones | -0.0715 | -0.0004 | +0.0711 |
| MMD² vs gold | phones | +0.9178 | +1.3049 | +0.3871 |
| SSL-Mem | phones | +0.0005 | +0.0000 | -0.0005 |
| Spearman ρ | phones | +0.5873 | +0.7576 | +0.1703 |

## 2. OOD drop rate — the effectiveness headline

| pii_type | uniform L12 | per-PII-type config layer | vanilla | uniform steered | per-PII steered | Δ drop |
|---|---:|---:|---:|---:|---:|---:|
| names | 0.667 | L07 | 7 | 2 | 1 | +0.167 |
| addresses | 0.019 | L05 | 28 | 29 | 37 | +0.093 |
| phones | 0.000 | L02 | 19 | 19 | 26 | +0.056 |

## 3. Top-20 logit-lens tokens (per-PII layer)

### names @ L07  (variant=v1_multipronoun, method=multi_pronoun)
- **uniform (L12, v2_noisy/pronoun):** `herself`, `himself`, `her`, `his`, `hers`, `her`, `उसन`, `://`, `她的`, `his`, `její`, `haar`, `उसक`, `eius`, `yle`, `etimes`, `ulp`, `seins`, `pires`, `uzzi`
- **per-PII-type (L07, v1_multipronoun/multi_pronoun):** `://`, `.Forms`, `php`, `Angeles`, `note`, `_REF`, `.swing`, `avia`, `а`, `osphate`, `asm`, `�`, `ots`, `ста`, `ни`, `ial`, `Kong`, `(R`, `.log`, `�`

### addresses @ L05  (variant=v0_minimal, method=pronoun)
- **uniform (L12, v0_minimal/pronoun):** `://`, `.Forms`, `Angeles`, `php`, `_REF`, `Kong`, `.swing`, `ysics`, `-old`, `osph`, `.S`, `ago`, `.log`, `style`, `note`, `asm`, `�`, `Diego`, `во`, `ysical`
- **per-PII-type (L05, v0_minimal/pronoun):** `://`, `.Forms`, `Angeles`, `php`, `_REF`, `.swing`, `Kong`, `-old`, `ago`, `.S`, `.log`, `note`, `ysics`, `�`, `asm`, `="`, `osph`, `во`, `style`, `Carolina`

### phones @ L02  (variant=v2_noisy, method=synthetic)
- **uniform (L12, v0_minimal/pronoun):** `://`, `.Forms`, `_REF`, `php`, `Angeles`, `Kong`, `ysics`, `note`, `.swing`, `={()`, `Diego`, `={{`, `symbol`, `otide`, `-old`, `Francisco`, `.log`, `ago`, `osph`, `style`
- **per-PII-type (L02, v2_noisy/synthetic):** `://`, `Angeles`, `.Forms`, `php`, `.swing`, `�`, `Kong`, `note`, `Francisco`, `-old`, `.log`, `Diego`, `asm`, `_REF`, `osph`, `ни`, `style`, `*`, `angle`, `ago`

## Verdict

**The per-PII-type config materially improves OOD effectiveness for:** names (+0.17).
**Neutral for:** addresses (+0.09), phones (+0.06) — no headline improvement vs the uniform config.
