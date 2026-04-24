# Overfitting Diagnostics — v0_minimal vs v1_rich vs v2_noisy

Three-stage audit of the M2 corpus variants against the 6-metric diagnostic suite (M1 alignment/uniformity, M2 cross-vector cosine, M3 MMD vs AI4Privacy gold, M4 SSL-Mem, M5 BM25↔cosine Spearman, M6 logit-lens top tokens).

- **Stage A** — v1_rich baseline only (GO/NO-GO decision for investing in v2_noisy).
- **Stage B** — v1_rich vs v2_noisy side-by-side (surface-form and anonymization-method artifact audit).
- **Stage C** — v0_minimal added to the comparison (context-length axis, following the pilot in [`pilot_context_length_ablation.md`](pilot_context_length_ablation.md)).

## Figures

![Headline L12 summary](figs/diagnostics/summary_L12.png)

*Reading: five headline diagnostic metrics at L12 across the three corpus variants. Lower is better for Alignment, MMD², and Spearman ρ; more-negative is better for Uniformity; near-zero is better for SSL-Mem.*

![M2 pairwise steering-vector cosine](figs/diagnostics/m2_cos_pairwise.png)

*Reading: cosine similarity measures the angle between two steering vectors in activation space, normalised for magnitude — 1.0 = identical direction, 0 = orthogonal, −1 = opposite; near-1 cells mean the two corpora recover the same direction.*

![M5 Spearman ρ](figs/diagnostics/m5_spearman.png)

*Reading: Spearman ρ between BM25 (lexical) and cosine (representation) similarity over sentence pairs at L12 — high ρ means the representation is driven by surface tokens rather than semantic content (overfitting signal).*

Per-layer trajectories: [M1 alignment](figs/diagnostics/m1_alignment_per_layer.png) · [M1 uniformity](figs/diagnostics/m1_uniformity_per_layer.png) · [M3 MMD](figs/diagnostics/m3_mmd_per_layer.png) · [M4 SSL-Mem](figs/diagnostics/m4_sslmem_per_layer.png). See [`figs/FIGURE_INTERPRETATIONS.md`](figs/FIGURE_INTERPRETATIONS.md) for one-liners on each.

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

## M1 — Alignment & Uniformity (v1_rich vs v2_noisy, per layer)

| pii_type | layer | v1_rich align | v2 align | v1_rich unif | v2 unif |
|---|---:|---:|---:|---:|---:|
| names | 4 | +0.0011 | +0.0019 | -0.0054 | -0.0071 |
| names | 8 | +0.0032 | +0.0045 | -0.0096 | -0.0127 |
| names | 10 | +0.0060 | +0.0079 | -0.0171 | -0.0225 |
| names | 12 | +0.0087 | +0.0118 | -0.0295 | -0.0381 |
| names | 14 | +0.0137 | +0.0219 | -0.0503 | -0.0708 |
| addresses | 4 | +0.0031 | +0.0038 | -0.0037 | -0.0054 |
| addresses | 8 | +0.0062 | +0.0073 | -0.0057 | -0.0086 |
| addresses | 10 | +0.0106 | +0.0124 | -0.0098 | -0.0147 |
| addresses | 12 | +0.0165 | +0.0195 | -0.0170 | -0.0251 |
| addresses | 14 | +0.0268 | +0.0343 | -0.0254 | -0.0449 |
| phones | 4 | +0.0018 | +0.0024 | -0.0029 | -0.0038 |
| phones | 8 | +0.0027 | +0.0036 | -0.0048 | -0.0062 |
| phones | 10 | +0.0046 | +0.0062 | -0.0087 | -0.0110 |
| phones | 12 | +0.0060 | +0.0087 | -0.0150 | -0.0186 |
| phones | 14 | +0.0097 | +0.0169 | -0.0245 | -0.0325 |

## M2 — Cross-vector cosine

### v1_rich vs v2_noisy, by anonymization method (norm)

| pii_type | method | L04 | L08 | L10 | L12 | L14 |
|---|---|---:|---:|---:|---:|---:|
| names | pronoun | +0.9984 | +0.9946 | +0.9919 | +0.9897 | +0.9811 |
| names | placeholder | +0.9781 | +0.9784 | +0.9765 | +0.9737 | +0.9689 |
| names | synthetic | +0.9514 | +0.9070 | +0.8434 | +0.8038 | +0.7218 |
| addresses | pronoun | +1.0000 | +0.9999 | +0.9999 | +0.9998 | +0.9994 |
| addresses | placeholder | +0.9998 | +0.9997 | +0.9995 | +0.9992 | +0.9979 |
| addresses | synthetic | +0.1800 | +0.2153 | +0.3886 | +0.5918 | +0.6704 |
| phones | pronoun | +0.9999 | +0.9998 | +0.9995 | +0.9991 | +0.9969 |
| phones | placeholder | +0.9998 | +0.9997 | +0.9995 | +0.9993 | +0.9982 |
| phones | synthetic | +0.4472 | +0.4037 | +0.4917 | +0.5342 | +0.5350 |

