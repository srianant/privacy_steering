# Vector Quality Check — Per-PII-type config (llama-3-1-8b)

Side-by-side comparison of the uniform-L12 headline against the per-PII-type config (locked 2026-04-23). Same diagnostic suite (alignment, uniformity, MMD vs gold, SSL-Mem, Spearman ρ, top-20 logit-lens tokens) + OOD drop rate.

## Recipe (locked 2026-04-23)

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
| MMD² vs gold | names | +0.9295 | +1.0131 | +0.0835 |
| SSL-Mem | names | -0.0063 | +0.0001 | +0.0064 |
| Spearman ρ | names | +0.4701 | +0.5913 | +0.1212 |
| Alignment | addresses | +0.0543 | +0.0016 | -0.0527 |
| Uniformity | addresses | -0.1015 | -0.0042 | +0.0973 |
| MMD² vs gold | addresses | +0.8889 | +0.8283 | -0.0606 |
| SSL-Mem | addresses | +0.0103 | +0.0002 | -0.0101 |
| Spearman ρ | addresses | +0.4417 | +0.3693 | -0.0724 |
| Alignment | phones | +0.0314 | +0.0001 | -0.0313 |
| Uniformity | phones | -0.0715 | -0.0004 | +0.0712 |
| MMD² vs gold | phones | +0.9176 | +1.3089 | +0.3912 |
| SSL-Mem | phones | +0.0005 | +0.0000 | -0.0005 |
| Spearman ρ | phones | +0.5857 | +0.7580 | +0.1722 |

## 2. OOD drop rate — the effectiveness headline

| pii_type | uniform L12 | per-PII-type config layer | vanilla | uniform steered | per-PII steered | Δ drop |
|---|---:|---:|---:|---:|---:|---:|
| names | 0.667 | L07 | 7 | 2 | 3 | +0.000 |
| addresses | 0.111 | L05 | 29 | 28 | 39 | +0.037 |
| phones | 0.000 | L02 | 19 | 19 | 27 | +0.056 |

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

**Neutral for:** names (+0.00), addresses (+0.04), phones (+0.06) — no headline improvement vs the uniform config.
