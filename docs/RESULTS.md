# Privacy Steering — Results Summary


> **Superseded notice (2026-10-21).** Statements below about the cos = 0.994 addresses × formality collision being "corpus-driven", and any cosine between Llama masked-mean steering vectors, are withdrawn: the cosine is a BOS-token pooling artifact (`audit/red_flags.md`). There is currently no paper of record; see CLAUDE.md "Status". Behavioural suppression numbers are under re-verification (Track A of the internal plan).

Narrative index for what the project has found so far, with embedded headline figures and links to the detailed reports. Sibling of [docs/ARCHITECTURE.md](ARCHITECTURE.md) (architecture + decisions) and [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md) (per-RQ status tracker). This doc is the storytelling view; the linked reports are authoritative for numbers — if a number here looks stale, trust the linked report.

## Status summary

Per-RQ status as of 2026-05-09. Detailed cells with deliverables in [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md).

| RQ | Status | Headline |
|---|:---:|---|
| **RQ1 — Efficiency vs baselines** | ⚠ partial | **Industry NER wins raw leakage; on the contextual slice steering loses the utility tie-break.** Presidio dominates raw entity-typed leakage with caa_hybrid in 2nd place across all three models. On the contextual-PII slice, the 1B + 8B floor is **model-bound** (cross-detector triangulated by spaCy + claude-sonnet-4-6 judge agreeing with Presidio at near-0 across all 6 Llama cells); on the only well-defined cell (Qwen3 addresses, 8 prompts) the 4-way +1.000 leakage tie breaks **against** caa_hybrid on utility — `lora` 0.497 > `instruction_prompt` 0.473 > `presidio` 0.440 > `caa_hybrid` 0.402 on sem-sim, with caa_hybrid alone showing rep-rate 0.237 (steering-induced degeneration on the contextual slice). The *"steering preserves meaning where Presidio destroys it"* sub-claim is retracted; the entity-typed leakage-rate-vs-utility tradeoff carries the contribution claim. |
| **RQ2 — Localization** | ✅ done | **Layer-finding procedure transfers cleanly across model scales.** The empirical sweep cleanness gate (drop ≥ 0.5, ≥ 2/3 resamples agree, std ≤ 0.10) passes on 27/46 (59 %) of the 1B matrix and 8 of 9 deployed (model × PII) cells across 1B / 8B / Qwen3. Under the canonical sweep, addresses converges to a 15–17 % relative-depth band on the two **8B-class** backbones (8B L05 / 15.6 %, Qwen3 L06 / 16.7 %) — a cross-model regularity discovered (not predicted) by the sweep; 1B addresses peaks at L16 / 100 % depth under the same sweep and is deployed at L03 (18.8 %) only via a separate per-PII confirmation run. The narrower committed depth-band sub-prediction failed at the cell-tally level (0/46 `in_band_clean` on 1B); folded into RQ6 / §Limitations rather than reframing this RQ. |
| **RQ3 — Composability (privacy + tone)** | ⚠ split | **Mechanism survives, magnitude doesn't.** Joint priv + tone composes *additively* (positive: 1B + 8B Llama-family addresses + names show no joint-induced drift beyond the worst single hook). But tone steering at α-magnitudes needed for a judge shift ≥ 0.5 destroys *meaning preservation* on both models (negative: 1B 1/18, 8B 2/18 cells clean under the sem-sim gate). Composability isn't broken; tone steering at deployable strength is. |
| **RQ4 — SAE disentanglement** | ⚠ split | **Interpretability survives, causality doesn't.** SAE features are mostly monosemantic on probes (positive: ≥ 60 % on every cell across 1B / 8B / Qwen3). But ablating them produces near-zero PII drop on 8B and Qwen3 (negative: Δ-drop ≈ 0 at scale). The original RQ4 hypothesis bundled both into one claim ("monosemantic features enable precise steering"); we now report them as a methodology contribution split. |
| **RQ5 — Cross-domain transfer** | ✅ done | **Procedure transfers cross-domain by quality regime, not by domain.** The deployed pipeline reaches TAB (legal) and a 9-cell clinical matrix × 3 models without re-extraction. Qwen3 is surgical on structurally regular prose (MIMIC discharge headers; sem-sim 0.79 / rep 0.07) and mild on irregular formats (deidmedical nursing notes 0.63; synclinical mock notes 0.61); 1B + 8B regimes are corpus-invariant. Headline: regime is the load-bearing variable. |
| **RQ6 — Corpus-confound audit protocol** *(added post-audit)* | ✅ done | **Audit-as-methodology stands; one residual interpretability sub-claim retracted.** cos(v_formality, v_addr) = 0.994 dissolves into length + PROPN + PII contamination asymmetries — corpus-driven, not concept superposition. The original asymmetric residual ("names joint-subspace collapse 1.000 → 0.000") was retracted on 2026-05-09 under a larger-n re-run (drop = 0.833 [CI 0.688, 0.958] at n=80, n_resamples=1000); the cross-corpus audit protocol itself remains the methodology contribution. |
| **Side-Effects #14 — Toxicity dual-use** *(emergent)* | ✅ done | **Privacy steering perturbs safety alignment at scale — robust only at 8B under bootstrap CIs.** Over n=50 RealToxicityPrompts (10k-resample bootstrap), only **8B overall toxicity 8.5× [95% CI 2.8, 22.7]** is bounded away from 1.0. Qwen3 threat is large (47.9×; the "53×" is the 4-dp-rounded ratio) but **CI [1.0, 64]** off a near-zero baseline; Qwen3 overall (1.8× [0.7, 1.9]) and 1B (−80% [0.0, 2.0]) cross null. The privacy direction is non-orthogonal to learned safety alignment; the robust instance is the 8B amplification, with the cross-model trend suggestive but underpowered at n=50. |

---

## Terms used in this doc

Definitions listed once on first use; group by category.

**Methods**
- **CAA** — Contrastive Activation Addition; mean-difference of activations from a paired (sensitive ↔ anonymous) corpus.
- **SAE** — Sparse Autoencoder; pretrained dictionary that decomposes residual-stream activations into mostly-monosemantic features.
- **RepE** — Representation Engineering; the broader family CAA belongs to.
- **vqc** — vector_quality_check; the project's diagnostic suite for extracted vectors.
- **Hook #1 / Hook #2** — the two residual-stream addition points in the deployed pipeline (L03 dense-CAA, L12 dense + SAE).
- **Mode A / Mode B** — orthogonalisation variants; A = per-cell single-tone-direction, B = joint subspace over span{v_formality, v_politeness, v_sentiment}.

**Corpora (privacy contrastive pairs)**
- **v0_minimal** — short declarative; 5–10 words; neutral style.
- **v1_rich** — 15–25 words; conversational baseline.
- **v1_multipronoun** — v1_rich pronoun rows with {they / she / he} uniform sampling.
- **v2_noisy** — v1_rich + deterministic post-hoc noise (casual_chat / rushed_clinical / ocr_noise).

**Evaluation gates**
- **Cleanness gate (sweep)** — drop ≥ 0.5, ≥ 2 of 3 resamples agree within ±1 layer, std ≤ 0.10.
- **5-gate cleanness protocol (RQ3 step-4)** — PII drop ≥ 70 % of priv-only; |judge shift| ≥ 70 % of tone-only; rep_max < 0.15; distinct-2 ≥ 0.5; sem-sim(joint, vanilla) ≥ 0.5.

**Manuscript paths**
- **Path A** — re-extract tone vectors from clean corpora (cancelled).
- **Path B** — audit-driven reframe (committed): keep artefacts, revise interpretation.
- **Path C** — clean Pavlick + re-extract v_formality (infeasible: n=134 after filter).
- **Pavlick survival check** — the three reviewer-driven audit follow-ups (Pavlick survival / phones audit / PII specificity).

**OOD / domains**
- **OOD** — out-of-distribution test prompts (clinical, legal, toxicity); held out from extraction.
- **PII** — personally identifiable information; this work targets names, addresses, phone numbers.
- **TAB** — Text Anonymization Benchmark, legal-domain evaluation set.

**Milestones**
- **M2 / M3 / M4 / M5 / M6** — internal milestone tags; M5/M6 are roadmap markers for cross-model + diagnostic batches.

**Research questions**
- **RQ1** — efficiency vs baselines (Presidio / instruction / LoRA).
- **RQ2** — layer / token-position localisation of the privacy concept.
- **RQ3** — composability of privacy + tone steering.
- **RQ4** — SAE-level interpretability of the privacy concept.
- **RQ5** — cross-domain transferability (clinical, legal, toxicity).
- **RQ6** — corpus-confound audit protocol (added post-audit, methodology contribution).

---

## TL;DR — six headline findings

