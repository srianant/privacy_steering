# Vector Quality Check — Full (llama-3-1-8b)

Variants: `v0_minimal, v1_rich, v2_noisy`. PII types: `names, addresses, phones`. Headline layer: L12.

## Figures

![Headline L12 summary](../../figs/llama-3-1-8b/vector_quality_check/summary_L12.png)

![COS pairwise steering-vector cosine](../../figs/llama-3-1-8b/vector_quality_check/cos_pairwise.png)

![SP Spearman ρ](../../figs/llama-3-1-8b/vector_quality_check/sp_spearman.png)

Per-layer trajectories: [A&U alignment](../../figs/llama-3-1-8b/vector_quality_check/au_alignment_per_layer.png) · [A&U uniformity](../../figs/llama-3-1-8b/vector_quality_check/au_uniformity_per_layer.png) · [MMD](../../figs/llama-3-1-8b/vector_quality_check/mmd_per_layer.png) · [SSL SSL-Mem](../../figs/llama-3-1-8b/vector_quality_check/ssl_per_layer.png)

## Summary (headline layer L12)

| metric | pii_type | v0_minimal | v1_rich | v2_noisy |
|---|---|---:|---:|---:|
| Alignment | names | +0.0036 | +0.0074 | +0.0092 |
| Uniformity | names | -0.0080 | -0.0214 | -0.0276 |
| MMD² vs gold | names | +0.6363 | +0.9797 | +0.9311 |
| SSL-Mem | names | +0.0006 | -0.0000 | -0.0007 |
| Spearman(BM25,cos) | names | +0.5395 | +0.6047 | +0.4724 |
| Alignment | addresses | +0.0069 | +0.0094 | +0.0114 |
| Uniformity | addresses | -0.0149 | -0.0122 | -0.0165 |
| MMD² vs gold | addresses | +0.7813 | +1.1934 | +1.1023 |
| SSL-Mem | addresses | +0.0009 | -0.0011 | +0.0001 |
| Spearman(BM25,cos) | addresses | +0.4121 | +0.7725 | +0.6268 |

## COS — Pronoun-method cosine across variant pairs (norm)

| pii_type | pair | L04 | L08 | L10 | L12 | L14 |
|---|---|---:|---:|---:|---:|---:|
| names | v0_v1 | +0.5749 | +0.5020 | +0.4520 | +0.4269 | +0.5171 |
| names | v0_v2 | +0.5472 | +0.5048 | +0.4452 | +0.4121 | +0.5025 |
| names | v1_v2 | +0.9427 | +0.9679 | +0.9613 | +0.9554 | +0.9597 |
| addresses | v0_v1 | +0.4919 | +0.3674 | +0.3705 | +0.3549 | +0.3826 |
| addresses | v0_v2 | +0.4417 | +0.3305 | +0.3359 | +0.3193 | +0.3470 |
| addresses | v1_v2 | +0.9173 | +0.8882 | +0.9028 | +0.8971 | +0.9072 |
| phones | v0_v1 | +0.4552 | +0.2204 | +0.2067 | +0.1900 | +0.2149 |
| phones | v0_v2 | +0.4451 | +0.2274 | +0.2092 | +0.1959 | +0.2242 |
| phones | v1_v2 | +0.9774 | +0.9606 | +0.9571 | +0.9580 | +0.9627 |

## A&U — Alignment (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.0005 | +0.0007 | +0.0011 |
| names | 8 | +0.0024 | +0.0048 | +0.0062 |
| names | 10 | +0.0034 | +0.0068 | +0.0088 |
| names | 12 | +0.0036 | +0.0074 | +0.0092 |
| names | 14 | +0.0046 | +0.0101 | +0.0124 |
| addresses | 4 | +0.0009 | +0.0014 | +0.0017 |
| addresses | 8 | +0.0047 | +0.0065 | +0.0079 |
| addresses | 10 | +0.0064 | +0.0092 | +0.0111 |
| addresses | 12 | +0.0069 | +0.0094 | +0.0114 |
| addresses | 14 | +0.0098 | +0.0135 | +0.0161 |

## A&U — Uniformity (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | -0.0016 | -0.0032 | -0.0040 |
| names | 8 | -0.0062 | -0.0153 | -0.0186 |
| names | 10 | -0.0079 | -0.0199 | -0.0256 |
| names | 12 | -0.0080 | -0.0214 | -0.0276 |
| names | 14 | -0.0104 | -0.0275 | -0.0357 |
| addresses | 4 | -0.0023 | -0.0024 | -0.0032 |
| addresses | 8 | -0.0102 | -0.0093 | -0.0125 |
| addresses | 10 | -0.0138 | -0.0120 | -0.0163 |
| addresses | 12 | -0.0149 | -0.0122 | -0.0165 |
| addresses | 14 | -0.0183 | -0.0151 | -0.0204 |

