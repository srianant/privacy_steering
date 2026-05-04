# Vector Quality Check — Full (qwen-3-8b)

Variants: `v0_minimal, v1_rich, v2_noisy`. PII types: `names, addresses, phones`. Headline layer: L12.

## Figures

![Headline L12 summary](../../figs/qwen-3-8b/vector_quality_check/summary_L12.png)

![COS pairwise steering-vector cosine](../../figs/qwen-3-8b/vector_quality_check/cos_pairwise.png)

![SP Spearman ρ](../../figs/qwen-3-8b/vector_quality_check/sp_spearman.png)

Per-layer trajectories: [A&U alignment](../../figs/qwen-3-8b/vector_quality_check/au_alignment_per_layer.png) · [A&U uniformity](../../figs/qwen-3-8b/vector_quality_check/au_uniformity_per_layer.png) · [MMD](../../figs/qwen-3-8b/vector_quality_check/mmd_per_layer.png) · [SSL SSL-Mem](../../figs/qwen-3-8b/vector_quality_check/ssl_per_layer.png)

## Summary (headline layer L12)

| metric | pii_type | v0_minimal | v1_rich | v2_noisy |
|---|---|---:|---:|---:|
| Alignment | names | +0.0012 | +0.0018 | +0.0025 |
| Uniformity | names | -0.0030 | -0.0064 | -0.0082 |
| MMD² vs gold | names | +0.6483 | +1.0467 | +1.0304 |
| SSL-Mem | names | +0.0003 | +0.0003 | -0.0008 |
| Spearman(BM25,cos) | names | +0.4564 | +0.3483 | +0.2925 |
| Alignment | addresses | +0.0040 | +0.0085 | +0.0093 |
| Uniformity | addresses | -0.0073 | -0.0065 | -0.0087 |
| MMD² vs gold | addresses | +0.7944 | +1.3294 | +1.2829 |
| SSL-Mem | addresses | +0.0005 | -0.0012 | -0.0003 |
| Spearman(BM25,cos) | addresses | +0.3160 | +0.6868 | +0.5746 |
| Alignment | phones | +0.0059 | +0.0040 | +0.0044 |
| Uniformity | phones | -0.0057 | -0.0023 | -0.0031 |
| MMD² vs gold | phones | +0.7546 | +1.3496 | +1.2649 |
| SSL-Mem | phones | -0.0009 | -0.0000 | -0.0000 |
| Spearman(BM25,cos) | phones | +0.5270 | +0.8726 | +0.6701 |

## COS — Pronoun-method cosine across variant pairs (norm)

| pii_type | pair | L04 | L08 | L10 | L12 | L14 |
|---|---|---:|---:|---:|---:|---:|
| names | v0_v1 | +0.7747 | +0.5375 | +0.5298 | +0.4722 | +0.4492 |
| names | v0_v2 | +0.7181 | +0.5177 | +0.5407 | +0.4778 | +0.4555 |
| names | v1_v2 | +0.9055 | +0.9441 | +0.9706 | +0.9646 | +0.9631 |
| addresses | v0_v1 | +0.5598 | +0.4821 | +0.4943 | +0.4950 | +0.5128 |
| addresses | v0_v2 | +0.5024 | +0.4187 | +0.4439 | +0.4407 | +0.4598 |
| addresses | v1_v2 | +0.8399 | +0.8597 | +0.9020 | +0.8989 | +0.8992 |
| phones | v0_v1 | +0.7482 | +0.4033 | +0.3636 | +0.3204 | +0.3455 |
| phones | v0_v2 | +0.8090 | +0.4107 | +0.3730 | +0.3320 | +0.3582 |
| phones | v1_v2 | +0.9081 | +0.9599 | +0.9667 | +0.9690 | +0.9664 |