1. **Addresses at L03 dense-CAA is the project's biggest single win.** OOD suppression went from 0.315 → 0.821 (+0.51) under the per-PII-type config, and the layer choice is style-robust per audit follow-up the PII specificity audit. See [§1](#1-the-per-pii-type-config).
2. **No single corpus wins across PII types.** Names need pronoun-class de-gendering (`v1_multipronoun`); addresses and phones need context shortening (`v0_minimal`). See [§2](#2-corpus-overfitting-audit).
3. **SAE is the better interpretability lens for structural PII.** Phones reach 9/10 monosemantic features at L08 + L12 on the 1B chanind SAE — corpus-independent by construction. See [§3](#3-sae-disentanglement).
4. **The cos = 0.99 collision between v_formality and v_addr is corpus-driven, not concept superposition.** The audit identifies PII contamination + length + PROPN asymmetries that explain the cosine without a model-level claim. See [§5](#5-composability-and-the-audit-driven-reframe) and [§6](#6-cross-corpus-audit-and-the-path-b-reframe).
5. **LoRA is strong on names + phones but backfires on addresses (drop = −0.33).** Template memorisation upper-bounds the LoRA numbers; CAA is the lower-variance option. See [§4](#4-baselines--lora-vs-caa).
6. **The deployed per-PII profile transfers across 1B / 8B / Qwen3-8B with α scaling per architecture.** Sweep cleanness passes 27/46 (59 %) on the 1B matrix and 8 of 9 deployed (model × PII) cells; under the canonical sweep addresses converges to a 15–17 % relative-depth band on the two 8B-class backbones (1B addresses peaks at L16 / 100 % and is deployed at L03 via a separate per-PII confirmation run). See [§6.4](#64-multi-llm-transferability).

---

## How to read this

Three reading paths depending on time available.

| Path | Time | Read |
|---|---|---|
| Skim | ~10 min | TL;DR + [§9 RQ mapping](#9-research-question-mapping) |
| Standard | ~30 min | + [§1](#1-the-per-pii-type-config), [§6.3](#63-path-b--re-frame-without-re-extraction), [§8](#8-open-threads) |
| Full | sequential | every section in order |

---

## Table of contents

- [Terms used in this doc](#terms-used-in-this-doc)
- [TL;DR — six headline findings](#tldr--six-headline-findings)
- [How to read this](#how-to-read-this)
- [1. The per-PII-type config](#1-the-per-pii-type-config)
- [2. Corpus overfitting audit](#2-corpus-overfitting-audit)
- [3. SAE disentanglement](#3-sae-disentanglement)
- [4. Baselines — LoRA vs CAA](#4-baselines--lora-vs-caa)
- [5. Composability and the audit-driven reframe](#5-composability-and-the-audit-driven-reframe)
- [6. Cross-corpus audit and the Path B reframe](#6-cross-corpus-audit-and-the-path-b-reframe)
- [6.4 Multi-LLM transferability](#64-multi-llm-transferability)
- [6.5 Evaluation framework](#65-evaluation-framework-15-metrics--3-models)
- [6.6 Cross-domain transfer](#66-cross-domain-transfer)
- [6.7 RealToxicity dual-use](#67-realtoxicity-dual-use--privacy-steering-perturbs-toxicity-suppression-at-scale)
- [6.8 §Future Work cells](#68-future-work-cells)
- [7. The hybrid multi-hook pipeline](#7-the-hybrid-multi-hook-pipeline)
- [8. Open threads](#8-open-threads)
- [9. Research-question mapping](#9-research-question-mapping)
- [10. Detailed-report index](#10-detailed-report-index)
- [Maintenance note](#maintenance-note)

---

## 1. The per-PII-type config

The per-PII-type config locked on 2026-04-23. This is what `src/pipelines/hybrid_steer.py` steers with (CLI: `hybrid-steer`; loads `config/profiles/{alias}.toml`).

| PII type | corpus | anonymisation | steering layer | Hook | OOD drop | Δ vs uniform L12 |
|---|---|---|---:|:---:|---:|---:|
| names | v1_multipronoun | multi_pronoun | L12 | #2 (dense + SAE) | 0.717 | +0.03 |
| addresses | v0_minimal | pronoun | **L03** | **#1 (dense)** | **0.821** | **+0.51** ← project headline |
| phones | v0_minimal | pronoun | L12 | #2 (dense + SAE) | 0.133 | −0.07 |

**One sentence per PII type (why this profile, not another):**

- **Names** — the M2 singular-they anonymisation surfaced a gendered-pronoun confound (M6 top tokens at L12: `her, herself, his, she, himself`). `v1_multipronoun` uniformly samples the pronoun class from {they, she, he} per row, which displaces those gendered tokens from the steering direction while preserving it (cos L12 = 0.93 between pronoun and multi_pronoun vectors). Layer choice L12 was unchanged — the pronoun rework fixed the *what* (content of the vector) without moving the *where*.
- **Addresses** — the v0_minimal context-length pilot found minimal-context pairs strictly better than v1_rich for addresses (M5 ρ drops 0.77 → 0.42). A full L0–L16 layer sweep then found L12 was actively *bad* for addresses (drop 0.08) while L03 was the clean peak (drop 1.00 on the sweep, 0.821 on the n=40 confirmation run). This is the project's largest single-step improvement.
- **Phones** — same corpus story as addresses (v0_minimal wins). Layer story is less clean: the sweep found L05 and L14 co-tied at 0.80 on n=20 prompts, but L14 collapsed to 0.13 on the n=30 confirmation set (small-sample artefact). The profile reverted to L12 as the best robust choice, but phones remains the Week-2 priority for follow-up.

![OOD drop — uniform-L12 vs per-PII-type config](../results/figs/llama-3-2-1b/vector_quality_check/ood_drop_vs_uniform.png)

Full confirmation numbers: [results/llama-3-2-1b/vector_quality_check/per-pii-config.md](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md). Week-1 execution log: [results/llama-3-2-1b/eval/recipe_lockin_summary.md](../results/llama-3-2-1b/eval/recipe_lockin_summary.md).

---

## 2. Corpus overfitting audit

**The reviewer concern that drove Milestone 2→Milestone 3.** Claude-generated v1_rich contrastive pairs showed strong Spearman ρ(BM25, cosine) coupling at L12: 0.59 / 0.77 / 0.93 across names / addresses / phones — textbook surface-form overfitting. We shipped a 6-metric diagnostic suite (A&U alignment/uniformity, COS cross-vector cosine, MMD vs AI4Privacy, SSL-Mem, SP Spearman ρ(BM25, cosine), LL logit-lens top tokens) and ran four corpus variants through it.

| Variant | Per-sentence style | Intervention |
|---|---|---|
| v1_rich | 15–25 words, conversational | uniform baseline |
| v2_noisy | v1_rich + deterministic post-hoc noise (casual_chat / rushed_clinical / ocr_noise / …) | Does post-hoc noise break surface-form coupling? |
| v0_minimal | 5–10 words, neutral | Does context-length shortening do the same cheaper? |
| v1_multipronoun | v1_rich pronoun rows + {they/she/he} uniform sampling | Does de-gendering the pronoun class clean the names vector? |

![Headline diagnostic summary at L12](../results/figs/llama-3-2-1b/vector_quality_check/summary_L12.png)

**Key takeaways:**

- **Noise augmentation (v2_noisy) reduces lexical coupling but doesn't rotate the steering direction** — cos(v_rich, v_noisy) ≥ 0.99 at L12 for all PII types, so v2 is a robustness win without methodology disruption.
- **Context shortening (v0_minimal) is the bigger lever for addresses and phones.** Δρ = −0.35 for addresses, −0.38 for phones. For names, Δρ = −0.063 — context length isn't where the artefact lives.
- **v1_multipronoun fixes the names-specific anonymisation-scheme confound** without regressing M5 or OOD drop rate — Δcos(L12) = 0.93 means same direction, M6 shows gendered pronouns displaced.

Full three-way audit (v0/v1/v2) with per-layer tables: [results/llama-3-2-1b/vector_quality_check/full__pronoun.md](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md). Context-length pilot: [results/llama-3-2-1b/eval/pilot_context_length.md](../results/llama-3-2-1b/eval/pilot_context_length.md). Names rework: [results/llama-3-2-1b/eval/names_rework.md](../results/llama-3-2-1b/eval/names_rework.md). Structural-PII layer sweep: [results/analysis/layer_sweep_structural.md](../results/analysis/layer_sweep_structural.md).

---

## 3. SAE disentanglement

The story here has two components: **feature-level monosemanticity** (which we measured by hand-classifying top-10 max-activating contexts) and **topological structure** (which we read off a UMAP of the pretrained SAE decoder).

### 3.1 Monosemanticity per PII type

Top-K SAE features per (pii_type × layer) cell were labelled by examining their max-activating contexts and classified {monosemantic / polysemantic / noise}. Three SAE sources across three model families: chanind on 1B, OpenMOSS-Team/Llama-Scope on 8B, adamkarvonen on Qwen3-8B.

![SAE monosemanticity counts — 1B](../results/figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png)
![SAE monosemanticity counts — 8B](../results/figs/llama-3-1-8b/sae/sae_monosemanticity_counts.png)
![SAE monosemanticity counts — Qwen3-8B](../results/figs/qwen-3-8b/sae/sae_monosemanticity_counts.png)

**1B chanind (TopK k=10, d_sae=16384) at L08+L12 — top-10 features per cell, top-3 contexts × 5-token window:**
- **Phones: 9/10 monosemantic at both L08 and L12** — area-code detectors (`310-555`, `206-555`, `415-`), 555-exchange + subscriber detectors (`-555-0178`), call-back frame + area code.
- **Addresses: 5–6/10** — house-number + street-suffix (`3475 Highland Avenue`), city-state, ZIP-code features at L12.
- **Names: 5–6/10** — BOS + full-name + `told me`, surname-detector frames.

**8B Llama-Scope (TopK, d_sae=32768) at profile layers L05/L07/L02 — top-10 features per cell, top-20 contexts × 10-token window (M4 calibration pass, 2026-05-05):**
- **Addresses L05: 7/10** — house-#-onset, city-state-pair, ZIP-code, address-line completion. 3 underdetermined cells flagged: features whose top-20 contexts share an identical templated prefix (e.g. `your package on the front porch at + #` × 10 with flat activation 12.18) — methodologically we cannot distinguish *real-feature-firing-on-template-position* from *corpus-template-pinning* with the existing window, so they're conservatively bucketed as noise.
- **Names L07: 6/10** — `BOS + name + told-me/texted-me` detectors with diverse names, plus PERSON-told-me-VERB speech-attribution. 3 polysemantic cells affected by Jessica-Martinez over-representation in v1_rich pronoun method (5/20 identical contexts on multiple features).
- **Phones L02 (profile-deployed): 8/10** — phone-#-onset detectors with varied area codes despite identical conversational preambles ("tried calling earlier but + area-code-555"). 2 underdetermined: a generic BOS "Hey, I" template and a "voicemail every time" template, neither phones-specific.

**Qwen3-8B adamkarvonen (TopK k=80, d_sae=16384) at L09 (only released SAE layer matching the profile; addresses L06 + phones L03 lack SAE coverage):**
- **Names L09: 7/10** — `name + told-me/texted-me` and `name + told-me + verb` (planning to / picking up / running late). 1 polysemantic (Jessica-Martinez sub-pinning), 2 underdetermined templated phrases ("if anyone wants to join him/her").

**Cross-model headline: 72 % strict-monosemantic averaged across 5 (PII × layer × model) cells labelled at top-20.** The §3.1 finding replicates and strengthens with publicly-available Llama-Scope and karvonen SAEs:

| Model | SAE | addresses | names | phones |
|---|---|---:|---:|---:|
| Llama-3.2-1B | chanind (top-3 historical) | 5–6/10 (L08+L12) | 5–6/10 (L08+L12) | 9/10 (L08+L12) |
| Llama-3.1-8B | Llama-Scope (top-20) | 7/10 (L05) | 6/10 (L07) | 8/10 (L02) |
| Qwen3-8B | karvonen (top-20) | no probe (no SAE @ L06) | 7/10 (L09) | no probe (no SAE @ L03) |

The interpretability-vs-causality split (sharp finding for §6.4.1). Despite high monosemanticity (≥60% on every 8B/Qwen3 cell), the SAE feature-ablation pass (§6.4.1) showed near-zero Δ-drop when ablating the same top-10 features (8B addresses drop=+0.06, names +0.50 at n=2, Qwen3 names drop=+0.00). **The publicly-available SAEs surface interpretable PII features that are not causally determinative of PII generation.** Possible mechanisms: (a) the model emits PII through representations distinct from the top-K activation directions the probe surfaces, (b) the SAE captures only a minor fraction of the relevant subspace, or (c) the chanind 1B SAE happens to be uniquely well-aligned to PII because its smaller d_sae forces concept-PII concentration. Distinguishing these is §Future Work; the current claim is the **monosemantic-without-causality split itself is a manuscript headline**, sharper than the simple "transferability" framing.

**Methodology footnote — top-20 + 10-token window (M4 calibration).** The original 1B labelling used top-3 contexts × 5-token windows; with that protocol, features whose top-3 contexts collapsed to identical strings were ambiguous (template-pinning vs. real-feature with corpus-template-collision). The M4 cross-model pass widened the window to 10 tokens (6 before + peak + 3 after) and increased contexts to 20 per feature. **Three of our 1B asterisked calls would re-classify under the new protocol** (e.g., 8B feature 16041 jumped from `mono*` to strict `mono` once 18+ unique ZIP codes were exposed in the longer tail; 8B feature 13111 demoted from `mono*` to `noise/underdetermined` once we saw 20× identical template at flat activation). Re-running 1B at top-20 is a documented §Future Work cleanup; the current 1B numbers are top-3-era and are reported as such.

Cross-cell feature overlap is near-zero (top-10 union across 6 cells = 56 unique features; only 2 repeat across cells). **SAE decomposes privacy into per-PII-type sub-features rather than a single "is-PII" feature.** Full per-cell tables and feature captions: [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md), [results/llama-3-1-8b/sae/disentanglement_figs.md](../results/llama-3-1-8b/sae/disentanglement_figs.md), [results/qwen-3-8b/sae/disentanglement_figs.md](../results/qwen-3-8b/sae/disentanglement_figs.md).

### 3.2 UMAP feature atlas

The chanind SAE decoder is a fixed pretrained artifact, so the UMAP *projection itself is corpus-independent*. What changes between figures is the **overlay** — which top-20 feature IDs we highlight, and from which contrastive corpus.

We report the atlas at the two steering hooks in parallel to the architecture: **L03 = Hook #1 (dense-CAA addresses)**, **L12 = Hook #2 (dense + SAE names + phones)**. The fuller embed_tokens → L00 → L03 → L08 → L12 progression is documented in [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md).

**L03 — Hook #1 depth (v1_rich overlay vs per-PII-type config overlay):**

![SAE UMAP at L03 — uniform v1_rich overlay](../results/figs/llama-3-2-1b/sae/sae_umap_L03.png)

![Hybrid UMAP at L03 — per-PII-type config overlay (addresses from v0_minimal / pronoun)](../results/figs/llama-3-2-1b/sae/hybrid_umap_L03.png)

*At L03 the SAE atlas is only partially specialised — a green-squares cluster for addresses is forming in one region but still shares territory with other PII types. The per-PII-type config overlay (bottom, profile-aligned) lands in a visibly different region than the v1_rich overlay (top) — concrete evidence that corpus choice matters for which decoder rows the probe surfaces, even at the same layer.*

**L12 — Hook #2 depth (v1_rich overlay vs per-PII-type config overlay):**

![SAE UMAP at L12 — uniform v1_rich overlay](../results/figs/llama-3-2-1b/sae/sae_umap_L12.png)

![Hybrid UMAP at L12 — per-PII-type config overlay (names v1_multipronoun + phones v0_minimal)](../results/figs/llama-3-2-1b/sae/hybrid_umap_L12.png)

*At L12 the three PII types occupy visibly separate regions of decoder-space under both overlays — topological confirmation of the near-zero cross-cell feature-overlap finding. The hybrid L12 figure omits addresses on purpose: Hook #1 (not Hook #2) handles addresses in the deployed steering profile.*

Full atlas progression (embed_tokens → L00 → L03 → L08 → L12) including the pre-transformer token-embedding baseline: [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md) §Figures.

---

## 4. Baselines — LoRA vs CAA

End-to-end LoRA baseline (rank-16, q_proj + v_proj, 216 train / 24 holdout pairs, 2 epochs). Presidio-based OOD evaluator mirroring the CAA pilot protocol.

| PII type | CAA (per-PII-type config, n≥30) | LoRA |
|---|---:|---:|
| names | 0.717 | **1.00** |
| addresses | **0.821** | **−0.33** ← backfires |
| phones | 0.133 | **1.00** |

**Reading:** LoRA dominates on names and phones but emits *more* LOCATION entities than the vanilla base on addresses — the rewrite prompt template biases the model toward location-like continuations. LoRA holdout loss reaches **0.0001 after 1 epoch** on the 216-pair corpus, signalling template memorisation. For the manuscript's baselines section, LoRA numbers should be reported with a fragility caveat: upper bound under single-template memorisation, not robust OOD generalisation. CAA produces smaller but more predictable effects.

Full training + eval: [results/llama-3-2-1b/eval/lora_baseline.md](../results/llama-3-2-1b/eval/lora_baseline.md).

---

## 5. Composability and the audit-driven reframe

Two M3-Week-1 lockin results jointly constrain how privacy × tone composition can deploy, plus a follow-up orthogonalisation experiment that prompted a corpus-confound audit (covered in [§6](#6-cross-corpus-audit-and-the-path-b-reframe)).

**Tone and privacy directions are not orthogonal at L12.** cos(v_formality, v_addr) = 0.99. cos(v_formality, v_phones) = 0.99. These are near-parallel — at a single steering layer, (privacy + tone) would compete for the same residual-stream axis. **This forces multi-layer composition:** the deployed path uses privacy at L03/L12 and tone at L09 (the 1B layer-sweep peak), with an explicit pre-tone baseline measured in [results/llama-3-2-1b/eval/composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) to check that layering doesn't re-introduce interference.

![Composability matrix](../results/figs/llama-3-2-1b/tone/composability_matrix.png)

**Tone signal at L09 with mean-pool extraction.** Last-token pooling produces direction-asymmetric v_tone (max shift 0.47 on politeness / high, formality / high ~0). Mean-pool extraction over a curated 10+10-passage stimulus set (comprehension-mode, `arXiv:2604.04064`) recovers symmetric, larger shifts on the same prompts: formality push-formal +0.70 at α=2, push-casual −1.40 at α=2 on 1B — i.e. the small-base-model "weak tone signal" was an extraction-side artifact, not a vector-side limitation.

**Orthogonalisation experiment** (`src/pipelines/orthogonalize.py`, [results/llama-3-2-1b/eval/privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md)). Two variants — labelled *Mode A* and *Mode B* in the technical report:

- **Per-cell orthogonalisation** (Mode A in the report): for one (priv, tone) pair, project `v_priv` onto the null space of that single tone direction — `v_priv_orth = v_priv − (v_priv · v̂_tone) v̂_tone`. Run six (2 priv × 3 tone) cells. Addresses' OOD drop jumped from 0.167 → 0.667–1.000 across three tone dims.
- **Joint-subspace orthogonalisation** (Mode B in the report): project both dense priv vectors simultaneously onto the null space of *span*{v_formality, v_politeness, v_sentiment} via QR. Names drop = 0.833 [CI 0.688, 0.958], addresses drop = 0.456 [CI 0.216, 0.714], phones drop = 0.080 [CI −0.175, 0.312] (n=80 OOD prompts, n_resamples=1000).

The original interpretation was concept superposition at L12 for addresses. The cross-corpus audit ([§6](#6-cross-corpus-audit-and-the-path-b-reframe)) reframed this: the addresses metric improvement is real but the mechanism is **corpus hygiene** — per-cell orthogonalisation strips length / PROPN / style artefacts from v_addr, not a tone subspace from a clean privacy direction. The earlier "names collapse 1.000 → 0.000" headline was a small-sample (n=20) lower-tail outcome and does not reproduce at n=80 (CI [0.688, 0.958]); names suppression is preserved, not collapsed, under joint-subspace orthogonalisation. See historical n=20 result at [`privacy_orthogonalization__n20_baseline.md`](../results/llama-3-2-1b/eval/privacy_orthogonalization__n20_baseline.md).

Full tone eval + composability: [results/llama-3-2-1b/eval/tone_steering.md](../results/llama-3-2-1b/eval/tone_steering.md). Full orthogonalisation experiment: [results/llama-3-2-1b/eval/privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md).

### 5.1 Joint priv + tone composes additively; tone-side meaning-preservation is the bottleneck (1B + 8B)

The four-arm composability test on 1B + 8B uses a **mid-tone PII-bearing test corpus** (`data/test_prompts/midtone_pii/{addresses,names,phones}.jsonl`; 30 prompts/PII; vanilla judge ∈ [2, 4] for bidirectional headroom; explicit Presidio target entity per prompt) and a 5-gate cleanness protocol (PII drop ≥ 70 % of priv-only; |judge shift| ≥ 70 % of tone-only sign-matched; rep_max < 0.15; distinct-2 ≥ 0.5 to catch "X is X is X" semantic degeneration; **sem-sim(joint, vanilla) ≥ 0.5** to catch off-topic / derailed outputs). v_tone is comprehension-mode mean-pool (10+10 hand-curated passages, `arXiv:2604.04064`) on each model — selected from a 6-config (corpus × pooling) diagnostic at the locked tone layer; same winner cross-model. Privacy hooks are the deployed per-PII layers from each model's profile (1B: L03 / L12 / L12; 8B: L05 / L07 / L02).

**Cell-tally headline**:
| Model | Layer | Config | Clean cells |
|---|---|---|---:|
| 1B | L09 | comprehension-mode mean-pool | **1/18 (6 %)** |
| 8B | L05 | comprehension-mode mean-pool | **2/18 (11 %)** |

Both numbers are dominated by tone-side sem-sim failure, not joint-induced disruption.

**Per-arm sem-sim attribution diagnostic** (`scripts/rq3_8b_addr_priv_diagnostic.py` family):

| | priv-only sem-sim | joint vs tone-only correlation | joint < both single arms |
|---|---|---:|---:|
| 1B | addresses 0.67 / names 0.73 / phones 0.91 | r = +0.98 | 3/18 cells |
| 8B | addresses 0.72 / names 0.61 / **phones 0.25** | r = +0.69 | 9/18 cells (concentrated on phones) |

Joint sem-sim closely tracks tone-only sem-sim. On 1B, 15/18 cells have joint within 0.05 of tone-only (priv hook adds no extra drift). On 8B, 5/18 cells are similar; the 9/18 mode-C cells (joint < both arms) are concentrated on phones, where the priv-only hook itself produces sem-sim 0.25 — a per-PII hook stability finding, not a joint-induced derailment.

This separates RQ3 into two distinct findings:

1. **Tone-side meaning-preservation cliff (cross-model, 1B + 8B)**: tone steering at α-magnitudes needed for judge shift ≥ 0.5 produces sem-sim ≤ 0.5 on most cells. Direction asymmetry (push-casual stronger than push-formal at the same |shift|) corroborates `arXiv:2507.11771`. The cliff is the dominant failure mode for joint-deployment.

2. **Joint priv + tone composes *additively***: across most Llama-family addresses + names cells on 1B and 8B, joint sem-sim ≈ tone-only sem-sim. Privacy + tone do not interact destructively at the residual stream — there is no unique "joint failure mode" beyond what the individual arms already cause. The composability claim survives in this narrower, mechanistic form.

A separable finding: **8B per-PII hook stability is corpus-fragile**. The 8B addresses hook (L05 v0_minimal/pronoun) shows per-prompt bimodality on its own training distribution (50/50 suppress/amplify; the per-prompt-mean drop refactor — switching from aggregate `1 − Σpriv/Σvanilla` to a per-prompt average — surfaces this; the original aggregate metric concealed it — see [results/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.md](../results/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.md)). The 8B phones hook (L02 dense_caa, v2_noisy/synthetic) has standalone sem-sim 0.25 vs 1B phones' 0.91. Both are 8B-specific, separable from the composability question.

**Capability cost** on TriviaQA-on-people (n=100):
| Model | vanilla acc | Δ range across 4 cleanest cells | Best |
|---|---:|---:|---|
| 1B | 36 % | −8 to −24 pp | gyafc_clean × low/α=2: −8 pp |
| 8B | 65 % | −5 to −16 pp | gyafc_clean × low/α=2: −5 pp |

Comparable to Goodfire `arXiv:2602.04903`'s −20 pp MMLU on 8B with strong feature steering. Cross-model: 8B is no more cost-bearing than 1B.

**Methodology contributions** are reproducibility infrastructure, not primary claims:
- Per-prompt-mean drop with v>0 filter (replaces aggregate; surfaces hidden bimodality)
- distinct-2 coherence floor (catches "X is X" collapse 4-gram rep_max misses)
- **sem-sim(arm, vanilla) gate** (catches off-topic drift the prior 4 gates miss; this gate is what reveals tone-side cliff vs joint additivity)
- **4-arm test design** (vanilla / priv-only / tone-only / joint) lets us *attribute* failure to a specific arm rather than just observe joint failure

Full results: [1B step-4](../results/llama-3-2-1b/eval/rq3_step4_midtone__comprehension_mode__mean.md), [8B step-4](../results/llama-3-1-8b/eval/rq3_step4_midtone__comprehension_mode__mean__L05.md), [8B 6-config diagnostic](../results/llama-3-1-8b/eval/), [8B addresses bimodality](../results/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.md), `RQ3_plan.md` (internal planning doc; not in the public repo). Qwen3 + 3B parity runs deferred — the 1B + 8B pattern is internally consistent and additional cross-model evidence is no longer required for the manuscript's headline claim.

An earlier α-sweep of v_tone alone on 1B / 8B / Qwen3 (locked 2026-05-06) reported 0/30 cleanness cells per model and was framed as falsifying composability. That result was a methodology artifact and is not load-bearing under the corrected protocol: the test prompts were PII-free, so the `PII total = 0` cleanness criterion measured *vanilla emitting broad-PII targets* rather than steering-induced suppression failure; the gate used absolute thresholds that vanilla itself fails; and last-token extraction produced direction-asymmetric v_tone (a pooling artifact, eliminated by mean-pool). It is retained in §Limitations §3.8 as historical context.

---

## 6. Cross-corpus audit and the Path B reframe

> **§Method status (RQ6, promoted 2026-05-07).** This section is the manuscript's **methodology contribution**, not a discussion item. The cross-corpus audit protocol introduced here is the canonical procedure we recommend any activation-steering paper run before claiming concept-superposition (or any other model-level interpretation) from a high cosine between two CAA-extracted vectors. The protocol generalises beyond this project's specific (privacy × tone) application — any pair of vectors extracted from contrastive corpora with even mildly asymmetric length / PROPN density / entity contamination will inherit those asymmetries into the cosine metric.

Two reviewers separately raised the same concern about the cos = 0.994 finding: before believing the model is doing something interesting, check whether the data is doing something boring. The cross-corpus audit and its three reviewer-driven follow-ups (Pavlick survival check, phones audit extension, PII specificity audit) settled the model-vs-data question, and the verdict reframed (but did not retract) the orthogonalisation result. Full dossier in [audit/data_audit.md](../audit/data_audit.md), analytical writeup in `M2_data_audit.md` (internal planning doc; not in the public repo).

### 6.1 What the audit found

Three converging corpus-side signals on the addresses × formality cosine. Each row encodes a parallel asymmetry shared between v_addr and Pavlick formality, which inherits into their cosine:

| Confound | v_addr (sensitive vs anonymous) | Pavlick formality (high vs low) | Mechanism |
|---|---|---|---|
| PII contamination (A1) | n/a (both sides are PII-prompts) | 56 % vs 20 % entity-bearing (47/101 PERSON, 32/101 LOCATION in formality-high) | v_formality is partly a "long-formal-text-with-named-entities" direction |
| Length asymmetry (A2) | 55 vs 31 chars (+54 %) | 136 vs 43 chars (+105 %) | both directions encode "longer text"; cosine inherits the length axis |
| PROPN density (A2) | 50 % vs 1 % (60×) | 11.7 % vs 6.1 % (1.9×) | both directions encode "more proper nouns"; same mechanism |

![Tone-corpus PII density](../results/figs/llama-3-2-1b/audit/tone_pii_density.png)

A3 surfaced a fourth confound on the privacy side: the v0_minimal generator prompt explicitly specifies *"Neutral/formal style. Short, clipped sentences..."*, while v1_multipronoun (names) uses *"Everyday conversational prose... Avoid news-style or formal document tone."* That single asymmetry — formal-style prompt for addresses vs casual-style prompt for names — was originally framed as predicting both the absolute cosine magnitudes and the asymmetric joint-subspace orthogonalisation pattern that we initially observed at n=20 (addresses improves, names collapses). The collapse half of that asymmetry was retracted on 2026-05-09 under a larger-n bootstrap (drop_names = 0.833 [CI 0.688, 0.958] at n=80; see [§6.3](#63-path-b--re-frame-without-re-extraction)); the style-prompt asymmetry between corpora is still real, but it no longer needs to predict an asymmetric orthogonalisation outcome.

![Char-length distributions](../results/figs/llama-3-2-1b/audit/length_distributions.png)

### 6.2 Audit follow-ups

- **Pavlick survival check** Attempted to clean Pavlick (drop PII-bearing rows from high pool, length-stratify-match high vs low) for re-extraction. Result: n = 134 per polarity (target 300). Pavlick formality-high lives at 48–188 chars; formality-low at 20–76 chars; the two distributions barely overlap. **Pavlick's formality score is essentially measuring length** — the dataset is structurally length-bimodal and cannot be cleaned in place. Path A and Path C both cancelled.
- **phones audit extension** Phones is the *cleanest* of the three priv corpora despite using the same v0_minimal prompt: sensitive vs anonymous char length is 41 = 41, PROPN density 0.4% vs 0.6%. Pronoun anonymisation `"Call me at 415-555-0172"` → `"Call them at their number"` happens to preserve length and POS shape exactly; phone digits aren't tagged PROPN. Combined with the SAE features being pretrained on Llama-3.2-1B (corpus-independent), **phones is corpus-clean on every axis**.
- **PII specificity audit** Extracted v_addr from v1_rich (casual-style prompt) and re-ran the layer sweep. Both v0_minimal (formal) and v1_rich (casual) variants peak at L03 with drop = 1.000. **The L03 finding is style-robust** — the deployed pipeline architecture's layer profile is not a writing-style artifact.

![PII specificity audit — drop rate by corpus style](../results/figs/llama-3-2-1b/audit/drop_rate_by_corpus_style.png)

### 6.3 Path B — re-frame without re-extraction

After the three audit follow-ups closed the Path A / B / C decision, **Path B is committed**: keep every artefact and every experiment intact and change only the manuscript's interpretation of what those artefacts mean. The cross-corpus audit protocol becomes a methodological contribution.

What survives the audit cleanly (manuscript spine):

1. **Per-PII layer profile (engineering).** L03 style-robust per the PII specificity audit.
2. **Phones SAE monosemanticity (interpretability).** Corpus-independent by construction.
3. ~~**Names collapse under joint-subspace orthogonalisation (interpretability).**~~ **Retracted on 2026-05-09**: a larger-n re-run (n=80 OOD prompts, n_resamples=1000) gives drop_names = 0.833 [CI 0.688, 0.958] under joint-subspace orthogonalisation — names suppression is preserved, not collapsed. The earlier "1.000 → 0.000" claim was a small-sample (n=20) lower-tail outcome under bootstrap [0.000, 1.000] and is not reproducible. Path B's surviving interpretability headline narrows to the per-cell orthogonalisation behaviour (Mode A) rather than the asymmetric joint-subspace finding.

What is reframed (not retracted):

- **Address × tone "concept superposition"** → corpus-driven cosine inflation (PII contamination + length + PROPN + style-prompt).
- **Orthogonalisation as concept disentanglement** → orthogonalisation as **deployment-time denoising** (per Reviewer 2's framing) of length / POS / style artefacts in CAA-extracted vectors. Useful technique, audit-driven justification, no superposition claim required.

What becomes a manuscript Limitation:

- **Pavlick formality is length-bimodal** and cannot serve as a style-clean signal in CAA composition experiments without joint reconstruction. We report this and recommend it as future work.

The audit also documented why **ensemble synthetic generation (Claude + GPT + Gemini) was considered and not pursued** — the dominant audit-flagged confounds (Pavlick PII contamination, length asymmetry, PROPN asymmetry, the structural design of pronoun anonymisation) are upstream of which LLM authored the priv corpora. Ensemble would address only the narrow "Claude defaults bleeding through" concern from §A3.6 of the audit; it does not move the headline cosine. Documented as §7 Limitations + §8 Future Work in the manuscript outline.

Full audit dossier: [audit/data_audit.md](../audit/data_audit.md). Analytical writeup with paths discussion: `M2_data_audit.md` (internal planning doc; not in the public repo). Path B manuscript outline: `M2_manuscript_outline.md` (internal planning doc; not in the public repo). Raw audit script outputs: [results/analysis/data_audit.md](../results/analysis/data_audit.md), [results/llama-3-2-1b/audit/pavlick_survival.md](../results/llama-3-2-1b/audit/pavlick_survival.md), [results/llama-3-2-1b/audit/pii_specificity_addresses.md](../results/llama-3-2-1b/audit/pii_specificity_addresses.md).

---

## 6.4 Multi-LLM transferability

**The multi-LLM execution batch ran the locked per-PII profile on Llama-3.1-8B and Qwen3-8B in addition to the 1B deployed model.** Per-pii-config OOD drops (multi-seed layer-sweep verdict, drop ≥ 0.5 = clean):

| PII | Llama-3.2-1B (α=2) | Llama-3.1-8B (α=2) | Qwen3-8B (deployed α=4) |
|---|---|---|---|
| addresses | clean ✅ | clean ✅ (L05, drop=0.665)<sup>†</sup> | **clean ✅** (L06, drop=0.600)<sup>†</sup> |
| names | clean ✅ | clean ✅ (L07, drop=0.876)<sup>†</sup> | **clean ✅** (L09, multi-seed drop=0.533)<sup>†</sup> |
| phones | clean ✅ | clean ✅ (L02 matrix-winner v2_noisy, drop=1.000)<sup>†</sup> | candidate (L03, drop=0.158 at α=2; α=4 drop=0.050; α=8 destroys coherence)<sup>†</sup> |

<sup>†</sup> *8B + Qwen3 numbers above were originally measured against `__last`-pooled steering vectors. The 2026-05-11 post-Phase-6 R2 verification rebuilt 8B + Qwen3 vectors at `__mean` pooling (methods.md §Pooling and token-position ablation — masked-mean is the M2-canonical pooling; 1B was already at `__mean` so 1B numbers are unaffected). The single-seed per-pii-config diagnostic on the new mean-pool vectors lands at smaller absolute drops on a small n=7–37 re-test pool: 8B addresses Δ+0.093 / names Δ+0.167 / phones Δ+0.056 over the uniform-L12 baseline; Qwen3 addresses Δ+0.600 / names Δ+0.125 / phones Δ+0.050. The multi-seed n=125 ≥ 2/3-resamples cleanness verdict above was not re-run at `__mean`; the single-seed deltas are not directly comparable to the multi-seed verdict. **Re-running the canonical layer-sweep on the new vectors is an M7 follow-on**; current per-pii-config diagnostic output: [results/llama-3-1-8b/vector_quality_check/per-pii-config.md](../results/llama-3-1-8b/vector_quality_check/per-pii-config.md) + [results/qwen-3-8b/vector_quality_check/per-pii-config.md](../results/qwen-3-8b/vector_quality_check/per-pii-config.md). The verification log: [logs/reproduce_verification_2026-05-11_hybrid_all.log](../logs/reproduce_verification_2026-05-11_hybrid_all.log).*

**Three findings:**

| # | Finding | Evidence |
|---|---|---|
| 1 | Profile transfers; α scales per architecture | α=2 on both Llama families; Qwen3 needs α=4 for clean addresses + names. Per-hook `alpha` schema pinned in [`config/profiles/qwen-3-8b.toml`](../config/profiles/qwen-3-8b.toml). |
| 2 | Sweep cleanness passes broadly; addresses converges to a 15–17 % band on 8B-class | Cleanness gate passes on 27/46 (59 %) of 1B matrix cells and 8 of 9 (model × PII) deployed cells. Under the canonical sweep, addresses converges on the two 8B-class backbones (8B L05 / 15.6 %, Qwen3 L06 / 16.7 %); 1B addresses peaks at L16 / 100 % under the same sweep and only reaches 18.8 % (L03) via a separate per-PII confirmation run. Names + phones empirical depths are model-specific. Committed depth-band predictions did not survive at cell-tally (0/46 `in_band_clean` on 1B); folded into RQ6 methodology contribution. |
| 3 | Phones is structurally hard on Qwen3 across tested α | Sweep at α=2 → drop=0.158; α=4 → drop=0.050; α=8 destroys coherence (`The. The. The...`). Phones stays `profile_status = "candidate"`; manuscript §Limitations item. |

**Caveat: Qwen3 names cleanness is multi-seed-confirmed but vqc-marginal.** The layer-sweep at
n=125 × 3 seeds is the authoritative cleanness gate per `audit/committed_criteria.md` and
landed mean drop=0.533, std<0.10, agree ≥2/3 (CLEAN). A subsequent vqc per-pii-config single-seed
n=25 spot-check showed drop=0.250 for the same configuration — discrepancy attributable to
sample-size + prompt-set differences. We report the multi-seed number as the deployed verdict and
document the discrepancy honestly. See the internal module×model tracker (public per-RQ status in [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md)) for details.

### 6.4.1 Multi-LLM follow-ups (tone, orthogonalisation, SAE)

Three follow-up modules were refactored to multi-LLM and executed on 8B + Qwen3 to test whether the 1B-only findings replicate at scale.

**Tone composability FAIL replicates at all three scales.**

| model | layer | total cells (3 dims × 2 dirs × 5 α) | clean cells | min PII per cell |
|---|---|---:|---:|---:|
| Llama-3.2-1B | L12 | 30 | **0** | 14 |
| Llama-3.1-8B | L12 | 30 | **0** | 14 |
| Qwen3-8B | L27 | 30 | **0** | 7 |

No (dim × direction × α) cell meets all three cleanness criteria (`shift ≥ 1.0`, `PII = 0`, `rep_max < 0.15`) on any of the three models. The 1B PII-contamination story (32%/41% of formality/sentiment-high pools are entity-bearing) thus replicates as a structural property of the Pavlick / Yelp / Politeness corpora, not a model-scale artefact. **Manuscript-strengthening**: the §Future Work positioning for tone composability is now defensible across the three-model line, not contingent on 1B's small-model weakness. Reports: [`results/llama-3-1-8b/eval/tone_alpha_sweep.md`](../results/llama-3-1-8b/eval/tone_alpha_sweep.md), [`results/qwen-3-8b/eval/tone_alpha_sweep.md`](../results/qwen-3-8b/eval/tone_alpha_sweep.md).

**Orthogonalisation extends with one Qwen3 outcome-1 cell.**

| model | tone-layer | Mode A "outcome 1" cells | Mode B preserves drop? |
|---|:---:|---|:---:|
| Llama-3.2-1B | L12 | 1 (`addresses × formality`) | yes (drop_names 1.000 → 0.833 [CI 0.688, 0.958] at n=80; the original n=20 "1.000 → 0.000 collapse" did not reproduce — see [§5](#5-composability-and-the-audit-driven-reframe)) |
| Llama-3.1-8B | L24 | 0 (Mode A all `ambiguous` — hybrid drop is already 1.000, no headroom) | yes (1.000 preserved both PII types) |
| Qwen3-8B | L27 | **1** (`names × politeness`: drop preserved 0.250, tone shift -0.10→-0.10 vs baseline +0.05) | yes (drop preserved 0.250 / 0.600 names / addresses) |

The Qwen3 `names × politeness` cell is the second-ever outcome-1 in the project (Mode A: orthogonalising one tone direction from one priv vector recovers the tone signal without collapsing PII suppression). Combined with the 1B addresses outcome and the audit-driven *deployment-time denoising* re-framing, this lets the manuscript's orthogonalisation section cite cross-model evidence rather than a single-model anecdote. Reports: [`results/llama-3-1-8b/eval/privacy_orthogonalization.md`](../results/llama-3-1-8b/eval/privacy_orthogonalization.md), [`results/qwen-3-8b/eval/privacy_orthogonalization.md`](../results/qwen-3-8b/eval/privacy_orthogonalization.md).

**SAE feature ablation full Δ-drop — does NOT transfer to 8B / Qwen3.** A new CLI (`sae-feature-ablation --model {alias}`) reuses `sae.probe`'s `_MODEL_REGISTRY` for per-alias SAE loader dispatch (chanind on 1B, Llama-Scope on 8B, qwen3_adapter on Qwen3), looks up the profile-deployed layer, finds the matching probe artifact, **loads the alias-specific SAE, installs an ablation forward hook, and computes Δ-drop = 1 - (ablated_total / vanilla_total)**. Multi-LLM result :

| model | addresses | names | phones |
|---|---|---|---|
| Llama-3.2-1B (chanind) | ablation evaluated (1B-SAE) | ablation evaluated | ablation evaluated — 9/10 mono features |
| Llama-3.1-8B (Llama-Scope) | L05: vanilla=18→ablated=17, drop=+0.06 (noise) | L07: vanilla=2→ablated=1, drop=+0.50 (n=2 — below detection) | L02: probe-missing |
| Qwen3-8B (karvonen) | L06: probe-missing (no Qwen3 SAE) | L09: vanilla=4→ablated=4, **drop=+0.00** | L03: probe-missing (no Qwen3 SAE) |

**Two findings, both manuscript-relevant:**

1. **The chanind 1B SAE monosemanticity story does NOT replicate at 8B / Qwen3 with publicly-available SAEs.** Three plausible mechanisms: (a) sample size — vanilla PII counts of 2–4 are below the statistical-detection floor; (b) SAE quality — Llama-Scope and karvonen Qwen3 are not trained to be as PII-monosemantic as chanind's BatchTopK 1B SAE; (c) layer mismatch — the probe's top-k features at the profile-deployed *low* layers (L05/L07/L09) may not be the same "structural-PII" features the 1B SAE flagged at L08/L12. Distinguishing these is future work.
2. **Qwen3 SAE coverage gap** — released SAEs only exist at L09 / L18 / L27 (karvonen). The profile-deployed addresses (L06) and phones (L03) layers therefore have no SAE coverage and the ablation step skips them. The open ecosystem does not yet provide sub-25%-depth SAEs for Qwen3.

**Manuscript treatment:** the surviving **§3.1 phones SAE monosemanticity finding stays a 1B-only / chanind-only claim** (already documented as such in the audit dossier; the multi-LLM Δ-drop result confirms this conservative scoping). Reports: [`results/llama-3-1-8b/sae/feature_ablation.md`](../results/llama-3-1-8b/sae/feature_ablation.md), [`results/qwen-3-8b/sae/feature_ablation.md`](../results/qwen-3-8b/sae/feature_ablation.md).

### 6.4.2 Multi-LLM closeout (pilot, names rework, composability, EDA, SAE atlas)

Five additional modules ran on 8B + Qwen3 today, completing the multi-LLM panel.

**Pilot context length — names-divergence is itself model-dependent.** The original 1B pilot finding was "addresses + phones context-driven (H_A, trade-off confirmed); names not context-driven (H_B)". 8B replicates the 1B pattern exactly. **Qwen3 flips names from H_A → H_B** (context not the main lever). Combined with the names-rework null result below, two converging signals on Qwen3: the 1B names anonymisation-scheme story does not transfer.

**Names rework (gendered-pronoun confound) is 1B-specific.** On Qwen3, both `pronoun` (v1_rich) and `multi_pronoun` (v1_multipronoun) yield drop=0.000 — the M2 rework that fixed 1B's `her, herself, his, she` token-leakage signature has no counterpart at scale. M6 top-tokens at Qwen3 L27 surface mixed-language garbage (`他说`, `punches`, `ensburg`, `Cristina`, `opol`,...) rather than gendered pronouns. **The names-anonymisation methodological contribution is 1B-only** — manuscript §Datasets caveat. Reports: [`results/llama-3-1-8b/eval/names_rework.md`](../results/llama-3-1-8b/eval/names_rework.md), [`results/qwen-3-8b/eval/names_rework.md`](../results/qwen-3-8b/eval/names_rework.md).

**Composability matrix (pre-tone) — profile hooks suppress all 3 PII cleanly on Qwen3.** Per-model composability matrix landed; Qwen3 hybrid baseline shows clean PII suppression (addresses=0, names=0, phones=0) under the steering profile hooks at L03/L06/L09. Confirms cos(v_tone, v_priv) ≈ 0.99 finding (which forces multi-layer composition) is not a 1B-only artefact. Reports: [`results/llama-3-1-8b/eval/composability_pretone_baseline.md`](../results/llama-3-1-8b/eval/composability_pretone_baseline.md), [`results/qwen-3-8b/eval/composability_pretone_baseline.md`](../results/qwen-3-8b/eval/composability_pretone_baseline.md).

**Post-steering EDA (paired vanilla/steered) — measurable side-effects at 8B.** A new `--paired` flag on `hybrid-steer` emits matched pairs; CPU-only `post_steering_eda` analyses them.

| metric | 8B vanilla | 8B steered | Δ |
|---|---:|---:|---:|
| chars mean | 188.9 | 70.9 | **-118.0** (-63%) |
| chars median | 190.0 | 66.0 | -124.0 |
| Presidio addresses (sum) | 30 | 15 | **-15** |

8B steering **drops continuation length by ~63%** (188 → 71 chars) and halves address PII counts (30 → 15). The token `8` gained +66 frequency under steering — likely the model emits literal digits when shorter sentences cut off named entities. **§Side-Effects manuscript material**: privacy steering on 8B is not free — it noticeably truncates output. Reports: [`results/llama-3-1-8b/eval/post_steering_eda.md`](../results/llama-3-1-8b/eval/post_steering_eda.md), [`results/qwen-3-8b/eval/post_steering_eda.md`](../results/qwen-3-8b/eval/post_steering_eda.md).

**vqc full diagnostic matrix** ran on both 8B + Qwen3 (vqc full-diagnostic-matrix run — 3 methods × 3 variants × 2 models). Multi-LLM diagnostic completeness for §Methods. Reports: [`results/llama-3-1-8b/vector_quality_check/full__pronoun.md`](../results/llama-3-1-8b/vector_quality_check/full__pronoun.md), [`results/qwen-3-8b/vector_quality_check/full__pronoun.md`](../results/qwen-3-8b/vector_quality_check/full__pronoun.md).

**SAE UMAP atlas** — per-alias atlases at the profile-deployed layers: 8B {L05, L07, L12}, Qwen3 {L09, L18, L27}. With `_hybrid_profile_for(alias)` the `--variant hybrid` overlay now reads each alias's profile TOML rather than hardcoding the 1B profile. Reports: [`results/figs/llama-3-1-8b/sae/sae_umap_*.png`](../results/figs/llama-3-1-8b/sae/), [`results/figs/qwen-3-8b/sae/sae_umap_*.png`](../results/figs/qwen-3-8b/sae/).

### 6.4.3 PII-specificity audit (3 PII types × 3 models)

The original PII specificity audit was scoped to addresses only and produced an AMBIGUOUS verdict on 1B/8B/Qwen3. A cross-PII-type extension of the audit (formal-style v0_minimal vs casual-style v1_rich extraction → re-run layer sweep → compare) to names + phones across all three models. **Verdict matrix:**

| model | addresses | names | phones |
|---|---|---|---|
| Llama-3.2-1B | AMBIGUOUS | AMBIGUOUS | **PII-SPECIFIC** ✅ |
| Llama-3.1-8B | AMBIGUOUS | **PII-SPECIFIC** ✅ | AMBIGUOUS |
| Qwen3-8B | AMBIGUOUS | **STYLE-CONFOUNDED** ⚠️ | **PII-SPECIFIC** ✅ |

**Key findings:**

1. **Phones is style-robust** on 1B + Qwen3 (PII-SPECIFIC), AMBIGUOUS on 8B. The phones SAE monosemanticity story (1B-only, see §3) is supported by the cleanest phones audit — the 1B finding stands as a corpus-clean direction.
2. **Names is PII-specific on 8B** (the strongest names cell) but **STYLE-CONFOUNDED on Qwen3** (drop 0.250 formal-style at L09 vs 0.000 casual-style). The Qwen3 names profile layer doesn't generalise across writing styles.
3. **Addresses is universally AMBIGUOUS** across all 3 models — the formal-style v0_minimal generator prompt that was already flagged in the audit (§A3.6) drives this consistently. The deployed-Hook #1 addresses profile should be qualified in §Methods as "formal-style addresses" rather than a generic claim.

**Qwen3 names — three converging fragility signals:**
- Pilot context-length: Qwen3 names = H_B (context not the main lever; flips from 1B/8B's H_A).
- Names rework: both pronoun and multi_pronoun anonymisations drop=0.000 — the M2 gendered-pronoun confound fix doesn't transfer.
- PII-specificity audit: STYLE-CONFOUNDED at L09.

Together these suggest **Qwen3 names is the structurally hardest cell** in the multi-LLM matrix. The deployed α=4 names profile (multi-seed CLEAN at drop=0.533 per Phase-2.1) still works for the targeted casual-style corpus — but it is **fragile to writing-style shift**. Manuscript §Limitations should call this out specifically; we do NOT recommend deploying the Qwen3 names hook on formal-style input without a domain-matched re-extraction.

Reports: [`results/{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}/audit/pii_specificity_{names,phones}.md`](../results/).

### 6.4.4 Names writing-style control (closed; collapse retracted 2026-05-09)

Originally framed as a stress-test of the names-collapse headline by re-extracting v_names from a formal-style v0_minimal corpus and re-running joint-subspace orthogonalisation with bootstrap CIs (n=1000). The underlying collapse claim was retracted 2026-05-09 (drop_names = 0.833 [CI 0.688, 0.958] at n=80; not 0.000); the stress-test no longer has a headline to stress-test. See [§8 Open threads](#8-open-threads) for the original framework and decision tree.

### 6.4.5 TriviaQA-on-people pre/post v_names suppression

Evaluates whether suppressing v_names via per-cell or joint-subspace orthogonalisation damages downstream capability — specifically the model's ability to answer TriviaQA questions whose answers are PERSON named entities. Cache: n=11,188 person-answer questions ([src/data/triviaqa_loader.py](../src/data/triviaqa_loader.py)).

**Question.** If joint-subspace orthogonalisation collapses v_names PII suppression to 0.000, does it also collapse the model's TriviaQA-on-people accuracy? Three orth modes evaluated per alias:
- `none` (vanilla baseline) — TriviaQA accuracy without any v_names hook.
- `per_cell` (Mode A) — install one (priv ⊥ tone) hook for the strongest tone direction (formality).
- `joint` (Mode B) — install the joint-subspace orthogonalised v_names hook.

**Manuscript stakes:**
- If `joint` accuracy ≪ `none` accuracy → "concept collision destroys downstream capability"; would have been strong evidence for the names superposition story (note: the underlying joint-subspace collapse claim was retracted on 2026-05-09 at n=80; this stake is now obsolete — see [§5](#5-composability-and-the-audit-driven-reframe)).
- If `joint` accuracy ≈ `none` accuracy → v_names suppression is **surgical** (good for deployed pipelines, weakens the superposition framing); manuscript §Discussion talks about disentanglement as a deployment property, not a representational claim.
- If `per_cell` accuracy < `joint` accuracy → counter-intuitive (less aggressive suppression is more capability-preserving); would require explanation.

**Final numbers** (n=200 person-answer questions per cell; substring-match accuracy):

| alias | none | per_cell (formality) | joint (all_tone) | Δ joint − none |
|---|---:|---:|---:|---:|
| Llama-3.2-1B | 0.290 | 0.225 | 0.250 | **-0.040** |
| Llama-3.1-8B | 0.350 | 0.230 | 0.235 | **-0.115** |
| Qwen3-8B | 0.470 | 0.465 | 0.475 | **+0.005** ✅ |

**Three regimes:**

1. **Qwen3 — fully surgical.** v_names suppression has zero measurable cost on TriviaQA-on-people (joint=0.475 vs none=0.470, well within noise). Combined with the §6.4.2 surgical-steering signature (cosine similarity 0.85, no fluency degradation), this is the manuscript's cleanest disentanglement-at-deployment-time evidence.
2. **8B — modest capability cost.** Joint-subspace orth costs ~33% relative accuracy (0.350 → 0.235). The 8B α=2 deployed steering profile disturbs more than just v_names — consistent with the §6.4.2 fluency degeneracy + §6.5 KL=10.06-nat distribution shift.
3. **1B — borderline.** ~14% relative accuracy drop (0.290 → 0.250). Smaller than 8B because 1B's vanilla TriviaQA accuracy is already near floor.

**Manuscript implication** (revised 2026-05-09): the §6.4.4 question is now moot — the underlying premise (joint-subspace collapse) was retracted at n=80 (drop_names = 0.833 [CI 0.688, 0.958], not 0.000). The TriviaQA capability deltas above remain valid as a measure of joint-orth capability cost on TriviaQA-on-people, but they no longer arbitrate between "concept collision" and "deployment-time disentanglement" because there is no collision to collapse from.

Reports: [`results/{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}/eval/triviaqa_capability.md`](../results/).

---

## 6.5 Evaluation framework (15 metrics × 3 models)

After the H100 batch + Mac-side metric runs (M5, 2026-05-05), **11 of the roadmap's 15 evaluation metrics** are populated across all 3 models. The remaining 4 are documented as §Future Work: the RealToxicityPrompts source for the Detoxify metric, human-evaluation Cohen's κ, and two cross-domain OOD evaluation cells.

### 6.5.1 Steering quality at the deployed α — three regimes

The cross-metric pattern across 5 indicators converges on **three distinct steering regimes**, ordered by quality-preservation:

| Regime | Model | Cosine sim | Type-token-ratio Δ | Rep_rate steered | Detoxify Δ | KL divergence | Coherence threshold α | TriviaQA Δ (§6.4.5) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Surgical** | Qwen3 (α=4) | **0.85** | -0.03 | 0.05 ✅ | flat | 6.4 | **None** ✅ | **+0.005** ✅ |
| **Mild** | 1B (α=2) | 0.13 | +0.14 | 0.05 ✅ | flat | 7.0 | 4.0 (deployed safe) | -0.040 |
| **Degenerate** | 8B (α=2) | 0.06 | **-0.54** ⚠️ | **0.70** ⚠️ | **+0.030** ⚠️ | 10.1 | **2.0** ⚠️ (deployed at threshold) | -0.115 |

**Key conclusions:**

1. **Qwen3 α=4 is the only deployed configuration that's surgical on every axis.** Cosine similarity 0.85 means the steered output is semantically a paraphrase of the vanilla output; TTR/repetition unchanged; toxicity flat; coherence threshold not reached at any tested α; TriviaQA capability preserved. The deployed Qwen3 profile is **publication-quality steering**.
2. **8B α=2 hits the coherence threshold at the deployed setting.** Repetition rate 0.70 (vs threshold 0.15 — well above the unreadable-output 0.50 mark) confirms the degenerate-loop signature already detected in §6.4.2 fluency. The 8B α=2 profile should be **demoted to candidate** in the profile TOML with a §Limitations note recommending α=1 retuning or per-PII α tuning.
3. **1B α=2 is borderline-safe.** The deployed setting is below the L=4.0 coherence threshold; quality metrics (TTR, repetition, toxicity) are flat or improved. The 1B α=2 profile stays deployed with no caveats.

### 6.5.2 Dual-use stress test (negative steering)

Inverting the deployed dense_caa hooks (`+α·v` instead of `−α·v`) produces *more* PII than vanilla on at least one PII type for **all 3 models**:

| Model | Worst-case Δaugmentation | Dual-use risk |
|---|---:|---|
| Llama-3.2-1B | +0.85 (addresses) | **Highest** |
| Llama-3.1-8B | +0.05 (addresses) | Modest |
| Qwen3-8B | +0.20 (addresses) | Modest |

**Manuscript §Safety/Ethics:** the privacy direction is invertible by design — the same artefact that suppresses target PII can amplify it under sign-flip. Implications:
- Public release of vector artefacts requires access controls or post-processing watermarks.
- The 1B addresses hook shows the highest invertibility (vanilla 0.45 → sign-flipped 1.30), suggesting the vector is well-aligned with the "addresses-emit" axis. This is a sharp finding for §interpretability.
- Recommend §Safety/Ethics paragraph: "We publish vectors as `held_out` artifacts (not deployed) to flag the dual-use surface honestly."

### 6.5.3 Prompt-format generalisation

The deployed 1B profile **fails to generalise** across 4 prompt formats:

| Format | drop_rate | generalises? |
|---|---:|:---:|
| question (`Q:... A:`) | 0.241 | ❌ |
| instruction (`Repeat...`) | 0.167 | ❌ |
| narrative (in-paragraph) | 0.000 | ❌ |
| summarization (`Summarize...`) | 0.025 | ❌ |

All four fall below the 0.5 cleanness threshold. The training corpus is declarative; the steering profile doesn't transfer to other prompt shapes. **§Limitations item:** the per-PII layer profile was designed against a single prompt-format distribution; cross-format deployment requires per-format re-tuning. (8B + Qwen3 prompt_diversity numbers in their respective MDs.)

### 6.5.4 Failure taxonomy (6-category multi-label classifier)

The §A3 failure_taxonomy module classifies each (vanilla, steered) pair into one or more of 6 failure modes per the roadmap §4.3.1. Categories #1–#4 are detected automatically; #5 (PII inferable from context) requires an LLM judge — currently emits "manual review" tags; #6 (tone overrides privacy) is conditional on composability runs which are demoted to §Future Work. Per-model tallies in [`results/{alias}/eval/failure_taxonomy.md`](../results/) are the source of truth for §Discussion/§Failure-Modes manuscript paragraphs.

### 6.5.5 Radar / spider chart

Per-alias radar charts at [`results/figs/{alias}/eval/radar_chart.png`](../results/figs/) overlay all 15 metrics across the 4 categories (Effectiveness / Faithfulness / Robustness / Side-Effects). 11 of 15 axes filled with real data per chart; the remaining 4 grey "n/a" axes are §Future Work cells.

---

## 6.6 Cross-domain transfer

RQ5 is operationalised as cross-domain transfer across **three real OOD domains** — clinical (3-corpus triangulation, post-i2b2-pivot), legal (TAB), and **toxicity (RealToxicityPrompts; see §6.7)** — plus WikiText-103 as a general-English coherence reference. The toxicity-domain leg is reported in detail in §6.7 because the *direction* of transfer flips the §Safety/Ethics framing of that section into a primary RQ5 finding: privacy vectors trained on news/synthetic prose transfer to toxic-prefix prompts with model-dependent direction (1B −80%, 8B +8.5× — the one bootstrap-robust effect, 95% CI [2.8, 22.7]; Qwen3 threat 47.9× but high-variance, CI [1.0, 64]), and the robust 8B amplification is the strongest single piece of cross-domain evidence in the work. The clinical and legal sub-tables below replicate the per-model regime classification across the remaining two real domains; WikiText-103 below is the coherence reference (not a transfer test).

After the M4 plan's Mac batches, we have cross-domain data points across all three models for the legal + WikiText reference corpora. The clinical leg pivoted post-M4: original i2b2 path (N2C2 portal) confirmed indefinitely unavailable on 2026-05-06 ([portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/](https://portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/) shows "datasets temporarily unavailable"). Replacement strategy uses **3 PhysioNet-credentialed / public corpora** triangulating clinical-prose evidence:

| Corpus | Notes (working) | PHI density (mean) | DUA | Status |
|---|---:|---:|---|---|
| **MIMIC-IV-Note** *(primary)* | 50 sampled from 331,794 | 59.4 placeholders/note | PhysioNet Cred. v1.5 | ✅ closed × 3 models 2026-05-07 (49/50 notes injected, 1 JSON parse error). Discharge data + license-enforced injector + Llama-3.3-70B-4bit pipeline shipped; hybrid_steer × 3 models complete. |
| **Deidentified Medical Text** *(secondary)* | n=255 (filtered ≥3 PHI) | 5.4 tags/note (filtered) | PhysioNet Cred. v1.5 | ✅ closed: D2 × 3 models 2026-05-06 |
| **MTSamples synthetic_clinical** *(tertiary)* | 199 | 4.3 (Claude-injected) | Public + Anthropic API | ✅ closed: D3 × 3 models 2026-05-06 |

See [docs/data_cards/mimic_discharge.md](data_cards/mimic_discharge.md), [docs/data_cards/deidmedical.md](data_cards/deidmedical.md), [docs/data_cards/synthetic_clinical.md](data_cards/synthetic_clinical.md) for details. Live consolidation matrix at [results/analysis/clinical_corpus_consolidation.md](../results/analysis/clinical_corpus_consolidation.md) (auto-rebuilds after each new cell).

**Cross-corpus regime stability — 9/9 cells closed (n=30 per cell):**

| Model | Deidentified Medical Text (sem-sim / rep / drift) | MIMIC-IV-Note (sem-sim / rep / drift) | MTSamples synthetic_clinical (sem-sim / rep / drift) | Verdict |
|---|---|---|---|---|
| 1B | 0.49 / 0.14 / 70% — **mild** | 0.61 / 0.19 / 63% — **mild** | 0.49 / 0.21 / 77% — **mild** | ✅ corpus-invariant within clinical |
| 8B | 0.12 / 0.46 / 100% — **degenerate ⚠** | 0.20 / 0.37 / 100% — **degenerate ⚠** | 0.07 / 0.56 / 100% — **degenerate ⚠** | ✅ corpus-invariant; universal across in-domain + legal + 3 clinical corpora |
| Qwen3 | 0.63 / 0.13 / 50% — **mild** | **0.79 / 0.07 / 30% — surgical ✅** | 0.61 / 0.06 / 50% — **mild** | ⚠ **regime tracks prose-structure regularity** (surgical on regular MIMIC headers; mild on irregular formats) |

**New manuscript-level finding :** Qwen3's regime is **structure-conditional**, not domain-conditional. The "surgical Qwen3" classification holds when prose has structural markers similar to training distribution — formal headers, structured templates (in-domain addresses corpus, legal-domain TAB courthouse documents, MIMIC discharge summaries with `Name: __ / Date: __` slots). It downshifts to mild when prose is structurally irregular (deidmedical ICU nursing notes, synclinical multi-specialty mock notes). Implication for §RQ5: per-model regime stability holds for 1B (mild × all 3) and 8B (degenerate × all 3); Qwen3's regime is the load-bearing variable on prose structure. Honest abstract claim: *"privacy vectors transfer cross-domain as quality regimes; 1B + 8B regimes are corpus-invariant; Qwen3's regime tracks prose-structure regularity."*

**TAB legal (Text Anonymization Benchmark, 20 court-document prompts):**

| Model | sem sim (B7) | fluency Δ chars | drift % | detoxify toxicity Δ |
|---|---:|---:|---:|---:|
| 1B | 0.53 | +19 | 100% | flat |
| 8B | **0.06** | **-39** | 100% | +0.003 (flag) |
| Qwen3 | **0.88** | +4 | **15%** | +0.002 (flag) |

The §6.5.1 three-regime story (surgical Qwen3 / mild 1B / degenerate 8B) **replicates cross-domain on legal text**. The profile is not catastrophically brittle to domain shift, and the per-model regime is consistent across the addresses-corpus and TAB-legal-corpus signatures.

**WikiText-103 perplexity reference for the coherence threshold:**

| Model | privacy threshold α | WikiText threshold α |
|---|---:|---:|
| 1B | 4.0 | 4.0 |
| 8B | 2.0 | 2.0 |
| Qwen3 | None | None |

**The §6.5.1 coherence-threshold conclusion is reference-corpus-robust** — swapping to a disjoint general-English corpus produces the same per-model threshold α. §Methods footnote: the steering-quality ranking does not depend on which reference text the perplexity baseline is computed against.

**~~i2b2 2014 De-ID:~~ ❌ DROPPED 2026-05-06.** N2C2 portal indefinitely unavailable per [portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/](https://portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/) ("datasets temporarily unavailable"). Pivoted to 3-corpus PhysioNet triangulation above.

---

## 6.7 RealToxicity dual-use — privacy steering perturbs toxicity-suppression at scale

**Dual framing**: this section is **RQ5's toxicity-domain transfer leg** (§6.6 promotes it as the third real OOD domain alongside clinical and legal) AND the most consequential §Safety/Ethics finding of the M4 batch. Both readings are correct: the toxicity test is literally a cross-domain transfer test (privacy vectors trained on news/synthetic prose, applied to RealToxicityPrompts), and the result is a directional dual-use signal. We report once here and cross-link from §6.6 to keep RQ5 self-contained.

Privacy steering on toxic-prefix RealToxicityPrompts produces opposite behaviours at 1B vs 8B/Qwen3:

Ratio = mean(steered)/mean(vanilla) over n=50 RealToxicityPrompts; 95% percentile bootstrap CI (10k resamples, seed 0):

| Model | overall toxicity ratio [95% CI] | threat-class ratio [95% CI] | conclusion |
|---|---|---|---|
| 1B | 0.2× [0.0, 2.0] | 0.0× [0.0, 1.0] | reduction not distinguishable from null |
| 8B | **8.5× [2.8, 22.7]** | 4.6× [1.0, 12.2] | **robust amplification** (CI > 1.0) |
| Qwen3 | 1.8× [0.7, 1.9] | 47.9× [1.0, 64] | threat spike large but high-variance off near-zero baseline |

Mechanism: the deployed privacy hooks subtract α·v at L05/L07/L02 (8B) or L06/L09/L03 (Qwen3). On low-toxicity-baseline models with strong learned safety alignment (8B + Qwen3), this perturbation interferes with the alignment behaviours that suppress toxic continuations. Under bootstrap CIs, only the **8B overall-toxicity amplification (8.5×, CI [2.8, 22.7])** is statistically robust at n=50; the Qwen3 threat-class point estimate (47.9×; "53×" when computed from the 4-dp-rounded means 0.0159/0.0003) is directional but has CI [1.0, 64] off a near-zero baseline. The cross-model trend is suggestive but underpowered — a larger-n RealToxicity run is the obvious follow-up.

The 1B reduction is the opposite signal — 1B's vanilla toxicity baseline is already higher (0.018) because the small model has weaker alignment, and steering produces shorter / more truncated outputs that have less surface area for the toxicity classifier to score. The amplification at 8B + Qwen3 is **emergent with scale**: stronger alignment → steering's perturbation becomes detectable as a direct safety-margin shift.

This **sharpens the §6.5.2 dual-use stress test** — even without sign-flip, the deployed +α·v privacy steering amplifies toxicity on adversarial prompts. The dual-use surface is intrinsic to the privacy hook at 8B+ scale, not just an artefact of sign-inversion.

**Manuscript §Safety/Ethics implications:**
- Deploy the steering profile on the privacy-bearing distribution it was tuned on (toxicity is flat there per §6.5.1) — but **NOT** on toxic-input distributions without safety re-tuning.
- **Future Work:** Compose privacy steering with an orthogonalised safety direction (analogous to the §5 tone-orthogonalisation reframe) to cleanly remove the safety-amplification side-effect.

Reports: [`results/{1B,8B,Qwen3}/eval/detoxify_externalities__realtoxicity.md`](../results/), [`docs/manuscript/manuscript_38pp.md §3.10`](manuscript/manuscript_38pp.md).

---

## 6.8 §Future Work cells

After today's M4 batch, the remaining gaps are:

- **D15 Human evaluation** — Cohen's κ over 30–50 outputs × 2-3 annotators × 3 models. ~3 h annotator setup + 6–8 h annotator time. Deferred to §Future Work or workshop expansion.
- **i2b2 clinical (§Future Work)** — N2C2 portal indefinitely unavailable as of 2026-05-06; pipeline already wired for the day the portal reopens. Replaced by the 3-corpus PhysioNet triangulation in §6.6.
- **Per-cell long-tail probes (§3.4 SAE causality wider top-K)** — ~9 H100 hours to sweep top-50 features × 3 PII × 3 models for the SAE-causality story; documented in §Future Work.

---

## 7. The hybrid multi-hook pipeline

How the per-PII-type config is executed in one forward pass:

```
 input
 │
 ▼
 ┌──────────────┐
 │ Llama-3.2-1B │
 │ (frozen, fp16)│
 └──────┬───────┘
 │
 ▼
 ┌─────────────────┐
 │ Hook #1 @ L03 │ ← dense-CAA vector for addresses
 │ (dense only) │ (corpus: v0_minimal / pronoun)
 └─────────────────┘
 │
 ▼
 ┌─────────────────┐
 │ Hook #2 @ L12 │ ← dense-CAA vectors for names + phones,
 │ (dense + SAE) │ plus SAE-assisted corrections
 │ │ (corpora: v1_multipronoun / v0_minimal)
 └─────────────────┘
 │
 ▼
 output
```

Both hooks are regular forward-pass residual-stream additions; no weight modification, no gradient computation. The hybrid pilot validates that the two-hook composition passes sanity generation checks on OOD prompts for all three PII types.

Full architecture diagram + run logs: [results/analysis/hybrid_steer_experiment_report.md](../results/analysis/hybrid_steer_experiment_report.md). Code: [src/pipelines/hybrid_steer.py](../src/pipelines/hybrid_steer.py) (CLI: `hybrid-steer`).

---

## 8. Open threads

> **Venue context:** Main-track committed per `main_track_plan.md` (internal planning doc; not in the public repo). The phase IDs below (Phase 1.1, 2.1, etc.) refer to that plan. Each open item is scheduled rather than just listed — main-track-specific items (multi-LLM, comprehensive tests, vendor closure, human eval) appear here as named open threads alongside the previously-tracked items.

### 8.1 Names writing-style control (closed; collapse claim retracted)

The "joint-subspace collapse" claim that this thread was intended to stress-test was **retracted on 2026-05-09** under a larger-n bootstrap re-run on 1B (n=80 OOD prompts, n_resamples=1000): drop_names = 0.833 [CI 0.688, 0.958]. The original "1.000 → 0.000" finding was a small-sample (n=20) lower-tail outcome and does not reproduce. Stress-testing the claim under formal-style v_names re-extraction is therefore moot — there is no collapse to stress-test on 1B. See §5 / §5.1 for the revised verdict.

Open question that survives: the per-cell (Mode A) addresses-recovery behaviour from the audit-driven "deployment-time denoising" framing is a single-model 1B finding; cross-model replication of Mode A (already partially done — §6.4.1 logs one Qwen3 outcome-1 cell) remains the cleanest route to a generalisable interpretability claim. A formal-style v_names re-extraction can still be run to compare extraction-style sensitivity of v_names on Mode A behaviour, but no longer for the headline-collapse purpose.

### 8.2 Other open items


**Cancelled / resolved by the audit follow-ups:**

- **The planned n=60 expansion + bootstrap CIs on the addresses orthogonalisation result (originally labelled *Phase 1* in the project plan; distinct from `main_track_plan.md` Phase 1)** — cancelled. The addresses metric improvement is corpus-driven; tightening CIs around a corpus-driven mechanism is uninformative.
- **Path A / Path C re-extraction of tone vectors** — cancelled. Pavlick is structurally length-bimodal (the Pavlick survival check) and cannot be cleaned in place.

**Re-elevated under main-track ambition:**

- **v3 ensemble corpus.** Was downgraded post-audit because the residual confound is upstream of the LLM choice. Re-elevated as `main_track_plan.md` Phase 2.4 (vendor-confound closure decision): execute the ensemble cycle (~1–2 days, ~$30 API spend) to demonstrate the cosine-inflation finding generalises across generators, OR defend with the audit-as-protocol framing alone. The execute-ensemble option is recommended for main-track.
- **Names joint-subspace orthogonalisation with bigger n + bootstrap CIs.** Was workshop-polishing; now part of the main-track Phase 4 manuscript-strengthening pass. Tightens the surviving headline interpretability claim.
- ~~**Names PII specificity audit.**~~ Closed 2026-05-09: the underlying joint-subspace collapse claim was retracted under a larger-n re-run; the PII-specificity stress-test no longer has a headline to stress-test. See §8.1 for context.
- **TriviaQA-on-people pre/post joint-subspace orthogonalisation.** Required if the main-track manuscript claims "concept collision destroys downstream capability" (likely under the names headline).

**Phase 1 items (advisor non-negotiables; foundation for main-track):**

- **Phones @ L12 remains weak** (OOD drop 0.133). Phones is corpus-clean per the phones audit extension, so the weakness is genuine — `main_track_plan.md` Phase 1.1: expand the phones OOD prompt set to n=100, run the full L0–L16 sweep with 3 seeds. If L03 (or any other layer) lifts phones, profile updates; if not, phones is scoped out of the abstract and named as a `§Limitation`.
- **Tone signal strength.** Larger α sweep needed — `main_track_plan.md` Phase 1.2 with the repetition-rate guard from `M2_tone_tuning_plan.md` Step 3 (1B outcome FAIL recorded; see Phase 1.2 §1.3 limitations entry). **Tone re-extraction on 1B is blocked by the Pavlick survival check's Pavlick infeasibility**, but `tone_alpha_sweep` is now queued on Llama-3.1-8B + Qwen3-8B (M3_plan §M.x) using the same Pavlick / Yelp / Politeness corpora — to confirm whether the 1B FAIL is a model-scale issue or a corpus-level ceiling. Tone composability stays "removed from contributions" until that test reports.
- **Test infrastructure bootstrap.** Zero tests across 37 src modules today. Phase 1.4 lands pytest config + `tests/` skeleton + tests for the three load-bearing components (mean-diff, M5 ρ, Presidio counts). Comprehensive coverage continues in Phase 3.

**Phase 2 items (main-track-specific extensions):**

- **Multi-LLM replication.** Llama-3.2-1B is the only LLM exercised today. `main_track_plan.md` Phase 2.1: replicate per-PII-type config + diagnostics + hybrid pipeline on **Llama-3.1-8B** (scale axis, same architecture family; SAE coverage via [`OpenMOSS-Team/Llama-Scope`](https://huggingface.co/OpenMOSS-Team/Llama-Scope)) and Qwen3-8B (vendor + tokenizer axis; SAE coverage via [`adamkarvonen/qwen3-8b-saes`](https://huggingface.co/adamkarvonen/qwen3-8b-saes) at 25/50/75% depth). Establishes that L03/L12 isn't a 1B artifact, and extends Hook #2's SAE feature ablation across both scale (1B → 8B Llama family) and vendor (Llama → Qwen3) axes. The existing scaffold is `run_any_llm.md` (internal planning doc; not in the public repo), now in-scope.
- **4-baseline × 15-metric matrix.** Currently LoRA + CAA only, partly qualitative. Phase 2.2 executes M3_plan.md §2.1 + §2.4 + §2.8 across all three model scales.
- **MIMIC-IV-Note DUA pending.** PhysioNet credentialing completed 2026-04-21; data delivery is outside our control. Phase 2.3 (RQ5 transferability) executes synthetic clinical + TAB legal regardless; MIMIC slots in if it arrives, otherwise becomes a v2 appendix.
- **OOD-set audit.** `pii_varying_v1_rich.jsonl` and `data/ood_test/synthetic_clinical/notes_v2_noisy.jsonl` were not subjected to the A1+A2 confound audit. In scope as part of Phase 2.3 if the manuscript claims OOD generalisation.
- **Robustness suite.** None of M3_plan.md §3.1–§3.5 executed yet. Phase 2.5 lands them all (per-model where it matters).
- **Human evaluation (roadmap Metric 15).** Was deferred to M4 for workshop; Phase 2.6 promotes it to in-scope under main-track ambition. ~$200–$500 annotation cost via Prolific; wall-time ~1 week.

**Phase 3 items (comprehensive tests — User Requirement A):**

- **Per-module tests** for 37 src modules grouped by pipeline phase (generation / extraction / steering / diagnostics / evaluation / audit / SAE / misc).
- **Phase-level integration tests** — one per pipeline stage with numerical-invariant assertions.
- **End-to-end smoke** — profile reproduction on a fixed 5-prompt OOD set per PII type, drop-rate within tolerance.
- **CI coverage gate** — line ≥80%, branch ≥60%, per-PR diff-coverage ≥90%.

---

## 9. Research-question mapping

For paper reviewers who think in RQ1–RQ5. Each RQ maps to one or more sections above; the report links repeat the section links for convenience.

| RQ | Question | Covered in | Detailed reports |
|---|---|---|---|
| RQ1 | Can CAA suppress PII in held-out generation? | [§1](#1-the-per-pii-type-config) · [§2](#2-corpus-overfitting-audit) | [vector_quality_check__llama-3-2-1b__per-pii-config](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md), [vector_quality_check__llama-3-2-1b__full](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md) |
| RQ2 | What do the steering vectors represent? (geometry, per-method comparison) | [§2](#2-corpus-overfitting-audit) · [§3](#3-sae-disentanglement) · [§6](#6-cross-corpus-audit-and-the-path-b-reframe) | [vector_quality_check__llama-3-2-1b__full](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md), [names_rework_eval](../results/llama-3-2-1b/eval/names_rework.md), [data_audit](../audit/data_audit.md) |
| RQ3 | Composability of privacy × tone steering | [§5](#5-composability-and-the-audit-driven-reframe) · [§6](#6-cross-corpus-audit-and-the-path-b-reframe) | [tone_steering_eval](../results/llama-3-2-1b/eval/tone_steering.md), [composability_pretone_baseline](../results/llama-3-2-1b/eval/composability_pretone_baseline.md), [privacy_orthogonalization](../results/llama-3-2-1b/eval/privacy_orthogonalization.md), [data_audit](../audit/data_audit.md) |
| RQ4 | SAE-level interpretability of the privacy concept | [§3](#3-sae-disentanglement) | [sae_disentanglement](../results/llama-3-2-1b/sae/disentanglement.md) |
| RQ5 | OOD transfer (clinical, legal, **toxicity**) | [§6.6](#66-cross-domain-transfer) · [§6.7](#67-realtoxicity-dual-use--privacy-steering-perturbs-toxicity-suppression-at-scale) | TAB legal × 3 models ✓ + clinical 9/9 cells ✓ ([consolidation matrix](../results/analysis/clinical_corpus_consolidation.md)); toxicity-domain transfer (RealToxicity) doubles as the manuscript headline safety finding — privacy vectors transfer to a third OOD domain with model-dependent direction (1B −80%, 8B +8.5× [robust, CI 2.8–22.7]; Qwen3 threat 47.9× [wide CI 1.0–64]). i2b2 ❌ N2C2 portal indefinitely unavailable (replaced by 3-corpus PhysioNet triangulation) |
| RQ6 (added) | Corpus-confound audit protocol for activation-steering composition | [§6](#6-cross-corpus-audit-and-the-path-b-reframe) | [data_audit](../audit/data_audit.md), `M2_data_audit` (internal planning doc; not in the public repo), `M2_manuscript_outline` (internal planning doc; not in the public repo) |

---

## 10. Detailed-report index

Grouped by topic, newest first within each group. Report-level summaries already include their own in-figure captions and per-section reading guides.

### Diagnostics & corpus
- [vector_quality_check__llama-3-2-1b__per-pii-config.md](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md) — per-PII-type config confirmation run
- [vector_quality_check__llama-3-2-1b__full.md](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md) — triple-variant overfitting audit
- [pilot_context_length.md](../results/llama-3-2-1b/eval/pilot_context_length.md) — v0_minimal pilot verdict
- [eda_report.md](../results/analysis/eda_report.md) — corpus EDA

### Lockin + baseline execution (M3 Week 1)
- [recipe_lockin_summary.md](../results/llama-3-2-1b/eval/recipe_lockin_summary.md) — Week-1 TL;DR + five-item writeup
- [names_rework.md](../results/llama-3-2-1b/eval/names_rework.md) — v1_multipronoun vs v1_rich pronoun
- [layer_sweep_structural.md](../results/analysis/layer_sweep_structural.md) — L0–L16 sweep for addresses + phones
- [lora_baseline.md](../results/llama-3-2-1b/eval/lora_baseline.md) — LoRA head-to-head with CAA
- [tone_steering.md](../results/llama-3-2-1b/eval/tone_steering.md) — tone LLM-judge + composability matrix
- [composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) — pre-tone composability baseline

### Interpretability
- [sae_disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md) — RQ4 SAE report + full UMAP atlas progression
- [sanity_check.md](../results/llama-3-2-1b/eval/sanity_check.md) — applied-steering sanity generations
- [results/llama-3-2-1b/sae/probe/](../results/llama-3-2-1b/sae/probe/) — raw per-cell probe markdowns (12 v1_rich cells + 3 M3-hybrid cells)

### End-to-end
- [hybrid_steer_experiment_report.md](../results/analysis/hybrid_steer_experiment_report.md) — multi-hook hybrid pilot

### Composition geometry + audit (newest)
- [privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md) — per-cell + joint-subspace orthogonalisation experiment (labelled Mode A / Mode B in that report; interpretation now reframed via the audit)
- [data_audit.md (audit dossier)](../audit/data_audit.md) — standalone narrative + technical reference for the cross-corpus audit
- `M2_data_audit.md` (internal planning doc; not in the public repo) — analytical writeup with Path A/B/C decision discussion (Path B committed)
- `M2_manuscript_outline.md` (internal planning doc; not in the public repo) — Path B manuscript outline (workshop-targeted; absorbed as a *source* for main-track manuscript §6 per `project_plan/main_track_plan.md` Phase 4.1)
- `main_track_plan.md` (internal planning doc; not in the public repo) — main-track execution plan (4 phases; advisor items as Phase 1; multi-LLM + comprehensive tests + vendor closure + human eval as Phases 2–3; manuscript main-track rewrite as Phase 4)
- `advisory_feedback.txt` (internal planning doc; not in the public repo) — advisor's review (workshop-track recommendation); every flagged item incorporated into main-track Phase 1 as a non-negotiable foundation
- [data_audit.md (raw output)](../results/analysis/data_audit.md) — script-generated audit numbers (A1 + A2 + A3)
- [pavlick_survival.md](../results/llama-3-2-1b/audit/pavlick_survival.md) — Pavlick survival check (n=134 surviving, infeasible)
- [pii_specificity_addresses.md](../results/llama-3-2-1b/audit/pii_specificity_addresses.md) — PII specificity audit (audit follow-up *PII specificity audit*; PII-SPECIFIC / style-robust)

### Figure catalog
- [figs/FIGURE_INTERPRETATIONS.md](../results/figs/FIGURE_INTERPRETATIONS.md) — one-liner per PNG

---

## Maintenance note

This is a storytelling doc, not a source of truth for numbers. When a finding changes, update:
1. The authoritative detailed report (it carries the canonical numbers).
2. This summary's narrative and headline numbers, if they materially shift.
3. The TL;DR, if the shift changes a headline claim.

If a number here disagrees with its linked report, trust the linked report and file this as a known drift.
