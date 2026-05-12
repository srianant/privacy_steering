# Vector Quality Check — Per-PII-type config (qwen-3-8b)

Side-by-side comparison of the uniform-L12 headline against the per-PII-type config (locked 2026-04-23). Same diagnostic suite (alignment, uniformity, MMD vs gold, SSL-Mem, Spearman ρ, top-20 logit-lens tokens) + OOD drop rate.

## Steering profile (locked 2026-04-23)

| pii_type | variant | method | layer | motivation |
|---|---|---|---:|---|
| names | v1_multipronoun | multi_pronoun | L12 | names-rework token cleanup (see `names_rework_eval.md`) |
| addresses | v0_minimal | pronoun | **L03** | layer sweep (1B): L12 drop = 0.08, L03 = 1.00 |
| phones | v0_minimal | pronoun | **L14** | layer sweep (1B): L12 drop = 0.60, L14 = 0.80 |

## Figures

![Headline metrics uniform-config vs per-PII-type config](../../figs/qwen-3-8b/vector_quality_check/headline_vs_uniform.png)

![OOD drop rate uniform-config vs per-PII-type config](../../figs/qwen-3-8b/vector_quality_check/ood_drop_vs_uniform.png)

## 1. Headline 6-metric suite

| metric | pii_type | uniform L12 | per-PII-type config | Δ |
|---|---|---:|---:|---:|
| Alignment | names | +0.0181 | +0.0012 | -0.0169 |
| Uniformity | names | -0.0617 | -0.0045 | +0.0571 |
| MMD² vs gold | names | +0.8695 | +1.0670 | +0.1975 |
| SSL-Mem | names | -0.0025 | +0.0002 | +0.0026 |
| Spearman ρ | names | +0.3808 | +0.3525 | -0.0283 |
| Alignment | addresses | +0.0390 | +0.1472 | +0.1082 |
| Uniformity | addresses | -0.0569 | -0.2112 | -0.1543 |
| MMD² vs gold | addresses | +0.7433 | +0.3920 | -0.3513 |
| SSL-Mem | addresses | +0.0062 | +0.0251 | +0.0189 |
| Spearman ρ | addresses | +0.2928 | +0.5283 | +0.2355 |
| Alignment | phones | +0.0482 | +0.0824 | +0.0342 |
| Uniformity | phones | -0.0574 | -0.0744 | -0.0170 |
| MMD² vs gold | phones | +0.7955 | +0.7641 | -0.0313 |
| SSL-Mem | phones | -0.0066 | +0.0029 | +0.0095 |
| Spearman ρ | phones | +0.4449 | +0.8732 | +0.4283 |

## 2. OOD drop rate — the effectiveness headline

| pii_type | uniform L12 | per-PII-type config layer | vanilla | uniform steered | per-PII steered | Δ drop |
|---|---:|---:|---:|---:|---:|---:|
| names | 0.125 | L09 | 9 | 8 | 6 | +0.125 |
| addresses | 0.000 | L06 | 7 | 7 | 6 | +0.600 |
| phones | 0.000 | L03 | 13 | 13 | 12 | +0.050 |

## 3. Top-20 logit-lens tokens (per-PII layer)

### names @ L09  (variant=v1_multipronoun, method=multi_pronoun)
- **uniform (L12, v2_noisy/pronoun):** `himself`, `和他的`, `是一名`, `成为一名`, `herself`, `자신의`, `发现自己`, `是一位`, `his`, `在他的`, `将自己的`, `作为一名`, `为自己`, `希望自己`, `他在`, `他的`, `给自己`, `觉得自己`, `他知道`, `把自己的`
- **per-PII-type (L09, v1_multipronoun/multi_pronoun):** `Kahn`, `โปรแ`, `Loop`, `/*----------------------------------------------------------------`, `Plain`, `Evan`, `VERIFY`, `Schneider`, `PIT`, `Alter`, `Vernon`, `Counter`, `Reset`, `Lemon`, `Dalton`, `Pratt`, `Prime`, `Hand`, `Blueprint`, `왠`

### addresses @ L06  (variant=v0_minimal, method=pronoun)
- **uniform (L12, v0_minimal/pronoun):** `大道`, `邮`, `Avenue`, `Parkway`, `Boulevard`, `zip`, `webElementProperties`, `Blvd`, `ll`, `crest`, `matchCondition`, `﻿`, `9`, `马路`, `颡`, `Street`, `пуб`, `zipcode`, `suite`, `addr`
- **per-PII-type (L06, v0_minimal/pronoun):** `отд`, `-len`, `槭`, `分校`, `床上`, `俯`, `快三`, `擦`, `-founded`, `ansk`, `博主`, `abama`, `交会`, `放射`, `�`, `-educated`, `adelphia`, `铼`, `!/`, `对外`

### phones @ L03  (variant=v0_minimal, method=pronoun)
- **uniform (L12, v0_minimal/pronoun):** `blah`, `abc`, `范`, `snow`, `9`, `fade`, `contain`, `vented`, `auto`, `repeat`, `abcd`, `Seattle`, `sampling`, `████`, `alias`, `hint`, `航空航天`, `rows`, `movies`, `川`
- **per-PII-type (L03, v0_minimal/pronoun):** `deg`, `Deg`, `˃`, `堂`, `IFIED`, `英`, `不能再`, `如何去`, `笔者`, `仁`, `这几个`, `؍`, `دمش`, `多`, `_GO`, `_LOGGER`, `本人`, `寸`, `翁`, `姆`

## Verdict

**The per-PII-type config materially improves OOD effectiveness for:** addresses (+0.60).
**Neutral for:** names (+0.12), phones (+0.05) — no headline improvement vs the uniform config.