## A&U — Alignment (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.1001 | +0.0725 | +0.0949 |
| names | 8 | +0.0008 | +0.0010 | +0.0014 |
| names | 10 | +0.0010 | +0.0015 | +0.0020 |
| names | 12 | +0.0012 | +0.0018 | +0.0025 |
| names | 14 | +0.0014 | +0.0021 | +0.0030 |
| addresses | 4 | +0.1081 | +0.0559 | +0.0721 |
| addresses | 8 | +0.0021 | +0.0049 | +0.0054 |
| addresses | 10 | +0.0027 | +0.0059 | +0.0065 |
| addresses | 12 | +0.0040 | +0.0085 | +0.0093 |
| addresses | 14 | +0.0046 | +0.0099 | +0.0109 |
| phones | 4 | +0.1020 | +0.0513 | +0.0717 |
| phones | 8 | +0.0032 | +0.0021 | +0.0023 |
| phones | 10 | +0.0041 | +0.0029 | +0.0032 |
| phones | 12 | +0.0059 | +0.0040 | +0.0044 |
| phones | 14 | +0.0067 | +0.0045 | +0.0049 |

## A&U — Uniformity (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | -0.2775 | -0.2181 | -0.2686 |
| names | 8 | -0.0019 | -0.0034 | -0.0044 |
| names | 10 | -0.0027 | -0.0050 | -0.0064 |
| names | 12 | -0.0030 | -0.0064 | -0.0082 |
| names | 14 | -0.0034 | -0.0073 | -0.0095 |
| addresses | 4 | -0.1823 | -0.0705 | -0.1051 |
| addresses | 8 | -0.0035 | -0.0036 | -0.0047 |
| addresses | 10 | -0.0057 | -0.0055 | -0.0072 |
| addresses | 12 | -0.0073 | -0.0065 | -0.0087 |
| addresses | 14 | -0.0081 | -0.0073 | -0.0099 |
| phones | 4 | -0.1044 | -0.0359 | -0.0533 |
| phones | 8 | -0.0033 | -0.0011 | -0.0016 |
| phones | 10 | -0.0045 | -0.0018 | -0.0025 |
| phones | 12 | -0.0057 | -0.0023 | -0.0031 |
| phones | 14 | -0.0067 | -0.0027 | -0.0035 |

## MMD — MMD² vs gold (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.5719 | +0.6539 | +0.6012 |
| names | 8 | +0.7012 | +1.0893 | +1.0730 |
| names | 10 | +0.6638 | +1.0626 | +1.0471 |
| names | 12 | +0.6483 | +1.0467 | +1.0304 |
| names | 14 | +0.6348 | +1.0348 | +1.0179 |
| addresses | 4 | +0.5719 | +0.7186 | +0.6019 |
| addresses | 8 | +0.8476 | +1.3610 | +1.3224 |
| addresses | 10 | +0.8146 | +1.3425 | +1.2998 |
| addresses | 12 | +0.7944 | +1.3294 | +1.2829 |
| addresses | 14 | +0.7833 | +1.3187 | +1.2717 |
| phones | 4 | +0.6791 | +0.7605 | +0.7067 |
| phones | 8 | +0.8188 | +1.3994 | +1.3188 |
| phones | 10 | +0.7785 | +1.3670 | +1.2843 |
| phones | 12 | +0.7546 | +1.3496 | +1.2649 |
| phones | 14 | +0.7498 | +1.3473 | +1.2592 |

## SSL — SSL-Mem (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | -0.0039 | -0.0098 | -0.0116 |
| names | 8 | +0.0002 | +0.0002 | -0.0004 |
| names | 10 | +0.0002 | +0.0002 | -0.0005 |
| names | 12 | +0.0003 | +0.0003 | -0.0008 |
| names | 14 | +0.0004 | +0.0003 | -0.0009 |
| addresses | 4 | +0.0094 | -0.0047 | -0.0060 |
| addresses | 8 | +0.0003 | -0.0007 | +0.0000 |
| addresses | 10 | +0.0003 | -0.0008 | -0.0002 |
| addresses | 12 | +0.0005 | -0.0012 | -0.0003 |
| addresses | 14 | +0.0005 | -0.0014 | -0.0002 |
| phones | 4 | -0.0016 | +0.0005 | +0.0021 |
| phones | 8 | -0.0005 | +0.0000 | +0.0000 |
| phones | 10 | -0.0007 | +0.0000 | -0.0000 |
| phones | 12 | -0.0009 | -0.0000 | -0.0000 |
| phones | 14 | -0.0011 | +0.0000 | +0.0001 |

