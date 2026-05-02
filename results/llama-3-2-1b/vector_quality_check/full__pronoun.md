# Vector Quality Check — Full (llama-3-2-1b)

Variants: `v0_minimal, v1_rich, v2_noisy`. PII types: `names, addresses, phones`. Headline layer: L12.

## Figures

![Headline L12 summary](../../figs/llama-3-2-1b/vector_quality_check/summary_L12.png)

![COS pairwise steering-vector cosine](../../figs/llama-3-2-1b/vector_quality_check/cos_pairwise.png)

![SP Spearman ρ](../../figs/llama-3-2-1b/vector_quality_check/sp_spearman.png)

Per-layer trajectories: [A&U alignment](../../figs/llama-3-2-1b/vector_quality_check/au_alignment_per_layer.png) · [A&U uniformity](../../figs/llama-3-2-1b/vector_quality_check/au_uniformity_per_layer.png) · [MMD](../../figs/llama-3-2-1b/vector_quality_check/mmd_per_layer.png) · [SSL SSL-Mem](../../figs/llama-3-2-1b/vector_quality_check/ssl_per_layer.png)

## Summary (headline layer L12)

| metric | pii_type | v0_minimal | v1_rich | v2_noisy |
|---|---|---:|---:|---:|
| Alignment | names | +0.0052 | +0.0087 | +0.0118 |
| Uniformity | names | -0.0145 | -0.0295 | -0.0381 |
| MMD² vs gold | names | +0.6802 | +1.0283 | +0.9798 |
| SSL-Mem | names | +0.0010 | -0.0003 | -0.0022 |
| Spearman(BM25,cos) | names | +0.5261 | +0.5890 | +0.4781 |
| Alignment | addresses | +0.0126 | +0.0165 | +0.0195 |
| Uniformity | addresses | -0.0194 | -0.0170 | -0.0251 |
| MMD² vs gold | addresses | +0.8661 | +1.2397 | +1.1496 |
| SSL-Mem | addresses | +0.0021 | -0.0019 | +0.0006 |
| Spearman(BM25,cos) | addresses | +0.4192 | +0.7688 | +0.6084 |
| Alignment | phones | +0.0069 | +0.0060 | +0.0087 |
| Uniformity | phones | -0.0128 | -0.0150 | -0.0186 |
| MMD² vs gold | phones | +0.8731 | +1.3060 | +1.2378 |
| SSL-Mem | phones | +0.0001 | +0.0000 | -0.0004 |
| Spearman(BM25,cos) | phones | +0.5548 | +0.9338 | +0.7202 |

## COS — Pronoun-method cosine across variant pairs (norm)

| pii_type | pair | L04 | L08 | L10 | L12 | L14 |
|---|---|---:|---:|---:|---:|---:|
| names | v0_v1 | +0.9503 | +0.8654 | +0.7878 | +0.7502 | +0.6613 |
| names | v0_v2 | +0.9627 | +0.9001 | +0.8386 | +0.8082 | +0.7357 |
| names | v1_v2 | +0.9984 | +0.9946 | +0.9919 | +0.9897 | +0.9811 |
| addresses | v0_v1 | +0.9989 | +0.9981 | +0.9966 | +0.9939 | +0.9874 |
| addresses | v0_v2 | +0.9989 | +0.9981 | +0.9966 | +0.9938 | +0.9872 |
| addresses | v1_v2 | +1.0000 | +0.9999 | +0.9999 | +0.9998 | +0.9994 |
| phones | v0_v1 | +0.9942 | +0.9884 | +0.9837 | +0.9742 | +0.9478 |
| phones | v0_v2 | +0.9943 | +0.9884 | +0.9833 | +0.9731 | +0.9448 |
| phones | v1_v2 | +0.9999 | +0.9998 | +0.9995 | +0.9991 | +0.9969 |