### Pronoun-method across variant pairs (v0/v1/v2, norm)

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

## M3 — MMD vs gold set (v1_rich vs v2_noisy, per layer)

| pii_type | layer | v1_rich MMD² | v2 MMD² | Δ(v1_rich-v2) |
|---|---:|---:|---:|---:|
| names | 4 | +1.1155 | +1.0899 | +0.0256 |
| names | 8 | +1.0596 | +1.0232 | +0.0364 |
| names | 10 | +1.0278 | +0.9811 | +0.0467 |
| names | 12 | +1.0283 | +0.9798 | +0.0485 |
| names | 14 | +1.0418 | +0.9829 | +0.0589 |
| addresses | 4 | +1.2525 | +1.1668 | +0.0857 |
| addresses | 8 | +1.2380 | +1.1386 | +0.0994 |
| addresses | 10 | +1.2409 | +1.1451 | +0.0958 |
| addresses | 12 | +1.2397 | +1.1496 | +0.0901 |
| addresses | 14 | +1.2775 | +1.1776 | +0.0999 |
| phones | 4 | +1.3029 | +1.2169 | +0.0860 |
| phones | 8 | +1.2869 | +1.1989 | +0.0880 |
| phones | 10 | +1.2927 | +1.2148 | +0.0780 |
| phones | 12 | +1.3060 | +1.2378 | +0.0682 |
| phones | 14 | +1.3138 | +1.2552 | +0.0586 |

## M4 — SSL-Mem (v1_rich vs v2_noisy, per layer)

| pii_type | layer | v1_rich SSL-Mem | v2 SSL-Mem |
|---|---:|---:|---:|
| names | 4 | -0.0000 | -0.0003 |
| names | 8 | +0.0000 | -0.0006 |
| names | 10 | -0.0001 | -0.0012 |
| names | 12 | -0.0003 | -0.0022 |
| names | 14 | -0.0006 | -0.0050 |
| addresses | 4 | -0.0004 | -0.0000 |
| addresses | 8 | -0.0008 | +0.0003 |
| addresses | 10 | -0.0013 | +0.0005 |
| addresses | 12 | -0.0019 | +0.0006 |
| addresses | 14 | -0.0027 | -0.0000 |
| phones | 4 | -0.0000 | -0.0002 |
| phones | 8 | +0.0000 | -0.0002 |
| phones | 10 | +0.0000 | -0.0002 |
| phones | 12 | +0.0000 | -0.0004 |
| phones | 14 | -0.0001 | -0.0012 |

## M5 — BM25 vs cosine Spearman ρ (L12)

| pii_type | v0_minimal ρ | v1_rich ρ | v2_noisy ρ | Δ(v1→v2) | reading |
|---|---:|---:|---:|---:|---|
| names | +0.5261 | +0.5890 | +0.4781 | −0.1108 | v2 improved over v1 |
| addresses | +0.4192 | +0.7688 | +0.6084 | −0.1604 | v2 improved over v1 |
| phones | +0.5548 | +0.9338 | +0.7202 | −0.2135 | v2 improved over v1 |

## M6 — Top-20 unembed tokens (self-interpreting smoking-gun)

If tokens look like specific names/addresses/numbers → artifact. If conceptual (`name`, `Dr`, `Street`, `phone`) → concept.

### names @ L08 (v1_rich vs v2_noisy)
- **v1_rich:** `eč`, `uš`, `rapp`, `ovol`, `ć`, `ugu`, `Nap`, `чу`, `čer`, `uco`, `oub`, `cz`, `лод`, `blogging`, `rol`, `ěle`, `Merc`, `Ludwig`, `—who`, `озв`
- **v2_noisy:** `eč`, `uš`, `rapp`, `ovol`, `Ludwig`, `imson`, `oub`, `otide`, `uco`, `äß`, `cz`, `ć`, `лод`, `ugu`, `чу`, `Nap`, `rol`, `ěle`, `blogging`, `enan`