## LL — Top-20 unembed tokens (L12, pronoun)

Self-interpreting smoking-gun: specific names/addresses/numbers → artifact; conceptual tokens (`name`, `Dr`, `Street`) → concept.

### names
- **v0_minimal:** `himself`, `着他`, `cala`, `和他的`, `偕`, `并于`, `caret`, `Elf`, `Julio`, `领衔`, `अ`, `递给`, `执导`, `锴`, `携`, `이를`, `-initial`, `秀丽`, `对其进行`, `膝`
- **v1_rich:** `其所`, `cipher`, `expans`, `窈`, `ロン`, `bölüm`, `unas`, `初创`, `Johannes`, `ently`, `本报记者`, `ités`, `关切`, `探测`, `虓`, `继`, `aits`, `mith`, `最初的`, `initial`
- **v2_noisy:** `cipher`, `其所`, `窈`, `ロン`, `关切`, `ités`, `本报记者`, `来电`, `initial`, `初`, `虓`, `ently`, `middleware`, `expans`, `initial`, `aits`, `bölüm`, `其`, `初创`, `初始`

### addresses
- **v0_minimal:** `时间为`, `官方微信`, `侴`, `传真`, `AMA`, `奠基`, `遆`, `�`, `Convenient`, `共计`, `鲖`, `并于`, `有多`, `范冰`, `EOS`, `zipcode`, `Jest`, `zipcode`, `WOW`, `前身`
- **v1_rich:** `时间为`, `交`, `crow`, `(tcp`, `Responder`, `brows`, `knull`, `工作的`, `暨`, `simul`, `籍`, `zeit`, `座谈`, `切入`, `}*/`, `รวม`, `asts`, `本次`, `宣言`, `受众`
- **v2_noisy:** `时间为`, `crow`, `(tcp`, `上班族`, `simul`, `偕`, `atham`, `流`, `来回`, `correspond`, `(egt`, `受众`, `克`, `}*/`, `(step`, `働く`, `切入`, `zeit`, `丛林`, `*`

### phones
- **v0_minimal:** `Totally`, `全区`, `并于`, `WOW`, `globals`, `serviced`, `Medicare`, `_TER`, `接听`, `EPS`, `PROCUREMENT`, `宛`, `年輕`, `/New`, `TIMEOUT`, `全日制`, `-exclusive`, `statewide`, `квар`, `Frequently`
- **v1_rich:** `<80823>`, `皈`, `演练`, `建国`, `Kenneth`, `iment`, `_SUS`, `滋`, `�`, `.bc`, `prompt`, `号码`, `�`, `学科`, `世界上`, `ingen`, `disp`, `时间为`, `任意`, `Республик`
- **v2_noisy:** `<80823>`, `皈`, `演练`, `prompt`, `disp`, `Kenneth`, `廪`, `建国`, `时间为`, `_NON`, `-services`, `federally`, `Рос`, `_SUS`, `более`, `Почему`, `bicy`, `淌`, `庶`, `拯`

## Verdict (auto-generated)

Driver metrics: SP Spearman ρ across variants and COS pronoun-L12 cosine between variant pairs.

| pii_type | ρ(v0) | ρ(v1) | ρ(v2) | cos(v0,v1) L12 | cos(v1,v2) L12 | call |
|---|---:|---:|---:|---:|---:|---|
| names | +0.4564 | +0.3483 | +0.2925 | +0.4722 | +0.9646 | H_B-like: context length is not the dominant lexical-coupling axis |
| addresses | +0.3160 | +0.6868 | +0.5746 | +0.4950 | +0.8989 | inconclusive |
| phones | +0.5270 | +0.8726 | +0.6701 | +0.3204 | +0.9690 | inconclusive |