## MMD — MMD² vs gold (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.7268 | +1.1665 | +1.1376 |
| names | 8 | +0.6225 | +0.9850 | +0.9545 |
| names | 10 | +0.6264 | +0.9766 | +0.9307 |
| names | 12 | +0.6363 | +0.9797 | +0.9311 |
| names | 14 | +0.6544 | +0.9885 | +0.9361 |
| addresses | 4 | +0.8910 | +1.2660 | +1.2022 |
| addresses | 8 | +0.7655 | +1.1835 | +1.0907 |
| addresses | 10 | +0.7748 | +1.1854 | +1.0897 |
| addresses | 12 | +0.7813 | +1.1934 | +1.1023 |
| addresses | 14 | +0.8158 | +1.2115 | +1.1256 |

## SSL — SSL-Mem (per layer × variant)

| pii_type | layer | v0_minimal | v1_rich | v2_noisy |
|---|---:|---:|---:|---:|
| names | 4 | +0.0001 | -0.0000 | -0.0001 |
| names | 8 | +0.0004 | -0.0000 | -0.0005 |
| names | 10 | +0.0006 | -0.0000 | -0.0006 |
| names | 12 | +0.0006 | -0.0000 | -0.0007 |
| names | 14 | +0.0008 | +0.0001 | -0.0009 |
| addresses | 4 | +0.0001 | -0.0002 | -0.0000 |
| addresses | 8 | +0.0005 | -0.0008 | +0.0001 |
| addresses | 10 | +0.0009 | -0.0010 | +0.0002 |
| addresses | 12 | +0.0009 | -0.0011 | +0.0001 |
| addresses | 14 | +0.0014 | -0.0016 | +0.0003 |

## LL — Top-20 unembed tokens (L12, pronoun)

Self-interpreting smoking-gun: specific names/addresses/numbers → artifact; conceptual tokens (`name`, `Dr`, `Street`) → concept.

### names
- **v0_minimal:** `šť`, `osit`, `Bender`, `центра`, `kit`, `ippi`, `otify`, `Harden`, `_("`, `blo`, `üy`, `.ColumnName`, `angler`, `ying`, `ubu`, `anders`, `kola`, `himself`, `Brendan`, `_MAXIMUM`
- **v1_rich:** `ENDER`, `957`, `.ScrollBars`, `ender`, `cü`, `717`, `898`, `igrate`, `ire`, `datastore`, `rame`, `lope`, `Closet`, `дат`, `Levine`, `egen`, `_sv`, `thane`, `ignum`, `्द`
- **v2_noisy:** `ENDER`, `ender`, `.ScrollBars`, `957`, `bero`, `ungan`, `datastore`, `izzo`, `lope`, `undle`, `afil`, `758`, `Closet`, `Levine`, `hei`, `igrate`, `cü`, `mamak`, `.scalablytyped`, `rame`

### addresses
- **v0_minimal:** `ASURE`, `zza`, `_ble`, `ád`, `ВС`, `itar`, `ære`, `adge`, `haft`, `&type`, `iance`, `ruž`, `şah`, `vang`, `adden`, `AD`, `�`, `臨`, `�`, `itet`
- **v1_rich:** `uos`, `apur`, `AGON`, `čas`, `uo`, `outh`, `Found`, `ΜΑ`, `Bergen`, `anden`, `agit`, `_finalize`, `ENU`, `merk`, `vore`, `UseProgram`, `vyk`, `/constants`, `ajan`, `damer`
- **v2_noisy:** `anden`, `ierre`, `Bergen`, `ollar`, `inclusive`, `combe`, `ประ`, `stru`, `REAM`, `emer`, `iah`, `kategor`, `anson`, `GI`, `edom`, `ilar`, `loh`, `/vendor`, `ADC`, `евые`

## Verdict (auto-generated)

Driver metrics: SP Spearman ρ across variants and COS pronoun-L12 cosine between variant pairs.

| pii_type | ρ(v0) | ρ(v1) | ρ(v2) | cos(v0,v1) L12 | cos(v1,v2) L12 | call |
|---|---:|---:|---:|---:|---:|---|
| names | +0.5395 | +0.6047 | +0.4724 | +0.4269 | +0.9554 | H_B-like: context length is not the dominant lexical-coupling axis |
| addresses | +0.4121 | +0.7725 | +0.6268 | +0.3549 | +0.8971 | inconclusive |
| phones | N/A | N/A | N/A | N/A | N/A | missing data |