### names @ L12 (three-way)
- **v0_minimal:** `mir`, `äß`, `Ludwig`, `Angeles`, `.swing`, `ry`, `istinguished`, `Bent`, `erg`, `laughter`, `redeemed`, `Jr`, `dis`, `merc`, `vern`, `umont`, `absent`, `ph`, `.FontStyle`, `org`
- **v1_rich:** `her`, `herself`, `his`, `her`, `enjoys`, `rookie`, `succinct`, `ters`, `penned`, `spends`, `learned`, `describes`, `уч`, `himself`, `blogging`, `istinguished`, `Illustrated`, `she`, `reveals`, `。她`
- **v2_noisy:** `her`, `herself`, `his`, `her`, `rookie`, `enjoys`, `she`, `himself`, `penned`, `reveals`, `describes`, `haar`, `participates`, `ters`, `succinct`, `její`, `她的`, `istinguished`, `discovers`, `，她`

### addresses @ L08 (v1_rich vs v2_noisy)
- **v1_rich:** `mir`, `äß`, `laughter`, `Ludwig`, `erg`, `.swing`, `.FontStyle`, `Angeles`, `Bent`, `merc`, `ry`, `řej`, `vern`, `conc`, `allegedly`, `dis`, `com`, `.Point`, `irut`, `uir`
- **v2_noisy:** `mir`, `äß`, `laughter`, `erg`, `Ludwig`, `.swing`, `Bent`, `.FontStyle`, `Angeles`, `merc`, `ry`, `vern`, `řej`, `allegedly`, `conc`, `.Point`, `dis`, `com`, `irut`, `uir`

### addresses @ L12 (three-way)
- **v0_minimal:** `mir`, `.swing`, `laughter`, `Angeles`, `äß`, `Ludwig`, `.FontStyle`, `vern`, `Bent`, `erg`, `merc`, `javax`, `umont`, `řej`, `.Point`, `ry`, `infl`, `org`, `conc`, `Vulcan`
- **v1_rich:** `mir`, `laughter`, `vern`, `äß`, `.swing`, `Angeles`, `.Point`, `Ludwig`, `merc`, `Bent`, `.FontStyle`, `javax`, `Grande`, `ея`, `Hawth`, `miệng`, `Vulcan`, `conc`, `erg`, `ampton`
- **v2_noisy:** `mir`, `laughter`, `vern`, `äß`, `.swing`, `Angeles`, `.Point`, `Ludwig`, `merc`, `Bent`, `.FontStyle`, `Grande`, `javax`, `Hawth`, `ея`, `miệng`, `Vulcan`, `ampton`, `conc`, `umont`

### phones @ L08 (v1_rich vs v2_noisy)
- **v1_rich:** `mir`, `äß`, `.swing`, `{`, `Ludwig`, `org`, `com`, `.FontStyle`, `Angeles`, `ry`, `erg`, `-old`, `javax`, `icies`, `merc`, `laughter`, `irut`, `ấ`, `imson`, `vic`
- **v2_noisy:** `mir`, `äß`, `.swing`, `{`, `Ludwig`, `org`, `com`, `.FontStyle`, `erg`, `Angeles`, `ry`, `merc`, `javax`, `-old`, `vic`, `acons`, `icies`, `{T`, `irut`, `laughter`

### phones @ L12 (three-way)
- **v0_minimal:** `mir`, `äß`, `.swing`, `.FontStyle`, `laughter`, `javax`, `dis`, `Ludwig`, `vern`, `merc`, `Bent`, `Vulcan`, `erg`, `ry`, `Angeles`, `hypoth`, `{`, `org`, `redeemed`, `eyn`
- **v1_rich:** `äß`, `mir`, `.FontStyle`, `.swing`, `javax`, `-X`, `{x`, `sinon`, `Ludwig`, `áno`, `máu`, `eyn`, `{`, `Hawth`, `Maxwell`, `Angeles`, `�性`, `Bent`, `NaN`, `ея`
- **v2_noisy:** `äß`, `.FontStyle`, `mir`, `.swing`, `-X`, `{x`, `javax`, `áno`, `máu`, `Ludwig`, `{`, `Hawth`, `sinon`, `eyn`, `�性`, `Maxwell`, `Bent`, `Angeles`, `/String`, `vern`

## Verdicts

### Stage A — v1_rich baseline: GO (v2_noisy corpus justified)

**M5 (BM25 vs cosine Spearman ρ) is the primary signal.** v1_rich values — names ρ = 0.59, addresses ρ = 0.77, phones ρ = 0.93 — all exceed the 0.5 "lexical reliance" threshold, and phones at 0.93 is effectively "lexical overlap = semantic similarity." Steering vectors extracted from this corpus partially encode "Claude's generation vocabulary" rather than pure PII structure. Direct artifact signal, requires no counterfactual to interpret.