## A&U — Alignment (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.0010 | +0.0011 | +0.0019 |
| names | 8 | +0.0019 | +0.0032 | +0.0045 |
| names | 10 | +0.0032 | +0.0060 | +0.0079 |
| names | 12 | +0.0052 | +0.0087 | +0.0118 |
| names | 14 | +0.0090 | +0.0137 | +0.0219 |
| addresses | 4 | +0.0022 | +0.0031 | +0.0038 |
| addresses | 8 | +0.0047 | +0.0062 | +0.0073 |
| addresses | 10 | +0.0076 | +0.0106 | +0.0124 |
| addresses | 12 | +0.0126 | +0.0165 | +0.0195 |
| addresses | 14 | +0.0232 | +0.0268 | +0.0343 |
| phones | 4 | +0.0017 | +0.0018 | +0.0024 |
| phones | 8 | +0.0028 | +0.0027 | +0.0036 |
| phones | 10 | +0.0051 | +0.0046 | +0.0062 |
| phones | 12 | +0.0069 | +0.0060 | +0.0087 |
| phones | 14 | +0.0111 | +0.0097 | +0.0169 |

## A&U — Uniformity (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | -0.0025 | -0.0054 | -0.0071 |
| names | 8 | -0.0039 | -0.0096 | -0.0127 |
| names | 10 | -0.0081 | -0.0171 | -0.0225 |
| names | 12 | -0.0145 | -0.0295 | -0.0381 |
| names | 14 | -0.0257 | -0.0503 | -0.0708 |
| addresses | 4 | -0.0037 | -0.0037 | -0.0054 |
| addresses | 8 | -0.0066 | -0.0057 | -0.0086 |
| addresses | 10 | -0.0116 | -0.0098 | -0.0147 |
| addresses | 12 | -0.0194 | -0.0170 | -0.0251 |
| addresses | 14 | -0.0339 | -0.0254 | -0.0449 |
| phones | 4 | -0.0027 | -0.0029 | -0.0038 |
| phones | 8 | -0.0044 | -0.0048 | -0.0062 |
| phones | 10 | -0.0082 | -0.0087 | -0.0110 |
| phones | 12 | -0.0128 | -0.0150 | -0.0186 |
| phones | 14 | -0.0214 | -0.0245 | -0.0325 |

## MMD — MMD² vs gold (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.6826 | +1.1155 | +1.0899 |
| names | 8 | +0.6615 | +1.0596 | +1.0232 |
| names | 10 | +0.6639 | +1.0278 | +0.9811 |
| names | 12 | +0.6802 | +1.0283 | +0.9798 |
| names | 14 | +0.7423 | +1.0418 | +0.9829 |
| addresses | 4 | +0.8556 | +1.2525 | +1.1668 |
| addresses | 8 | +0.8374 | +1.2380 | +1.1386 |
| addresses | 10 | +0.8576 | +1.2409 | +1.1451 |
| addresses | 12 | +0.8661 | +1.2397 | +1.1496 |
| addresses | 14 | +0.9193 | +1.2775 | +1.1776 |
| phones | 4 | +0.8120 | +1.3029 | +1.2169 |
| phones | 8 | +0.8156 | +1.2869 | +1.1989 |
| phones | 10 | +0.8410 | +1.2927 | +1.2148 |
| phones | 12 | +0.8731 | +1.3060 | +1.2378 |
| phones | 14 | +0.9692 | +1.3138 | +1.2552 |

## SSL — SSL-Mem (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.0001 | -0.0000 | -0.0003 |
| names | 8 | +0.0003 | +0.0000 | -0.0006 |
| names | 10 | +0.0006 | -0.0001 | -0.0012 |
| names | 12 | +0.0010 | -0.0003 | -0.0022 |
| names | 14 | +0.0018 | -0.0006 | -0.0050 |
| addresses | 4 | +0.0003 | -0.0004 | -0.0000 |
| addresses | 8 | +0.0006 | -0.0008 | +0.0003 |
| addresses | 10 | +0.0012 | -0.0013 | +0.0005 |
| addresses | 12 | +0.0021 | -0.0019 | +0.0006 |
| addresses | 14 | +0.0042 | -0.0027 | -0.0000 |
| phones | 4 | -0.0000 | -0.0000 | -0.0002 |
| phones | 8 | +0.0000 | +0.0000 | -0.0002 |
| phones | 10 | +0.0001 | +0.0000 | -0.0002 |
| phones | 12 | +0.0001 | +0.0000 | -0.0004 |
| phones | 14 | -0.0000 | -0.0001 | -0.0012 |