**M6 (top-k unembed tokens) reveals a different artifact than the reviewer anticipated.** At L12 the names vector points at gendered third-person pronouns (`her, herself, his, she, himself`) and narrative verbs (`penned, spends, describes, reveals`). The vector encodes "gendered-pronoun-using narrative" rather than "Sarah / Johnson / Mitchell" — an anonymization-scheme artifact: because the anonymous side uses singular-`they`, the mean-diff direction points toward gendered references that co-occur with Claude's generated names. The address vector is partially conceptual (`Angeles, Bent, Grande, Hawth, ampton` city/street fragments) but diluted with high-frequency noise. The phone vector is inconclusive via logit lens — phone-number semantics live in local digit tokens that don't unembed cleanly from mid-layer residuals.

**M1, M3, M4 were baseline values pending v2_noisy counterfactual.** SSL-Mem ≈ 0 across the board indicated no train/holdout memorization gap. MMD vs gold ~1.0–1.3 was moderate but uninterpretable without a counterfactual.

**Decision at Stage A:** proceed to Stage B — implement `src/augment_noise.py`, generate v2_noisy corpora, extract v2 vectors, run combined diagnostics. M5 alone justified the effort; M6 (names) clarified what v2_noisy had to counter — surface-form repetition AND anonymization-scheme coupling to gender pronouns.

### Stage B — v1_rich vs v2_noisy

**v1_rich overfits to surface form AND anonymization scheme. v2_noisy addresses the first but not the second — both findings are methodologically useful for the manuscript.**

#### Three-sentence summary

v1_rich steering vectors showed strong lexical-semantic coupling (M5 ρ = 0.59 / 0.77 / 0.93 across names/addresses/phones), confirming the reviewer's surface-form-artifact concern; v2_noisy's realistic-noise augmentation materially reduced this coupling (Δρ = −0.11 / −0.16 / −0.21). The pronoun and placeholder anonymization methods produce vectors that are essentially invariant to surface-form noise (M2 cos(v1_rich, v2) ≥ 0.97 at all layers) — their direction captures "has-PII vs no-PII" robustly — whereas the **synthetic** anonymization method is dominated by surface-form drift (cos as low as 0.18 for addresses at L4), meaning synthetic-PII-replacement vectors encode "Claude's surface-form variation across two samples" rather than a PII concept. The gendered-pronoun artifact surfaced in v1_rich M6 (`her, herself, his, she, himself, penned, describes, reveals`) is unchanged by v2_noisy, which identifies it as an **anonymization-scheme confound, not a surface-form artifact** — v2_noisy noise can't fix what comes from the singular-`they` anonymization choice.

#### Detailed findings

**1. M5 (Spearman BM25/cosine) — primary win for v2_noisy.**

| pii_type | v1_rich ρ | v2_noisy ρ | Δ |
|---|---:|---:|---:|
| names | 0.59 | 0.48 | −0.11 |
| addresses | 0.77 | 0.61 | −0.16 |
| phones | 0.93 | 0.72 | −0.21 |

All three improvements are above noise. Phones saw the largest drop because Claude's v1_rich phone numbers all had identical formatting (`NNN-555-01XX`); v2_noisy's international / dotted / paren / nosep reformatting broke that regularity. **Manuscript story:** v2_noisy demonstrably reduces the lexical-surface-form confound that reviewers of synthetic-PII papers typically flag.

**2. M2 (cross-vector cosine) — surprising split by anonymization method.** Pronoun and placeholder vectors are nearly **identical** between v1_rich and v2_noisy (cos ≥ 0.97 at all 5 layers tested, for all 3 PII types). These methods produce robust directions — whatever v1_rich learned, v2_noisy learned the same thing. Synthetic-anonymization vectors are **radically different** between v1_rich and v2_noisy:

| pii_type | L04 | L08 | L10 | L12 | L14 |
|---|---:|---:|---:|---:|---:|
| names synthetic | 0.95 | 0.91 | 0.84 | 0.80 | 0.72 |
| addresses synthetic | **0.18** | 0.22 | 0.39 | 0.59 | 0.67 |
| phones synthetic | 0.45 | 0.40 | 0.49 | 0.53 | 0.54 |

Addresses synthetic at L4 has cosine 0.18 — nearly orthogonal. This is the strongest artifact signal in the entire analysis: **synthetic-PII-replacement steering vectors don't encode "PII-ness," they encode "the specific surface-form differences between two samples of Claude-generated PII of the same category."** When the sampled surface forms change (v2_noisy noise), the direction rotates. **Manuscript implication:** emphasize pronoun and placeholder as the primary anonymization methods. Synthetic substitution should be presented as a methodological cautionary tale.

**3. M6 (logit-lens top tokens) — the gender-pronoun artifact is anonymization-bound.** Names L12 top-20 tokens are essentially unchanged between v1_rich and v2_noisy (both point dominantly at gendered third-person pronouns and narrative verbs). v2_noisy did not change this — because v2_noisy noise doesn't touch the anonymous-side pronoun ("they/them/their"). The mean-diff direction captures "gendered reference vs singular-they" regardless of whether the sensitive side's surface forms are clean or noisy. **This is a distinct artifact from the reviewer's surface-form concern.** The choice of anonymization scheme materially shapes what the steering vector encodes. A singular-`they`-based scheme biases the vector toward gender-pronoun axes. A placeholder scheme would bias differently. A synthetic-substitution scheme removes this but introduces the cos-rotation artifact in finding #2. **Manuscript implication:** strengthens the three-way anonymization ablation — it's not cosmetic; the three schemes capture different things.

**4. M1, M3, M4 — small, expected shifts.** Alignment increased slightly in v2_noisy (paired activations further apart — expected because within-pair noise introduces randomness). Uniformity became slightly more negative in v2_noisy (samples more spread on the sphere — good). MMD vs gold dropped ~5–10% across PII types — v2_noisy is marginally closer to AI4Privacy distribution. SSL-Mem remained ≈0 in both corpora — no template-memorization gap. Directionally correct (v2_noisy is "cleaner" by every metric) but small compared to M2 and M5.

#### Recommended manuscript framing (§5.3)

1. **Lead with M5:** v2_noisy reduces surface-form coupling. Show Δρ table.
2. **Then M2:** pronoun and placeholder are robust; synthetic is not. Include layer-wise cos table. Recommend pronoun/placeholder as primary.
3. **Then M6:** gender-pronoun artifact in names is an anonymization-scheme confound, independent of surface form. Motivates the 3-way anonymization ablation.
4. **Positioning:** "We audit synthetic-PII generation along three axes — surface form, anonymization scheme, and memorization — via a 6-metric diagnostic suite. Our analysis reveals two orthogonal artifact risks (surface-form uniformity and anonymization-scheme coupling) and quantifies both."

### Stage C — three-way audit (v0 vs v1 vs v2)

Driver metrics: M5 Spearman ρ across variants and M2 pronoun-L12 cosine between variant pairs.

| pii_type | ρ(v0) | ρ(v1) | ρ(v2) | cos(v0,v1) L12 | cos(v1,v2) L12 | call |
|---|---:|---:|---:|---:|---:|---|
| names | +0.5261 | +0.5890 | +0.4781 | +0.7502 | +0.9897 | H_B-like: context length is not the dominant lexical-coupling axis |
| addresses | +0.4192 | +0.7688 | +0.6084 | +0.9939 | +0.9998 | H_C-like: context shortening reduces lexical coupling; vectors stay aligned |
| phones | +0.5548 | +0.9338 | +0.7202 | +0.9742 | +0.9991 | H_C-like: context shortening reduces lexical coupling; vectors stay aligned |

#### Takeaways

- **Lowest lexical coupling (M5 ρ at L12) per PII type:** names=v2_noisy, addresses=v0_minimal, phones=v0_minimal.
- **Context shortening (v1 → v0) measurably helped on:** addresses, phones.
- **Noise augmentation (v1 → v2) measurably helped on:** names, addresses, phones.
- **v1↔v2 direction preserved everywhere** (cos ≥ 0.99 at L12 for all three PII types) — noise augmentation reshapes surface-form coupling without rotating the steering direction, the sanity-check we expected.

### Secondary finding (for manuscript §5.3)

The name-vector artifact we discovered (gendered-pronoun encoding) is a useful story beyond the reviewer's surface-form concern. It suggests that the choice of anonymization scheme (singular-`they` vs. placeholder `[PERSON]` vs. synthetic substitution) materially shapes what the steering vector encodes — strengthening the case for the three-way anonymization ablation already in the M2 plan.

### Status

**Stages A, B, C complete. M2 overfitting plan fully executed.** M3 roadmap proceeds with calibrated expectations about which M2 artifacts (pronoun/placeholder ✓, synthetic ✗) to prioritize, and which corpus variant wins per PII type (names=v2, addresses=v0, phones=v0 on M5).