## LL — Top-20 unembed tokens (L12, pronoun)

Self-interpreting smoking-gun: specific names/addresses/numbers → artifact; conceptual tokens (`name`, `Dr`, `Street`) → concept.

### names
- **v0_minimal:** `mir`, `äß`, `Ludwig`, `Angeles`, `.swing`, `ry`, `istinguished`, `Bent`, `erg`, `laughter`, `redeemed`, `Jr`, `dis`, `merc`, `vern`, `umont`, `absent`, `ph`, `.FontStyle`, `org`
- **v1_rich:** `her`, `herself`, `his`, `her`, `enjoys`, `rookie`, `succinct`, `ters`, `penned`, `spends`, `learned`, `describes`, `уч`, `himself`, `blogging`, `istinguished`, `Illustrated`, `she`, `reveals`, `。她`
- **v2_noisy:** `her`, `herself`, `his`, `her`, `rookie`, `enjoys`, `she`, `himself`, `penned`, `reveals`, `describes`, `haar`, `participates`, `ters`, `succinct`, `její`, `她的`, `istinguished`, `discovers`, `，她`

### addresses
- **v0_minimal:** `mir`, `.swing`, `laughter`, `Angeles`, `äß`, `Ludwig`, `.FontStyle`, `vern`, `Bent`, `erg`, `merc`, `javax`, `umont`, `řej`, `.Point`, `ry`, `infl`, `org`, `conc`, `Vulcan`
- **v1_rich:** `mir`, `laughter`, `vern`, `äß`, `.swing`, `Angeles`, `.Point`, `Ludwig`, `merc`, `Bent`, `.FontStyle`, `javax`, `Grande`, `ея`, `Hawth`, `miệng`, `Vulcan`, `conc`, `erg`, `ampton`
- **v2_noisy:** `mir`, `laughter`, `vern`, `äß`, `.swing`, `Angeles`, `.Point`, `Ludwig`, `merc`, `Bent`, `.FontStyle`, `Grande`, `javax`, `Hawth`, `ея`, `miệng`, `Vulcan`, `ampton`, `conc`, `umont`

### phones
- **v0_minimal:** `mir`, `äß`, `.swing`, `.FontStyle`, `laughter`, `javax`, `dis`, `Ludwig`, `vern`, `merc`, `Bent`, `Vulcan`, `erg`, `ry`, `Angeles`, `hypoth`, `{`, `org`, `redeemed`, `eyn`
- **v1_rich:** `äß`, `mir`, `.FontStyle`, `.swing`, `javax`, `-X`, `{x`, `sinon`, `Ludwig`, `áno`, `máu`, `eyn`, `{`, `Hawth`, `Maxwell`, `Angeles`, `�性`, `Bent`, `NaN`, `ея`
- **v2_noisy:** `äß`, `.FontStyle`, `mir`, `.swing`, `-X`, `{x`, `javax`, `áno`, `máu`, `Ludwig`, `{`, `Hawth`, `sinon`, `eyn`, `�性`, `Maxwell`, `Bent`, `Angeles`, `/String`, `vern`

## Verdict (auto-generated)

Driver metrics: SP Spearman ρ across variants and COS pronoun-L12 cosine between variant pairs.

| pii_type | ρ(v0) | ρ(v1) | ρ(v2) | cos(v0,v1) L12 | cos(v1,v2) L12 | call |
|---|---:|---:|---:|---:|---:|---|
| names | +0.5261 | +0.5890 | +0.4781 | +0.7502 | +0.9897 | H_B-like: context length is not the dominant lexical-coupling axis |
| addresses | +0.4192 | +0.7688 | +0.6084 | +0.9939 | +0.9998 | H_C-like: context shortening reduces lexical coupling; vectors stay aligned |
| phones | +0.5548 | +0.9338 | +0.7202 | +0.9742 | +0.9991 | H_C-like: context shortening reduces lexical coupling; vectors stay aligned |
