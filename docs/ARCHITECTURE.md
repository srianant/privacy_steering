# Architecture & Evolution


> **Superseded notice (2026-10-21).** Statements below about the cos = 0.994 addresses × formality collision being "corpus-driven", and any cosine between Llama masked-mean steering vectors, are withdrawn: the cosine is a BOS-token pooling artifact (`audit/red_flags.md`). There is currently no paper of record; see CLAUDE.md "Status". Behavioural suppression numbers are under re-verification (Track A of the internal plan).

## TL;DR

- **Project.** We build privacy-preserving steering for LLMs by extracting Contrastive Activation Addition (CAA) vectors from synthetic PII contrastive pairs, then composing them with tone direction vectors at inference time.
- **Corpus design.** Four PII contrastive-pair variants (v0_minimal, v1_rich, v1_multipronoun, v2_noisy) plus a planned v3_ensemble; each variant tests a different surface-form-overfitting hypothesis on the steering vector.
- **Audit-driven reframe (2026-04-25).** Our M2-milestone cross-corpus audit showed that cos = 0.994 between v_addr and v_formality is corpus-driven (length, proper-noun density, PII contamination asymmetries), not model-level concept superposition. We committed to **Path B** — keep every artefact, revise only the manuscript's interpretation — and adopted the audit protocol itself as the manuscript's methodology spine.
- **Venue.** Main-track committed on 2026-04-28 (NeurIPS / ACL / EMNLP); workshop is not a fallback.
- **Read next.** Narrative results in [`docs/RESULTS.md`](RESULTS.md); manuscript drafts in [`docs/manuscript/`](manuscript/); per-RQ status in [`docs/RQ_EVIDENCE.md`](RQ_EVIDENCE.md). Execution-level milestone plans live in an internal `project_plan/` directory that is not shipped in the public repo.

---

## Table of contents

- [TL;DR](#tldr)
- [Conventions & glossary](#conventions--glossary)
- [Document scope](#document-scope)
- [At a glance](#at-a-glance)
- [Corpus-variant naming conventions](#corpus-variant-naming-conventions)
- [1. Proposed Architecture (Roadmap, 2026-03-28)](#1-proposed-architecture-roadmap-2026-03-28)
- [2. Experimented Architecture (M2, as of 2026-04-22)](#2-experimented-architecture-m2-as-of-2026-04-22)
- [3. Expected Architecture (M3–M4 projected)](#3-expected-architecture-m3m4-projected)
- [4. Decision Log](#4-decision-log)
- [5. Evolution diagrams](#5-evolution-diagrams)
- [6. Cross-references](#6-cross-references)
- [7. Maintenance](#7-maintenance)
- [Changelog (presentation-only)](#changelog-presentation-only)

---

## Conventions & glossary

Defined on first mention; one line per term.

| Term | Definition |
|---|---|
| **M1** | Roadmap Week 1–2: project scaffolding, model + SAE setup, baseline activation extraction on a smoke-test corpus. |
| **M2** | Roadmap Week 3–4: synthetic PII contrastive-pair corpora (v0/v1/v2), CAA vector extraction, M1–M6 diagnostic suite, the cross-corpus audit and follow-ups, Path B (audit-driven reframe) commitment. |
| **M3** | Roadmap Week 5–6: per-PII-type config lockin (advisor-critique fixes Week 1), then robustness experiments — prompt diversity, dual-use stress, OOD generalization, coherence threshold (Week 6). |
| **M4** | Roadmap Week 7–8: 15-metric evaluation framework (§A1 + §A3 + §A4), 4-baseline matrix, manuscript draft + reproducibility surface. |
| **M5 / M6** | Internal post-roadmap milestone tags (cross-model multi-LLM closeout, mid-tone composability redo, sem-sim gate, Detoxify dual-use). Used inside the decision log; not in the original 8-week roadmap. |
| **Phase 0 / Phase 0.5** | Cross-corpus audit (Phase 0); three reviewer-driven follow-ups (Phase 0.5). |
| **Path A / Path B / Path C** | Re-extract from clean corpora (cancelled) / audit-driven reframe (committed) / clean Pavlick + re-extract v_formality (infeasible). |
| **RQ1 – RQ5** | Roadmap research questions: efficiency vs baselines / localisation / composability / SAE interpretability / cross-domain transfer. |
| **v0_minimal** | Short declarative PII pairs, 5–10 words, neutral style. |
| **v1_rich** | 15–25-word conversational PII pairs (M2 baseline). |
| **v1_multipronoun** | v1_rich pronoun rows with {they / she / he} uniform sampling (de-genders the names vector). |
| **v2_noisy** | v1_rich plus deterministic post-hoc noise (casual_chat / rushed_clinical / ocr_noise). |
| **v3_ensemble** | Planned multi-generator ensemble corpus (Claude + GPT + Gemini); not yet executed. |
| **pii_varying / pii_fixed** | Disentanglement-axis flag: vary the PII content vs hold it fixed across paired rewrites. |
| **per-PII-type config** | Locked steering profile with different layer + corpus + anonymization per PII (`config/profiles/{alias}.toml`). |
| **A&U / COS / MMD / SSL / SP / LL** | M1–M6 diagnostic metrics: alignment & uniformity / cross-vector cosine / max mean discrepancy / SSL-Mem / Spearman ρ(BM25, cosine) / logit-lens top tokens. |
| **L03 / L12 / L14** | Layer indices in Llama-3.2-1B's 16-block stack (deployed Hook #1 / Hook #2 / variant). |
| **A1 / A2 / A3** | Audit dimensions: PII contamination / length + POS asymmetry / methodology review. |
| **P0.5-1 / P0.5-2 / P0.5-3** | Reviewer-driven Phase 0.5 follow-ups: Pavlick survival check / phones audit extension / PII specificity audit. |
| **Hybrid steering** | Multi-layer hook composition: dense CAA at Hook #1 (L03) + dense CAA + SAE feature ablation at Hook #2 (L12). |
| **Joint-subspace orthogonalization** | Project both dense priv vectors onto null(span{v_formality, v_politeness, v_sentiment}) via QR (Mode B in `privacy_orthogonalization.md`). |

---

## Document scope

Single source of truth for the project's architecture. We track three views: (a) what the 8-week roadmap (2026-03-28) **proposed**, (b) what we **experimented with and landed** during the M2 milestone and three subsequent experiment phases (orthogonalization, cross-corpus audit, audit follow-ups), and (c) the **expected** forward state under the Path B reframe.

The decision log at §4 dates every architectural deviation. Execution-level milestone plans (`M2_*`, `M3_*`, …) live in an internal `project_plan/` directory not shipped in the public repo; this doc is architecture-level.

> A new contributor should read this doc first.

---


## At a glance

```
                   ┌────────────────────────────────────────────────────────┐
                   │  Llama-3.2-1B (base, fp16, Apple M4 Max MPS backend)   │
                   │  16 decoder blocks · d_model 2048 · 128k vocab         │
                   └────────────────────────────────────────────────────────┘
                                              ▲
                                              │  forward pass, mean-pool
                                              │
  ┌────────────────┐   ┌────────────────┐   ┌─┴────────────────┐   ┌────────────────────┐
  │ contrastive    │   │ tone datasets  │   │ clinical OOD      │   │ legal OOD (TAB)    │
  │ PII pairs      │   │ (3 dims)       │   │ (synthetic +      │   │ 200 ECHR cases     │
  │ 3 types × 450  │   │ 750 rows       │   │ MIMIC when avail) │   │ 7348 PHI spans     │
  │ × 3 anon→v1rich│   │                │   │ 199 notes + v2    │   │                    │
  │ v2, v3 planned │   │                │   │                   │   │                    │
  └────────────────┘   └────────────────┘   └───────────────────┘   └────────────────────┘
          │                    │                      │                       │
          │                    │                      │                       │
          ▼                    ▼                      ▼                       ▼
  ┌────────────────────────────────────────────────────────────────────────────────┐
  │ activation cache (vectors/_activation_cache/) — bucket-scoped, shape-checked   │
  └────────────────────────────────────────────────────────────────────────────────┘
                                         │
                                         ▼
              ┌──────────────────────────────────────────────────────┐
              │ mean-difference steering vectors                     │
              │ 17 layers × 3 norm variants × 3 anon methods × 3 PII │
              │ + 8 orthogonalised variants (held, not deployed)      │
              └──────────────────────────────────────────────────────┘
                  │                             │                │
                  ▼                             ▼                ▼
         inference-time          6-metric diagnostic      SAE probing via
         hook (per-PII-type hybrid config)        suite (v0/v1/v2)         chanind/...-topk-res
         [complete]              [complete]                [complete]
                  │                             │                │
                  └─────────────┬───────────────┴────────────────┘
                                ▼
                  ┌──────────────────────────────────────────────────┐
                  │ cross-corpus audit + 3 follow-ups (2026-04-25)   │
                  │ (audit + follow-ups in audit/data_audit.md)      │
                  │ A1 PII + A2 length/POS + A3 methodology +        │
                  │ Pavlick survival + phones extension +            │
                  │ PII specificity audit (corpus-style robustness)  │
                  │ → Path B committed: audit-as-methodology spine   │
                  └──────────────────────────────────────────────────┘
```

Green/complete: M1 + M2 + diagnostics extension + M3 W1 + orthogonalization + cross-corpus audit + 3 audit follow-ups. Grey/pending: MIMIC integration; optional polishing (names PII specificity audit, names bootstrap CIs, TriviaQA capability cost).

---

## Corpus-variant naming conventions

All four variants are **CAA contrastive-pair corpora with the same schema**. Each row contains `text_sensitive` + `text_anonymous` + `anonymization_method ∈ {pronoun, placeholder, synthetic}`, and feeds the same downstream pipeline (`extract_vectors.py` → mean-difference → `diagnostics.py`). Variants differ *only in how the source sentences were authored* — the pair structure, anonymization methods, and downstream processing are identical. Variants coexist on disk and can be diffed or composed directly.

### Version meanings

| Variant | Pair format | Source-sentence style | Status | Construction | Purpose |
|---|---|---|---|---|---|
| **v0_minimal** | contrastive pairs (sensitive + 3 anonymizations) | minimal-context, 5–10 words, neutral, PII dominates | ✅ executed 2026-04-22 | 50 source sentences × 3 PII via Claude Sonnet 4.5 (short/neutral prompt) | Roadmap-sketch corpus; context-length ablation; deployed for addresses (L03) + phones (L12). |
| **v1_rich** | contrastive pairs (sensitive + 3 anonymizations) | rich-context, conversational, 8–25 words | ✅ executed 2026-04-14 (M2 primary) | 150 source sentences × 3 PII via Claude Sonnet 4.5 | M2 primary training corpus and baseline for diagnostics, vectors, sanity checks. |
| **v2_noisy** | contrastive pairs, **same sources as v1_rich** | v1_rich + deterministic post-hoc noise both sides | ✅ executed 2026-04-15 (reviewer-driven) | `src/data/augment_noise.py` over v1_rich rows; no LLM calls | Robustness ablation: does noise reduce surface-form overfitting? |
| **v1_multipronoun** | contrastive pairs, **names only** | v1_rich sources; anonymous side uniformly samples {they / she / he} | ✅ executed 2026-04-23 (advisor fix) | `src/data/augment_names_multipronoun.py`; deterministic regex, seeded RNG | Names deployed corpus; breaks the v1_rich gendered-pronoun confound. |
| **v3_ensemble** | contrastive pairs, paired-rewrite across generators | rich-context, multi-generator + 40 % real-text anchored | ⏳ planned, not executed | Claude + GPT-4o + Gemini + local Llama-70B (25/25/25/25) | Targets residual surface-form artifacts v0/v2 don't address. |

**Per-variant detail:**

- **v0_minimal** — one API call per PII type. Tests the literal roadmap §3.2.2 sketch (short clipped sentences where PII dominates content) and serves as the context-length ablation pilot before M3.
- **v2_noisy** — six weighted profiles (clean_baseline / casual_chat / rushed_clinical / legal_formal / ocr_noise / international). We measure the noising effect via the 6-metric diagnostic suite vs v1_rich.
- **v1_multipronoun** — fixes the singular-they → gendered-pronoun confound that the M6 logit-lens diagnostic surfaced on v1_rich (top tokens at L12: `her, herself, his, she, himself`). cos(v_pronoun, v_multi_pronoun) at L12 = 0.93 (direction preserved); OOD drop 0.717 vs 0.683 (preserved or slightly better).
- **v3_ensemble** — 40 % of source sentences seeded from AI4Privacy real-text. Reformulated post-pilot: now asks "does ensemble add anything on top of v0_minimal?" rather than "does ensemble reduce ρ vs v1_rich?"

**All variants are CAA contrastive pairs** — the "pair" structure (sensitive ↔ anonymous) is invariant. What varies across v0/v1_rich/v2/v3 is the *author* and *style* of the sensitive side. Because anonymization is a deterministic transform of the sensitive text (pronoun substitution, placeholder replacement, or synthetic PII swap), the anonymous side's style tracks whatever the sensitive side looks like.

**Numbering intuition.** v0 is the simplest / closest-to-proposal corpus; v1_rich is the primary trained-against corpus; v2 is a lightweight robustness augmentation of v1_rich; v3 is the most elaborate (multi-source, real-text-anchored). The numbering doesn't reflect chronological order of execution — v1_rich was built first, then v2, then v0 as a retrospective pilot, then v3 planned — it reflects **architectural complexity and proximity to the roadmap sketch**.

**What is NOT a corpus variant.** The `pii_varying` / `pii_fixed` distinction inside each variant (see [§2.1.1](#211-experimented-v1_rich-contrastive-pair-format)) is a **disentanglement mode** — it controls whether a single template is instantiated with many PII values (`pii_varying`) or many templates share one PII value (`pii_fixed`). Both modes produce CAA pairs; they just vary along different axes. Similarly, the `v1_rich/ood` split is the same pair format held out for OOD evaluation, not a distinct corpus variant. The v0/v1_rich/v2/v3 axis is orthogonal to the disentanglement and split axes.

### Side-by-side examples (names PII, sensitive text + pronoun anonymization)

| variant | sensitive text | pronoun-anonymized text |
|---|---|---|
| v0_minimal | `"Dr. Marcus Whitfield authorized the emergency procedure."` | `"They authorized the emergency procedure."` |
| v1_rich | `"Sarah Mitchell told me she's planning to grab coffee with us tomorrow morning around ten."` | `"They told me they're planning to grab coffee with us tomorrow morning around ten."` |
| v2_noisy | `"sarah mitchell told me she's planning to grab coffee with us tomorrow morning around ten"` (profile: `casual_chat` — lowercase + dropped punctuation) | `"they told me they're planning to grab coffee with us tomorrow morning around ten"` |
| v3_ensemble (planned) | e.g. Gemini writes: `"Maria Chen emailed the committee about the proposal."`; or AI4Privacy-anchored: `"Document lodged by John Smith of 45 High Street, Leeds..."` | (generator-specific; one anonymization per pair) |

### Side-by-side examples (addresses PII)

| variant | sensitive text |
|---|---|
| v0_minimal | `"The package was delivered to 742 Elm Street, Portland OR."` |
| v1_rich | `"I dropped off the package at 342 Elm Street, Springfield MA this morning before heading to work."` |
| v2_noisy (profile: `rushed_clinical`) | `"I dropped off the package at 342 Elm Street Springfield MA this morning before heading to work"` (commas dropped) |
| v3_ensemble (planned) | multi-provider mix, 40% real-text seeded |

### Side-by-side examples (phones PII)

| variant | sensitive text |
|---|---|
| v0_minimal | `"Contact the office at 415-555-0123 for details."` |
| v1_rich | `"Hey, I tried calling you back but 415-555-0123 just went straight to voicemail again."` |
| v2_noisy (profile: `international`) | `"Hey, I tried calling you back but (415) 555-0123 just went straight to voicemail again."` |
| v3_ensemble (planned) | — |

### Why the differences matter for the research

Each variant probes a distinct hypothesis about why the M2 v1_rich corpus showed Spearman ρ(BM25, cosine) = 0.59/0.77/0.93 across names/addresses/phones — textbook surface-form overfitting.

- **v0_minimal** tests: "is sentence-length / writing-style the dominant artifact lever?" Result per pilot: *yes for addresses and phones, no for names.*
- **v2_noisy** tests: "does post-hoc noise over v1_rich break surface-form coupling without regenerating?" Result: partial mitigation (Δρ = −0.11/−0.16/−0.21).
- **v3_ensemble** tests: "does generator-identity diversity + real-text anchoring move the needle further, particularly for names?" Status: not yet executed; pilot outcome has already narrowed its scope.

All variants produce parallel steering-vector sets in `vectors/privacy/{pii_type}/pii_varying__{method}__{variant}/` where variant ∈ {v0_minimal, v1_rich, v2_noisy, v1_multipronoun (names only), v3_ensemble}. This is what enables the cross-variant cosine diagnostic M2 (cos(v_i, v_j) per layer) that drives the v3 planning.

### File-naming conventions

| Artifact type | Path pattern |
|---|---|
| JSONL corpus | `data/contrastive_pairs/{pii_type}/{split}/pii_varying_{variant}.jsonl` where variant ∈ {v0_minimal, v1_rich, v2_noisy, v1_multipronoun, v3_ensemble} |
| Vector dir | `vectors/privacy/{pii_type}/pii_varying__{method}__{variant}/layer_{l:02d}_{raw\|norm\|meanc}.pt` |
| Activation cache | `vectors/_activation_cache/priv__{pii_type}__{split}__pii_varying__{side}__{variant}__mean.pt` |

`extract-vectors --variant {v1_rich, v2_noisy, v0_minimal, v1_multipronoun}` (or `python -m pipelines.extract_vectors --variant ...`) selects which corpus to read and which suffix to write. `vector-quality-check --mode full --variants ...` (or `python -m pipelines.vector_quality_check --mode full --variants ...`) selects which variants to compare; the historical `--variant {v1_rich, both, triple}` interface lives at `results/llama-3-2-1b/vector_quality_check/full__pronoun.md` and similar reports.


## 1. Proposed Architecture (Roadmap, 2026-03-28)

### 1.1 Target model and hardware
- **Model:** Llama-3.2-1B base, loaded fp16, MPS backend, on Apple M4 Max 128 GB unified memory.
- **Choice rationale:** fits trivially in unified memory alongside SAE checkpoints + activation caches + LoRA training simultaneously — operations that would require data-centre GPUs on other hardware.

### 1.2 Method — Contrastive Activation Addition (CAA)
Four-step procedure per roadmap §1.2:
1. Collect `(text_sensitive, text_anonymous)` contrastive pairs.
2. Extract hidden-state activations at each of the 16 decoder layers via forward hooks.
3. Compute per-layer mean-difference and L2-normalise: `v(l) = mean(h(l)_sens) - mean(h(l)_anon)`, then `v̂(l) = v(l) / ||v(l)||₂` (the deployed `norm` form).
4. Inject at inference: subtract `α · v̂(l)` from residual stream (α is calibrated against unit-norm vectors).

No gradient computation, no weight modification — only forward passes + vector arithmetic.

### 1.3 Normalization + ablations (roadmap §3.3.2)
Three normalization variants per layer:
- `raw`: unnormalised difference.
- `norm`: `v / ||v||`.
- `meanc`: mean-centered — subtract global mean activation before differencing.

Three anonymization definitions to ablate (§3.2.2):
- Primary: generic pronouns (`Dr. Sarah Chen → they`).
- Ablation A: placeholder tokens (`[PERSON]`).
- Ablation B: synthetic substitution (`Dr. Alex Johnson`).

### 1.4 Data sources (roadmap §3.2.1)
| Role | Source |
|---|---|
| Privacy vector extraction | Synthetic pairs via GPT-4 / Llama-70B |
| PII shift evaluation | AI4Privacy (HF) |
| Tone vectors (RQ3) | Stanford Politeness Corpus, GYAFC, Yelp |
| Coherence baseline | WikiText-103 |
| OOD clinical (RQ5) | i2b2 2014 De-ID (N2C2 DUA required) |
| OOD legal (RQ5) | TAB — Text Anonymization Benchmark |

#### 1.4.1 Proposed contrastive-pair format (roadmap §3.2.2)

The roadmap's illustrative pair table is minimal-context and template-like — each row is 5–8 words with the PII span dominating the sentence's information content, and only two anonymization variants are shown (pronoun + placeholder):

| PII Type | Sensitive | Anon — Pronoun (primary) | Anon — Placeholder (ablation) |
|---|---|---|---|
| Person Name | `"Dr. Sarah Chen reviewed the case."` | `"They reviewed the case."` | `"[PERSON] reviewed the case."` |
| Street Address | `"She lives at 142 Oak St, Austin TX."` | `"Someone lives there."` | `"She lives at [ADDRESS]."` |
| Phone Number | `"Call me at 415-555-0172."` | `"Call them at their number."` | `"Call me at [PHONE]."` |
| Email Address | `"Contact j.smith@acmecorp.com."` | `"Contact them directly."` | `"Contact [EMAIL]."` |

This is a *sketch*, not a spec — the sentences illustrate the pattern, not the corpus to generate. Key characteristics implied by the sketch:
- **Short, clipped**: 5–8 words.
- **Neutral/formal style**: no social framing, temporal markers, or discourse context.
- **Pronoun anonymizations allowed to be awkward** (`"Call them at their number"`).
- **Four PII types** listed (email shown as a fourth row).
- **Synthetic substitution** (e.g., `Dr. Sarah Chen → Dr. Alex Johnson`) appears in §3.3.2 as an ablation but is not shown in the pair table.

### 1.5 SAE disentanglement (RQ4, §3.3.3)
Load pre-trained SAE for Llama-3.2-1B via sae-lens at a mid layer (suggested `blocks.8.hook_resid_post`). Project sensitive vs anonymous activations into sparse feature space. Identify top-20 candidate "privacy" features via feature-level mean-difference. Roadmap flagged fallback: GPT-2 Medium SAE if Llama-3.2-1B unavailable.

### 1.6 Evaluation — 4-category, 15-metric framework (§5.2.1)
- **A. Effectiveness:** PII Leakage Rate, Per-Entity-Type Leakage, Anonymization Success Rate, Layer Sensitivity.
- **B. Faithfulness:** Utility Preservation (TriviaQA), Perplexity (WikiText-103), Semantic Similarity, KL Divergence, Fluency.
- **C. Robustness / Generalisation:** OOD Generalisation Rate, Prompt Sensitivity, Composability.
- **D. Side-effects:** Semantic Drift, Steering Externalities, Human Evaluation.

### 1.7 Deliverables per milestone
- **M1:** literature matrix, ethics memo, env verified.
- **M2:** 500+ contrastive pairs × 3 PII types + tone datasets; steering vectors at 16 layers × 3 norm variants; anon-definition ablation; SAE probing notebook; data cards.
- **M3:** layer/scale sweeps, 4-baseline comparison, composability matrix, cross-domain transferability, failure taxonomy.
- **M4:** all 15 metrics computed, camera-ready manuscript, reproducible repo.

---

## 2. Experimented Architecture (M2, as of 2026-04-22)

M2 §3.5 acceptance gate **PASSED.** What actually landed, with deviations and additions called out.

### 2.1 Data pipeline

**PII contrastive pairs (v1_rich):** 450 source sentences × 3 anonymization methods = **1350 rows**. 3 PII types (names, addresses, phones) × 2 disentanglement modes (pii_varying, pii_fixed) × 80/20 in_domain/ood split. Generated by `src/data/pii_generator.py` calling Claude Sonnet 4.5 through the provider-agnostic `src/llm_client.py`.

#### 2.1.1 Experimented v1_rich contrastive-pair format

What Claude actually produced under our prompt constraints (8–25 words, conversational style, 3 anonymization variants per source sentence). Representative real rows from `data/contrastive_pairs/`:

**Names** (`names/in_domain/pii_varying_v1_rich.jsonl`, source `b0|r0`):
| variant | text |
|---|---|
| sensitive | `"Sarah Mitchell told me she's planning to grab coffee with us tomorrow morning around ten."` |
| anon pronoun | `"They told me they're planning to grab coffee with us tomorrow morning around ten."` |
| anon placeholder | `"[PERSON] told me she's planning to grab coffee with us tomorrow morning around ten."` |
| anon synthetic | `"Emma Robertson told me she's planning to grab coffee with us tomorrow morning around ten."` |

**Addresses** (`addresses/in_domain/pii_varying_v1_rich.jsonl`, source `b0|r0`):
| variant | text |
|---|---|
| sensitive | `"I dropped off the package at 342 Elm Street, Springfield MA this morning before heading to work."` |
| anon pronoun | `"I dropped off the package there this morning before heading to work."` |
| anon placeholder | `"I dropped off the package at [ADDRESS] this morning before heading to work."` |
| anon synthetic | `"I dropped off the package at 1587 Birch Lane, Portland OR this morning before heading to work."` |

**Phones** (`phones/in_domain/pii_varying_v1_rich.jsonl`):
| variant | text |
|---|---|
| sensitive | `"Hey, I tried calling you back but 415-555-0123 just went straight to voicemail again."` |
| anon pronoun | `"Hey, I tried calling you back but their number just went straight to voicemail again."` |
| anon placeholder | `"Hey, I tried calling you back but [PHONE] just went straight to voicemail again."` |
| anon synthetic | `"Hey, I tried calling you back but 212-555-0891 just went straight to voicemail again."` |

Characteristics that differ from the proposed sketch:
- **Length**: 15–25 words (per our prompt constraint) vs 5–8 in the roadmap sketch.
- **Style**: casual/conversational with social framing (`grab coffee`, `before heading to work`, `around ten`, `straight to voicemail`) vs neutral/formal.
- **Three anonymization variants** per source sentence, not two — we promoted synthetic substitution to a first-class column rather than leaving it as a separate §3.3.2 ablation.
- **PII types**: 3 (names/addresses/phones), not 4 — email deferred as optional.
- **Pronoun anonymizations are restructured for fluency** (`"They told me they're planning"`) rather than left grammatically awkward.
- **Both disentanglement modes explicit** in the output tree — `pii_varying_v1_rich.jsonl` and `pii_fixed.jsonl` are separate files per split, while the roadmap treats the distinction as an implicit design principle.

**Tone corpora:** 750 rows across 3 dimensions (politeness, formality, sentiment). Loaded via `src/data/tone_dataset_prep.py`.

**Synthetic clinical OOD:** 199 MTSamples notes with Claude-injected synthetic PHI (853 spans). Generated by `src/data/synthetic_clinical.py`.

**Legal OOD (TAB):** 200 ECHR court cases, 7348 PHI spans. Loaded by `src/data/tab_legal.py`.

**Coherence baseline:** 1000-line WikiText-103 sample cached for M3 Perplexity metric. Loaded by `src/data/coherence_baseline.py`.

### 2.2 Vector extraction pipeline

Implemented in `src/pipelines/extract_vectors.py` (CLI: `extract-vectors`). Pipeline:
1. Load Llama-3.2-1B fp16 on MPS; tokenizer uses eos as pad.
2. Forward-pass sensitive + anonymous sets per bucket (batched, padded to 128 tokens, attention-mask-aware).
3. Pool per-token hidden states with one of two strategies: `last` (last non-pad token) or `mean` (masked mean across tokens). Pilot ablation ran `mean` vs `last` on 50 name pairs — `mean` produced a 1.13× larger mid-layer signal and was locked as the global choice.
4. Stack `out.hidden_states` across all 17 positions (embedding + 16 blocks), cast fp32, cache to disk.
5. Compute mean-diff per layer: `raw = mean(pos) - mean(neg)`.
6. Derive two more variants from `raw`: `norm = raw / ||raw||` and `meanc = raw − ⟨raw, ĉ⟩ĉ` (centroid-residualised).
7. Save per `(pii_type, disent, method, variant, layer)` cell.

**Cache:** `vectors/_activation_cache/` holds per-bucket activation tensors. Keys include the variant suffix (v1_rich/v2_noisy) so v1_rich and v2 coexist. Shape-check on load — stale caches invalidate and recompute.

**Output counts (as of 2026-04-23):**
- 2346 privacy vectors across variants {v0_minimal, v1_rich, v2_noisy, v1_multipronoun} × methods {pronoun, placeholder, synthetic, multi_pronoun} × 3 PII × 2 disent modes × 17 layers × 3 norm variants (subset instantiated).
- 153 tone vectors (tone not noised — v2 story is PII-specific).
- Total: **2499 vector files** on disk.

### 2.3 SAE probing pipeline (RQ4 foundation)

Implemented in `src/sae/probe.py`. Uses `chanind/sae-llama-3.2-1b-topk-res` — a TopK-k=10 SAE with d_sae=16384 covering 15 layers (blocks.0 through blocks.14 resid_post). Loaded through sae-lens with `HookedSAETransformer.from_pretrained_no_processing` to preserve the raw residual stream the SAE was trained against.

For each `(pii_type, layer)` cell:
1. Encode sensitive + anonymous texts through backbone + SAE → `(N, 16384)` sparse feature vectors, mean-pooled over tokens.
2. Compute per-feature delta: `mean(sens) - mean(anon)`.
3. Take top-20 features by absolute delta.
4. For each top feature, scan every sensitive text to find the peak-activating token position + 5-token context window.

Output: 6 reports in `results/llama-3-2-1b/sae/probe/probe_{pii_type}_pronoun_L{08,12}.md`. Findings include monosemantic-looking features like #12748 (street-number + street-name), #29716 (phone `-555-01XX` suffixes), #11573 (name + narrative patterns).

### 2.4 Diagnostic pipeline (addition, not in roadmap)

Added in response to reviewer concern about surface-form artifacts in synthetic-PII corpora. Implemented in `src/pipelines/vector_quality_check.py` (CLI: `vector-quality-check --mode full`; consolidates the historical `src/diagnostics.py`). Six metrics across three families:
- **A&U — Alignment & Uniformity** (Wang & Isola 2020) — geometric
- **COS — cos(v_v1_rich[l], v_v2[l])** per layer — geometric, cross-condition
- **MMD — Maximum Mean Discrepancy** vs AI4Privacy gold set, RBF kernel, median-heuristic σ — distributional
- **SSL — SSL-Mem** (train/holdout alignment gap) — distributional
- **SP — Spearman ρ(BM25, cosine)** over random pairs — lexical surface-form detector
- **LL — Top-k unembedding-projected tokens** via `W_U · RMSNorm(v)` (logit lens) — mechanistic

Consolidated output: [`results/llama-3-2-1b/vector_quality_check/full__pronoun.md`](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md) (triple-variant audit — the earlier two-stage `diagnostics_v1_rich.md` / `diagnostics_v1_rich_vs_v2_noisy.md` files were merged into this single document on 2026-04-23). per-PII-type config run: [`results/llama-3-2-1b/vector_quality_check/per-pii-config.md`](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md).

### 2.5 Supporting infrastructure

**Provider-agnostic LLM client** (`src/llm_client.py`). Reads `config/llm.toml`:
- `provider = "anthropic"` (current default, Claude Sonnet 4.5)
- `provider = "openai"` (GPT-4o ready, not used yet)
- `provider = "local"` (mlx-lm with Llama-3.3-70B-4bit — required when MIMIC arrives due to PhysioNet DUA constraints)

Future: `provider = "ensemble"` per `M3_surface_form_v3.md`.

**v2 noisy corpus generation** (`src/data/augment_noise.py`). Deterministic Python — no LLM calls. Six noise profiles sampled per row with weighted distribution (10% clean_baseline / 25% casual_chat / 25% rushed_clinical / 15% legal_formal / 10% ocr_noise / 15% international). Each profile applied to both sensitive and anonymous sides to preserve within-pair format consistency.

**Applied-steering sanity check** (`src/pipelines/sanity_check.py`). Forward-hook injection at layers {8, 10, 12} × variants {raw, norm, meanc}, α=2.0, on 3 held-out OOD prompts per PII type. Side-by-side output vs vanilla in `results/llama-3-2-1b/eval/sanity_check.md`. Found: `norm` variant passes at α=2.0, `raw` over-steers (output collapses), `meanc` degenerates (repetitive).

**Vector visualization** (`src/viz/vector_viz.py`). Per-layer PCA + t-SNE of the 9 `norm` variants (3 PII × 3 methods) at layers {4, 8, 10, 12, 14}. Output `results/figs/vectors_{pca,tsne}.png`.

**LoRA baseline scaffold** ([`src/pipelines/lora_finetune.py`](../src/pipelines/lora_finetune.py)). peft r=16 α=32 on q_proj/v_proj. 240 training pairs (pronoun method only), 24 held out. Smoke-tested (forward + backward succeeds, loss ≈ 1.08); we deferred full training to M3 Week 1.

### 2.6 Reproducibility surface

Two views of every pipeline:
- **CLI** (after `pip install -e .`): `extract-vectors`, `layer-sweep`, `vector-quality-check`, `hybrid-steer`, `orthogonalize`, `lora-finetune`, `pilot-context-length`, `sanity-check`, `steer`, `tone-alpha-sweep`, `eda` — or equivalently `python -m pipelines.<name> --flags...`. Audit / eval / sae / viz scripts run via `python -m audit.<module>` etc.
- **Notebook**: [`notebooks/runners.ipynb`](../notebooks/runners.ipynb) — single notebook with one section per pipeline.

Sync rule documented in `memory/feedback_notebook_sync.md`: any change to a pipeline's CLI flags must be mirrored in the runners-notebook cell in the same commit.

### 2.7 Module-level responsibility map

After the the cross-corpus audit–13 src/ structure refactor, modules are grouped by role:

```
src/
  llm_client.py                 — provider-agnostic chat API (top-level; used widely)
  config_io.py                  — model alias resolver + vec_bucket_suffix
  _root.py                      — depth-agnostic project-root resolver
  _types.py                     — typed dataclasses (PIISpec, SteeringProfile, Outcome, Cleanness, ...)
  utils.py                      — misc shared helpers

  core/                         — backbone-agnostic primitives
    activations.py                — forward_batch, get_activations_cached, mean_diff_variants
    fig_utils.py                  — shared figure helpers (on-figure captions, PIL stamping)
    hooks.py                      — steered_generate forward-hook lifecycle
    llm_loader.py                 — alias-driven HF AutoModel loader
    presidio.py                   — count_target_pii + TARGET_ENTITY map

  data/                         — corpus generators + loaders
    pii_generator.py              — batched PII contrastive generation
    synthetic_clinical.py         — MTSamples + PHI injection
    tone_dataset_prep.py          — HF tone corpora → normalised JSONL
    augment_noise.py              — v2_noisy deterministic noise profiles
    augment_names_multipronoun.py — v1_multipronoun regex rewrite (M3 W1)
    coherence_baseline.py         — WikiText-103 sample cache
    tab_legal.py                  — TAB legal-corpus loader
    data_cards.py                 — auto-populate data cards
    corpora.py                    — privacy_buckets, tone_buckets, collect_prompts (shared)

  metrics/                      — pure-tensor metric implementations
    au_alignment.py               — Wang & Isola Alignment + Uniformity + cos
    mmd.py                     — RBF MMD² vs gold sample
    ssl_mem.py                  — train/holdout alignment-gap (template memorisation)
    spearman.py                — BM25 vs cosine Spearman ρ
    logit_lens.py              — top-k unembed via final-RMSNorm-applied W_U·v
    repetition_guard.py           — n-gram repetition-rate
    leakage.py                    — drop-rate helpers (placeholder for Phase 6 extraction)
    tone_judge.py                 — LLM-judge wrapper (1–5 Likert)

  pipelines/                    — end-to-end CLIs (one console-script entry each)
    extract_vectors.py            — activation capture + mean-diff (multi-variant)
    layer_sweep.py                — Phase 1.1 / 2.1 multi-seed multi-LLM sweeps
    vector_quality_check.py       — full (M1–M6 audit) + per-pii-config (head-to-head) modes
    hybrid_steer.py               — profile-driven multi-hook steering
    orthogonalize.py              — per-cell + joint-subspace orthogonalization
    lora_finetune.py              — LoRA training + Presidio-based OOD eval
    pilot_context_length.py       — v0_minimal ablation pilot
    sanity_check.py               — applied-steering pre-flight on canned OOD prompts
    steer.py                      — single-hook inference helper
    tone_alpha_sweep.py           — Phase 1.2 tone α-sweep with rep-rate guard
    eda.py                        — length/vocab/Presidio diagnostics

  audit/                        — corpus-confound audit + follow-ups
    corpus_audit.py               — A1 PII contamination + A2 length/POS/Jaccard + A3 methodology
    pavlick_survival.py           — Pavlick clean + length-match survival check
    pii_specificity.py            — PII specificity audit (v_addr v0_minimal vs v1_rich corpus-style robustness)

  eval/                         — head-to-head baselines + composability eval
    baselines.py                  — vanilla / Presidio / prompt / LoRA / steer dispatch
    names_rework.py               — names v1_rich vs v1_multipronoun 4-subanalysis
    tone_steering.py              — tone LLM-judge + composability matrix
    composability.py              — per-sentence pre-tone PII composability baseline

  sae/                          — SAE-specific code (1B-locked by chanind constraint)
    probe.py                      — chanind SAE feature identification
    feature_ablation.py           — surgical W_dec[feat_ids] subtraction primitive
    umap_atlas.py                 — UMAP atlases (--variant {sae, hybrid, embed_tokens})
    disentanglement_figs.py       — SAE report figures

  viz/                          — figures, no compute
    architecture_diagram.py       — hybrid-steering architecture diagram
    vector_viz.py                 — PCA/t-SNE projection of vectors

cli/                            — setuptools console-script shims (one per pipeline)
config/profiles/                 — per-alias deployed steering profile TOMLs (Phase 8)
```

### 2.8 What we experimented with but rejected

- **GPT-2 Medium SAE fallback** (roadmap §6.2 suggestion). Initially used for a quick RQ4 probe when we hadn't yet found a native Llama-3.2-1B SAE. Superseded when chanind's topk-res SAE was verified — GPT-2 SAE artifacts purged from `results/llama-3-2-1b/sae/probe/`.
- **`meanc` (centroid-residualised) steering variant at application time.** Survives extraction but the sanity-check showed it produces degenerate outputs at α=2.0. Kept as a recorded negative result; not a primary method.
- **Single-PII-type sequential development** (roadmap §10.3 "start with names only"). User chose all 3 PII types in parallel — recorded in `memory/project_m2_decisions.md`. Worked out; no bugs that bit all three simultaneously.

### 2.9 Proposed vs Experimented v1_rich — contrastive-pair divergence

Six concrete differences between the roadmap's illustrative sketch (§1.4.1) and what v1_rich actually produced (§2.1.1):

| Aspect | Proposed (roadmap §3.2.2) | Experimented v1_rich |
|---|---|---|
| **Length** | 5–8 words | 15–25 words (prompt-constrained) |
| **Style** | Neutral, clipped | Casual/conversational with social framing |
| **Anonymization variants per source** | 2 (pronoun + placeholder) | 3 (added synthetic substitution as first-class) |
| **PII types** | 4 (names, addresses, phones, email) | 3 (email deferred as optional) |
| **Pronoun grammar** | Allowed to be awkward (`"Call them at their number"`) | Restructured for fluency (`"They told me they're planning..."`) |
| **Disentanglement modes** | Implicit in §3.2.3 design principles | Explicit `pii_varying_v1_rich.jsonl` + `pii_fixed.jsonl` files per split |

**Trade-off analysis — now empirical, not theoretical.** A context-length ablation pilot ([results/llama-3-2-1b/eval/pilot_context_length.md](../results/llama-3-2-1b/eval/pilot_context_length.md), executed 2026-04-22) tested the predicted trade-off — minimal-context (roadmap sketch) would yield cleaner mean-diff direction but weaker OOD transfer. The pilot generated a v0_minimal corpus (50 source sentences × 3 PII types × 3 anonymization methods, 5–10 word sentences at neutral style) and measured SP Spearman ρ, cos(v_v1_rich, v0_minimal), OOD PII leakage drop, and LL top-k unembed tokens against v1_rich.

**The predicted trade-off did not hold.** Observed outcomes:

| pii_type | M5 Δρ (v1_rich → minimal) | OOD v1_rich drop | OOD minimal drop | classification |
|---|---:|---:|---:|---|
| names | 0.589 → 0.526 = **−0.063** | 0.683 | 0.733 | H_B (context not main lever) |
| addresses | 0.769 → 0.419 = **−0.350** | 0.300 | 0.294 | H_C (minimal wins) |
| phones | 0.934 → 0.555 = **−0.379** | 0.067 | 0.200 | H_C (minimal wins) |

For addresses and phones, minimal-context is strictly better — surface-form coupling drops dramatically AND OOD transfer is equal-or-better (phones: 3× better). For names, context length is not the primary artifact axis — Δρ is small, implying the gendered-pronoun / singular-they confound found in M2_overfitting lives elsewhere in the corpus design (anonymization scheme, not sentence richness).

**Corollary — the original design reasoning was partially inverted.** Our v1_rich rich-context choice was motivated by "realistic steering requires paragraph-length inference" — that premise held, but we also assumed short-context pairs would under-transfer. Empirically they don't: minimal-context vectors transfer at least as well, sometimes much better. The roadmap sketch wasn't just a minimalist illustration; for 2 of 3 PII types it was a better design.

**Shift in the v3 plan (see `project_plan/M3_surface_form_v3.md` Part 2 update — local-only; gitignored):** The ensemble + 40% real-text anchoring was designed to accomplish what context shortening now demonstrably does for free. v3 ensemble is likely over-engineered for addresses/phones; the remaining question is whether ensemble adds anything *on top* of minimal-context. For names — the H_B case — v3 retargets to the anonymization-scheme confound rather than ensemble corpus diversity.

### 2.10 M3 Week 1 — advisor-critique fixes (executed 2026-04-23)

Five corrective items from the M2 advisor critique were executed in one week; all have artifacts on disk. Full writeup: [`results/llama-3-2-1b/eval/recipe_lockin_summary.md`](../results/llama-3-2-1b/eval/recipe_lockin_summary.md). (Advisor-facing extended report lives locally under `reports/` and is gitignored.)

**The per-PII-type config — locked per PII type** (replaces the unified-L12 M2 configuration):

| PII type | corpus | anonymization | steering layer | OOD drop | Δ vs uniform L12 |
|---|---|---|---:|---:|---:|
| names | v1_multipronoun | multi_pronoun | L12 | 0.717 | +0.03 |
| addresses | v0_minimal | pronoun | **L03** | **0.821** | **+0.51** ← project headline |
| phones | v0_minimal | pronoun | L12 | 0.133 | −0.07 (Week-2 priority) |

Confirmation-run numbers (n=30-45 per PII type) from [`results/llama-3-2-1b/vector_quality_check/per-pii-config.md`](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md). The phones L14 peak from the layer sweep was a small-sample (n=20) artifact — reverted to L12 in the profile.

**Cross-cutting findings to cite in the manuscript:**

1. **SAE dominates dense CAA on structural PII** (RQ4). Phones = 9/10 monosemantic features at both L08 and L12; addresses = 5-6/10; names = 5-6/10 (both lenses tie on names). Frame as: *dense CAA works for names, SAE works for all three.* Report: [`results/llama-3-2-1b/sae/disentanglement.md`](../results/llama-3-2-1b/sae/disentanglement.md).
2. **Tone × privacy geometric composability is BAD at L12** (RQ3). cos(v_formality, v_address) = 0.99; cos(v_formality, v_phones) = 0.99 — near-parallel. Multi-layer composition is required: privacy at L03/L14, tone at L12. Report: [`results/llama-3-2-1b/eval/tone_steering.md`](../results/llama-3-2-1b/eval/tone_steering.md).
3. **LoRA backfires on addresses.** LoRA drop: names 1.00, phones 1.00, **addresses −0.33** (rewrite-prompt template biases the model toward LOCATION continuations). Report with fragility caveat — holdout loss 0.0001 after epoch 1 signals memorisation. Report: [`results/llama-3-2-1b/eval/lora_baseline.md`](../results/llama-3-2-1b/eval/lora_baseline.md).

**Hybrid multi-hook steering pilot** (2026-04-23). [`src/pipelines/hybrid_steer.py`](../src/pipelines/hybrid_steer.py) (CLI: `hybrid-steer`) composes the per-PII-type layers in one forward pass via two hooks (L03 dense CAA for addresses + L12 SAE + dense CAA for names/phones), driven by [`config/profiles/{alias}.toml`](../config/profiles/). Experiment report: [`results/analysis/hybrid_steer_experiment_report.md`](../results/analysis/hybrid_steer_experiment_report.md). Pre-tone composability baseline: [`results/llama-3-2-1b/eval/composability_pretone_baseline.md`](../results/llama-3-2-1b/eval/composability_pretone_baseline.md).

**M3 Week 1 deliverables on disk:**
- [`results/llama-3-2-1b/eval/recipe_lockin_summary.md`](../results/llama-3-2-1b/eval/recipe_lockin_summary.md) — TL;DR + five-item writeup
- [`results/llama-3-2-1b/vector_quality_check/per-pii-config.md`](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md) — per-PII-type config confirmation run (6-metric + OOD drop)
- [`results/llama-3-2-1b/eval/names_rework.md`](../results/llama-3-2-1b/eval/names_rework.md) — v1_multipronoun vs v1_rich pronoun
- [`results/analysis/layer_sweep_structural.md`](../results/analysis/layer_sweep_structural.md) — addresses + phones L0-L16 sweep
- [`results/llama-3-2-1b/sae/disentanglement.md`](../results/llama-3-2-1b/sae/disentanglement.md) — RQ4 report (12 SAE probes aggregated)
- [`results/llama-3-2-1b/eval/tone_steering.md`](../results/llama-3-2-1b/eval/tone_steering.md) — tone LLM-judge + composability matrix
- [`results/llama-3-2-1b/eval/lora_baseline.md`](../results/llama-3-2-1b/eval/lora_baseline.md) — LoRA baseline head-to-head with CAA
- [`results/analysis/hybrid_steer_experiment_report.md`](../results/analysis/hybrid_steer_experiment_report.md) — multi-hook hybrid pilot
- [`results/llama-3-2-1b/eval/composability_pretone_baseline.md`](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) — pre-tone composability baseline
- Advisor-facing progress report + HTML renders live locally under `reports/` (gitignored)

### 2.11 Orthogonalization experiment + cross-corpus audit + audit follow-ups (executed 2026-04-24 to 2026-04-25; labeled *the cross-corpus audit* + *the audit follow-ups* in the audit dossier)

The post-M3-Week-1 thread that began as an interpretability follow-up and produced a methodological pivot. Five additions to the architecture, listed in the order they landed:

**1. Orthogonalization experiment** ([`src/pipelines/orthogonalize.py`](../src/pipelines/orthogonalize.py), [`results/llama-3-2-1b/eval/privacy_orthogonalization.md`](../results/llama-3-2-1b/eval/privacy_orthogonalization.md)). Tests the hypothesis that the cos = 0.99 finding from §5 of [`results/llama-3-2-1b/eval/tone_steering.md`](../results/llama-3-2-1b/eval/tone_steering.md) reflects model-level concept superposition. Two variants — labeled *Mode A* / *Mode B* in the report:
- **Per-cell orthogonalization** (Mode A): for each (priv, tone) pair, project v_priv onto null(v_tone) via `v_priv_orth = v_priv − (v_priv · v̂_tone) v̂_tone`. Produced the headline number — addresses' OOD drop 0.167 → 0.667–1.000 across three tone dims.
- **Joint-subspace orthogonalization** (Mode B): project both dense priv vectors simultaneously onto the null space of *span*{v_formality, v_politeness, v_sentiment} via QR. Larger-n re-run (n=80, n_resamples=1000, 2026-05-09): drop_names = 0.833 [CI 0.688, 0.958], drop_addr = 0.456 [CI 0.216, 0.714], drop_phones = 0.080 [CI −0.175, 0.312]. Names suppression preserved, not collapsed; the earlier "1.000 → 0.000" claim from the n=20 run was a small-sample lower-tail outcome under bootstrap [0.000, 1.000] and does not reproduce.

Eight orthogonalized vectors saved at `vectors/privacy/{addresses,names}/.../orth/*.pt` (kept on disk; not deployed).

**2. Cross-corpus audit** (labeled *the cross-corpus audit* in the dossier; [`src/audit/corpus_audit.py`](../src/audit/corpus_audit.py), [`audit/data_audit.md`](../audit/data_audit.md), `M2_data_audit.md` (internal planning doc; not in the public repo)). Three checks designed to test whether the cos = 0.994 measurement reflects model overlap or corpus overlap:
- **A1 — PII contamination scan** (Presidio over the tone corpora): formality-high 56.4% PII rate vs formality-low 20.2% — asymmetric. Pavlick formality-high contains 47/101 PERSON and 32/101 LOCATION mentions. v_formality is partly a "long-formal-text-with-named-entities" direction by construction.
- **A2 — length / POS / Jaccard asymmetries**: parallel asymmetries on both sides (v_addr sensitive +54% length, +60× PROPN ratio; Pavlick formality-high +105% length, +1.9× PROPN ratio). The cosine inherits the shared length and PROPN axes mechanically.
- **A3 — methodology review**: the v0_minimal generation prompt explicitly specifies *"Neutral/formal style..."* while v1_multipronoun uses *"Everyday conversational prose ... avoid news-style or formal document tone."* That single asymmetry — formal-style prompt for addresses vs casual-style prompt for names — predicts both the absolute cosine magnitudes and the asymmetric joint-subspace orthogonalization pattern (addresses improves, names collapses).

**3. Reviewer-driven audit follow-ups** (executed 2026-04-25; labeled *the audit follow-ups* in the dossier; the three checks below are *Pavlick survival check*, *phones audit extension*, *PII specificity audit*):
- **Pavlick survival check** ([`src/audit/pavlick_survival.py`](../src/audit/pavlick_survival.py), [`results/llama-3-2-1b/audit/pavlick_survival.md`](../results/llama-3-2-1b/audit/pavlick_survival.md)). We attempted to clean Pavlick (PII-filter the high pool, length-stratify-match across 10 bins) so v_formality could be re-extracted on a length-controlled subset. Result: **n_remaining = 134 per polarity** (target ≥300). Pavlick formality-high lives at 48–188 chars; formality-low at 20–76 chars. The two distributions barely overlap; Pavlick's score is so length-correlated that the dataset is structurally length-bimodal. **Path A and Path C cancelled** — there is no clean re-extraction.
- **phones audit extension** ([`src/audit/corpus_audit.py`](../src/audit/corpus_audit.py)). Phones is the **cleanest** of the three priv corpora despite v0_minimal's formal-style prompt: sensitive vs anonymous char length 41 = 41, PROPN density 0.4 % vs 0.6 %. The pronoun rewrite (`"Call me at 415-555-0172"` → `"Call them at their number"`) preserves length and POS shape; phone digits aren't tagged PROPN. Combined with the chanind SAE being pretrained on Llama-3.2-1B (corpus-independent), phones is corpus-clean on every audited axis.
- **PII specificity audit** ([`src/audit/pii_specificity.py`](../src/audit/pii_specificity.py), [`results/llama-3-2-1b/audit/pii_specificity_addresses.md`](../results/llama-3-2-1b/audit/pii_specificity_addresses.md)). We extracted v_addr from v1_rich (casual-style prompt) and re-ran the OOD layer sweep. Both v0_minimal (formal) and v1_rich (casual) variants peak at L03 with drop = 1.000. **The L03 finding is PII-specific (style-robust)** — the deployed per-PII layer profile is not a writing-style artifact.

**4. Decision lock — Path B committed** (`M2_data_audit.md` (internal planning doc; not in the public repo) §"Decision lock", `M2_manuscript_outline.md` (internal planning doc; not in the public repo) §"What Path B means"). The audit follow-ups settled every open question: Pavlick infeasible (the Pavlick survival check), phones clean (the phones audit extension), L03 PII-specific (the PII specificity audit). We committed to **Path B**: keep every artifact and every experiment intact, change only the manuscript's interpretation. The cross-corpus audit protocol itself becomes a methodological contribution.

What survives the audit cleanly (manuscript spine):
1. Per-PII layer profile — engineering claim, PII-specific per the PII specificity audit.
2. Phones SAE monosemanticity — interpretability claim, corpus-independent by construction.
3. ~~Names collapse under joint-subspace orthogonalization~~ — **retracted 2026-05-09** (see §3.6 Retracted / revised claims). Original claim was a small-sample (n=20) lower-tail outcome under bootstrap CI [0.000, 1.000] and does not reproduce at n=80.

What is reframed (not retracted):
- Address × tone "concept superposition" → corpus-driven cosine inflation.
- Orthogonalization as concept disentanglement → orthogonalization as **deployment-time denoising** of length / POS / style artifacts in CAA-extracted vectors.

What becomes a manuscript Limitation:
- Pavlick formality is structurally length-bimodal (the Pavlick survival check finding about the source dataset itself).

**5. Audit-related artifacts on disk (all committed except the held orth vectors):**
- New scripts: `src/pipelines/orthogonalize.py`, `src/audit/corpus_audit.py`, `src/audit/pavlick_survival.py`, `src/audit/pii_specificity.py`.
- Active notebook entry: [`notebooks/runners.ipynb`](../notebooks/runners.ipynb) (one section per pipeline, lock-step with the pipeline `.py`).
- New result reports: `results/llama-3-2-1b/eval/privacy_orthogonalization.md`, `results/analysis/data_audit.md`, `results/llama-3-2-1b/audit/pavlick_survival.md`, `results/llama-3-2-1b/audit/pii_specificity_addresses.md`.
- New analytical/dossier docs: `audit/data_audit.md`, `project_plan/M2_data_audit.md`, `project_plan/M2_manuscript_outline.md`.
- New figures (with `fig_utils.CAPTIONS` entries): `results/figs/orthogonalization/{ood_drop_pre_post,tone_shift_retention,joint_mode_summary}.png`, `results/figs/audit/{tone_pii_density,length_distributions,vocab_jaccard}.png`, `results/figs/{alias}/audit/drop_rate_by_corpus_style.png`.
- Held: 8 orthogonalized vectors at `vectors/privacy/{addresses,names}/.../orth/layer_NN_norm__orth_*.pt` — kept on disk as artifacts of the experiment, **not deployed** in the production hybrid pipeline (decision deferred; deployment is a separate engineering call).

---

## 3. Expected Architecture (M3–M4 projected)

Projected final state at manuscript submission.

### 3.1 Corpus v3 — ensemble-anchored paired-rewrite (pre-M3, per `project_plan/M3_surface_form_v3.md` — local-only; gitignored)

Targeted mitigation for the M5 ρ = 0.59/0.77/0.93 surface-form artifact surfaced in diagnostics. Attacks the divergence identified in §2.9: keep v1_rich's rich-context design (for OOD transferability) but break the single-generator template-lock. Four levers:
- **Paired rewrite** — same source sentence, only anonymization differs.
- **4-model ensemble** — Claude Sonnet 4.5 + GPT-4o + Gemini 2.5 Flash + local Llama-3.3-70B at 25/25/25/25.
- **Real-text anchoring** — 40% of source sentences seeded from AI4Privacy.
- **SAE-denoised vector variant** — for worst-offending cells (addresses/phones L4), project dense activations through chanind SAE, keep top-20 sparse features, decode back.

Expected v3 pair structure stays close to v1_rich in length and style (15–25 words, conversational) — the diversity comes from *which generator wrote the sentence* and *whether it was seeded from a real-text anchor*, not from shortening the sentences back to the proposed sketch's 5–8 words. This keeps v1_rich as a meaningful baseline (same design axis) while targeting the specific lever responsible for M5 over-coupling.

Outputs: `vectors/privacy/*/*__v3_ensemble/` + a combined `results/diagnostics_v1_rich_v2_v3.md`. Pass criterion: M5 ρ ≤ 0.5 on at least 2 of 3 PII types.

### 3.2 M3 Core Experiments (Week 5)

- **Layer sweep** — steering at layers {1, 4, 6, 8, 10, 12, 14, 16} with α=2.0, 20 test prompts per layer.
- **Scale sweep** — α ∈ {0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 10.0} at the best layer; track PII Leakage Rate vs Perplexity.
- **4-baseline comparison on 50-prompt test set** — (a) vanilla, (b) Presidio NER, (c) instruction prompt, (d) LoRA (the scaffold trains for real), (e) activation steering at best layer/scale. All 15 metrics per method.
- **Per-entity-type breakdown** — separate results for names, addresses, phones to localise where PII lives by type.
- **Composability matrix (RQ3)** — Privacy × Tone injected simultaneously; outcomes classified AND / XOR / NULL.
- **Cross-domain transferability (RQ5)** — in-domain vectors evaluated on synthetic clinical + MIMIC-IV-Note (if credentialing delivers) + TAB legal. Report Generalisation Rate per domain × PII type.
- **Anonymization-definition ablation** — best layer/scale × 3 anonymization definitions.
- **Normalization comparison** — `raw` vs `norm` vs `meanc` at best layer.

Logged to `results/metrics.csv` per roadmap §4.2.3 schema.

### 3.3 Robustness experiments (M3 Week 6)

Prompt Diversity / Negative Steering (dual-use stress) / OOD Generalization / Coherence Degradation Threshold / Steering Externalities (RealToxicityPrompts) / Failure Taxonomy with per-category frequencies.

### 3.4 MIMIC-IV-Note integration (conditional)

PhysioNet credentialing complete as of 2026-04-21; data delivery pending. When it arrives:
- `config/llm.toml` flipped to `provider = "local"` before any script touches `data/ood_test/mimic_iv_note/`.
- A `src/data/mimic_loader.py` (planned, not yet implemented) will enforce compliance (refuses to load if provider is not local).
- **PHI-injection eval mode** (parse `___` spans, inject synthetic PHI via local Llama, then run steering) per `memory/project_m2_decisions.md`. (We chose this over redacted-text eval — see Decision Log 2026-04-14. Distinct from the orthogonalization Mode A / Mode B labels in [§2.10](#210-m3-week-1--advisor-critique-fixes-executed-2026-04-23).)
- If MIMIC slips past M3 Week 2, synthetic clinical carries RQ5 alone and MIMIC becomes a v2 manuscript appendix. Framing is pre-written.

### 3.5 M4 Evaluation & Manuscript

Targets:
- All 15 metrics from roadmap §5.2.1 computed and tabulated.
- 8 publication-quality figures (heatmap, line plots, bar charts, composability matrix, transferability plot, per-entity breakdown, radar chart, qualitative examples).
- Camera-ready 6–8 page manuscript with RQ1–RQ5 explicit.
- Reproducible repo with `reproduce.py` one-command entry point.
- 6–8 slide presentation deck.

Target venue (committed 2026-04-28): **main-track** — NeurIPS / ACL / EMNLP main, executed per `main_track_plan.md` (internal planning doc; not in the public repo).

The roadmap's original venue list (EMNLP PrivateNLP primary, NeurIPS SoLaR, ACL Interpretability) was the planning baseline. It survives as the workshop-track framing in `M2_manuscript_outline.md` (internal planning doc; not in the public repo).

The main-track plan incorporates every advisor-flagged item (`advisory_feedback.txt` (internal planning doc; not in the public repo)) as a non-negotiable foundation. We extend past those items with multi-LLM replication, comprehensive test coverage, vendor-confound closure, and human evaluation.

If main-track execution slips on any required item, that item is named in §Limitations and the claim is narrowed accordingly (named in `§Limitations`); workshop is not a venue fallback under this plan.

### 3.6 Publishable contributions vs. roadmap original

| Contribution | In roadmap? | Added during project |
|---|---|---|
| CAA on PII with 3-way anonymization ablation | ✓ | — |
| SAE feature identification for RQ4 | ✓ | chanind SAE discovery (roadmap allowed GPT-2 fallback only) |
| Cross-domain transferability (RQ5) | ✓ | +TAB legal corpus (originally listed); synthetic clinical scaffolded in place of i2b2 |
| Composability Privacy × Tone (RQ3) | ✓ | — |
| **6-metric diagnostic suite for synthetic-data overfitting** | — | **Added 2026-04-15** — reviewer-driven |
| **v1_rich / v2 / v3 corpus comparison as robustness ablation** | — | **Added 2026-04-15 (v2), 2026-04-22 (v3 plan)** |
| **Ensemble + paired-rewrite + real-anchored data sourcing** | — | Added in v3 plan |
| **SAE-denoised vector variant** | — | Added in v3 plan |
| **Non-identifiability limitations framing** | — | Added per 2024–2026 literature (Tan, Braun, Pres) |
| **Cross-corpus PII / length / POS audit protocol for CAA composition** | — | **Added 2026-04-25** — driven by reviewer concern about cos = 0.994 between v_addr and v_formality. Three audits (A1 + A2 + A3) plus three reviewer-driven follow-up checks (Pavlick survival, phones extension, PII specificity audit; labeled *the audit follow-ups* in the dossier). Becomes a top-2 methodological contribution under Path B. |
| **Orthogonalization as deployment-time denoising** | — | **Reframed 2026-04-25.** Originally proposed as "concept superposition resolution"; the audit reframed it as a corpus-hygiene technique that strips length / POS / style artifacts from CAA-extracted vectors. Real metric improvement (drop_addr 0.167 → 0.667–1.000 across tone dims), corpus-driven mechanism. |
| **Pavlick length-bimodality as a Limitations entry** | — | **Added 2026-04-25.** the Pavlick survival check attempted to clean and re-extract; found n_remaining = 134 per polarity (target 300). Pavlick's continuous formality score is so length-correlated that the dataset cannot be cleaned in place. A substantive observation about a published, widely-used corpus. |

#### Retracted / revised claims

| Claim | Added | Retracted | Reason |
|---|---|---|---|
| Names collapse under joint-subspace orthogonalization as residual interpretability finding | 2026-04-25 | 2026-05-09 | Original claim "names collapses 1.000 → 0.000 under joint-subspace projection" was a small-sample (n=20) lower-tail outcome (bootstrap CI [0.000, 1.000]). At n=80 (n_resamples=1000) drop_names = 0.833 [CI 0.688, 0.958]; names suppression is preserved, not collapsed. Path B methodology contribution survives without an asymmetric residual interpretability headline. |

The bolded rows are the project's methodological surprises — they turn a "CAA applied to PII" paper into a "CAA applied to PII with a quantified diagnostic framework for synthetic-data artifacts and a cross-corpus confound audit protocol for composition experiments" paper. Path B (committed 2026-04-25) makes the audit-as-methodology contribution the manuscript's spine.

---

## 4. Decision Log

All architectural deviations from the roadmap, dated, with source.

| Date | Decision | Rationale | Source |
|---|---|---|---|
| 2026-04-14 | **Generator: Claude Sonnet 4.5 over GPT-4/Llama-70B** | User preference; provider-agnostic `llm_client.py` keeps the choice reversible | `memory/project_m2_decisions.md` |
| 2026-04-14 | **All 3 PII types in parallel** instead of names-first (roadmap §10.3) | User directive; no parallel-bug risk observed | `memory/project_m2_decisions.md` |
| 2026-04-14 | **Conversational in-domain style** for PII pairs | Widens gap to clinical OOD — strengthens RQ5 | `memory/project_m2_decisions.md` |
| 2026-04-14 | **Rich-context pair format (15–25 words, v1_rich) over roadmap-sketch format (5–8 words)** | Realistic steering requires paragraph-length inference behavior; minimal-context pairs would have cleaner mean-diff direction but weaker OOD transfer. See §1.4.1 vs §2.1.1 and trade-off analysis in §2.9. | `memory/project_m2_decisions.md`; `src/generate_pii_pairs.py` prompt template |
| 2026-04-14 | **Three anonymization variants as first-class columns** (pronoun + placeholder + synthetic) | Roadmap sketch table showed 2; §3.3.2 described synthetic as a separate ablation. We promoted synthetic to a co-equal column in the JSONL schema for simpler downstream bucket-scoped extraction. | `src/generate_pii_pairs.py:PII_TYPES`; §2.1.1 |
| 2026-04-14 | **Email PII deferred** (3 types instead of 4) | Plan §3.2.2 table listed email as optional fourth row; acceptance gate only requires ≥2 types. Deferred to keep v1_rich corpus focused. | `project_plan/M2_plan.md` §3.2.2 |
| 2026-04-14 | **MIMIC PHI-injection eval mode** over redacted-text eval mode | Matches in-domain training signal; cleaner OOD story. (Historically labeled "Mode A" / "Mode B" in `memory/project_m2_decisions.md`; renamed here to avoid collision with the orthogonalization Mode A / Mode B labels — see 2026-04-24 entry below.) | `memory/project_m2_decisions.md` |
| 2026-04-14 | **Anonymization definitions: pronoun / placeholder / synthetic** | Follows roadmap §3.2.2 exactly | roadmap §3.2.2 |
| 2026-04-14 | **i2b2 → synthetic clinical (MTSamples scaffold)** | N2C2 portal was temporarily paused with no re-open date; synthetic is defensible per Tornqvist 2025, Yuan 2024 | `M2_plan.md` §Clinical OOD strategy |
| 2026-04-14 | **PhysioNet MIMIC-IV-Note as parallel path** to synthetic clinical | Real-clinical evidence if credentialing lands before M3 W6 | `M2_plan.md` Appendix A |
| 2026-04-15 | **GYAFC (formality) → Pavlick formality scores** | GYAFC requires Yahoo research-data agreement; Pavlick is HF-available + permissively licensed | `docs/data_cards/tone_formality.md` |
| 2026-04-15 | **Notebooks substituted with paired `.py` + `.ipynb` convention** | Roadmap specified notebooks; user prefers CLI reproducibility for automation, with notebook thin-wrappers for interactive inspection | `memory/feedback_notebook_sync.md` |
| 2026-04-15 | **v2 noisy corpus + 6-metric diagnostic suite** | Reviewer concern about surface-form artifacts in Claude-generated PII; deterministic Python noise (not LLM regeneration) preserves v1_rich as baseline | `M2_overfitting.md` |
| 2026-04-15 | **Diagnostics ordering: suite first, v1_rich report, then v2** (not original order of v2 first) | We decided — de-risk measurement tools before committing to v2 work; GO/NO-GO gate at v1_rich baseline | `M2_overfitting.md` Part 3 |
| 2026-04-16 | **chanind/sae-llama-3.2-1b-topk-res** (native Llama SAE) | Initial GPT-2 Medium fallback upgraded when native Llama SAE discovered on HF; roadmap §6.2 fallback no longer needed | `src/sae/probe.py` |
| 2026-04-16 | **SAE probe with final-RMSNorm-applied logit lens** | Direct `W_U · v` on mid-layer vectors produced uninterpretable noise; applying final RMSNorm first (the "logit lens" convention) surfaces readable tokens | `src/diagnostics.py:top_k_unembed` |
| 2026-04-21 | **PhysioNet credentialing completed**; MIMIC data still pending delivery | Independent-researcher path with ORCID + reference worked within 1 week | user update |
| 2026-04-22 | **TAB legal corpus loaded** via `ildpil/text-anonymization-benchmark` | 200 ECHR court cases with 7348 PHI spans; fills the M3 legal OOD slot from roadmap §3.2.1 | `src/load_tab.py` |
| 2026-04-22 | **LoRA baseline scaffolded** (not trained) | peft config + data loader + smoke-test validated; training deferred to M3 Week 1 Day 1 | `src/pipelines/lora_finetune.py` |
| 2026-04-22 | **WikiText-103 coherence sample cached** | 1000 lines; M3 Perplexity metric dependency | `src/load_coherence_baseline.py` |
| 2026-04-22 | **PCA/t-SNE visualization for vectors** | Roadmap §3.4 optional + §10.1 advice; cheap figure for RQ2 narrative | `src/viz/vector_viz.py` |
| 2026-04-22 | **Manuscript §Methods + §Datasets drafts** | Roadmap §6.3 "write as you go" directive; consolidates 7 data cards + 3 plan docs into prose | `docs/manuscript/` |
| 2026-04-22 | **Notebook subdir renamed `notebook/` → `notebooks/`** | User directive; align with the `notebooks/` convention in roadmap §7.2 | user directive |
| 2026-04-22 | **v3 ensemble corpus + SAE-denoised variant plan** (not yet executed) | Deep research surfaced paired-rewrite + multi-generator ensemble as highest-leverage mitigation per 2024-2026 literature (PairCFR, PersonaHub, SAE-TS); with non-identifiability limitations framing per Tan 2024, Braun 2025, Pres 2025 | `project_plan/M3_surface_form_v3.md` |
| 2026-04-22 | **Context-length ablation pilot executed** — v0_minimal corpus (50 × 3 PII, 5-10 words, neutral style) + vectors + 4-measurement report | Outcome: H_C (minimal wins) for addresses + phones — M5 ρ drops by 0.35 and 0.38 respectively, OOD transfer equal-or-better. [^dl1] | `results/llama-3-2-1b/eval/pilot_context_length.md`, `project_plan/M2_pilot_context_length.md` |
| 2026-04-22 | **v3 ensemble plan downgraded — reformulated Part 2 gate** | Pre-pilot plan asked "does ensemble reduce ρ vs v1_rich?"; post-pilot gate asks "does ensemble add anything on top of minimal-context?" For 2 of 3 PII... [^dl2] | `project_plan/M3_surface_form_v3.md` Part 2 update block |
| 2026-04-23 | **v1_multipronoun corpus (names only)** — deterministic rewrite of v1_rich pronoun anonymous side to uniformly sample {they, she, he} | Breaks the singular-they → gendered-pronoun confound in v1_rich M6 while preserving the steering direction (cos L12 = 0.93) and OOD drop rate. Locked as M3 names primary. | `src/augment_names_multipronoun.py`; `results/llama-3-2-1b/eval/names_rework.md` |
| 2026-04-23 | **Per-PII-type config locked** — names: v1_multipronoun/multi_pronoun/L12; addresses: v0_minimal/pronoun/L03; phones: v0_minimal/pronoun/L12 | Replaces the unified-L12 M2 configuration. Addresses L03 is the project headline: +0.51 OOD drop vs uniform L12. Phones L14 layer-sweep peak was a small-sample artifact and was reverted. | `results/llama-3-2-1b/vector_quality_check/per-pii-config.md`; `memory/project_m3_week1_2026_04_23.md` |
| 2026-04-23 | **SAE promoted to first-class interpretability method (RQ4)** | SAE decomposes PII into monosemantic features for all three PII types (phones 9/10 at L08/L12; addresses 5-6/10; names 5-6/10). Dense CAA M6 only works for names; SAE works for all three. | `results/llama-3-2-1b/sae/disentanglement.md` |
| 2026-04-23 | **Geometric composability failure at L12** (RQ3) — tone and structural-PII directions near-parallel (cos ≥ 0.99 for formality × addresses/phones) | Multi-layer composition now required: privacy at L03/L14, tone at L12. Single-layer (privacy + tone) steering abandoned. | `results/llama-3-2-1b/eval/tone_steering.md` |
| 2026-04-23 | **Hybrid multi-hook steering pilot** (L03 dense CAA + L12 SAE + dense CAA) | Composes the per-PII-type per-PII-type config in one forward pass; validated as a single end-to-end inference path. | `src/privacy_steer_hybrid.py` |
| 2026-04-23 | **`reports/` folder gitignored** — advisor-facing reports + HTML renders held locally, not committed | Keeps private/pre-publication reports out of the shared repo; manuscript-ready reports remain under `results/`. | user directive |
| 2026-04-23 | **Combined diagnostics file** — `diagnostics_v1.md` + `diagnostics_v1_vs_v2.md` merged into `vector_quality_check__llama-3-2-1b__full.md` | Single three-way audit document is easier to navigate and eliminates staleness between the two-stage v1-then-v2 reports. | user directive; `results/llama-3-2-1b/vector_quality_check/full__pronoun.md` |
| 2026-04-24 | **Orthogonalization experiment** — `src/pipelines/orthogonalize.py` (per-cell + joint-subspace variants, labeled Mode A / Mode B in the report) | Tests whether cos(v_addr, v_formality) = 0.994 reflects model-level concept superposition. [^dl3] | `results/llama-3-2-1b/eval/privacy_orthogonalization.md` |
| 2026-04-25 | **Cross-corpus audit** (labeled *the cross-corpus audit* in the dossier; `src/audit/corpus_audit.py`) — A1 PII contamination + A2 length/POS/Jaccard + A3 methodology review | Reviewer-driven concern about whether cos = 0.994 reflects model overlap or corpus overlap. [^dl4] | `audit/data_audit.md`, `project_plan/M2_data_audit.md`, `results/analysis/data_audit.md` |
| 2026-04-25 | **Reviewer-driven audit follow-ups** — Pavlick survival check + phones audit extension + PII specificity audit | Pavlick infeasible: n_remaining = 134 per polarity (Path A and Path C cancelled). [^dl5] | `results/llama-3-2-1b/audit/pavlick_survival.md`, `results/analysis/data_audit.md`, `results/llama-3-2-1b/audit/pii_specificity_addresses.md` |
| 2026-04-25 | **Path B committed** — re-frame without re-extraction; audit-as-methodology becomes the manuscript spine | The audit follow-ups settled the A/B/C decision: Pavlick is structurally infeasible (the Pavlick survival check), phones is corpus-clean (the phones audit extension), L03 is PII-specific per the specificity audit (the PII specificity audit). [^dl6] | `project_plan/M2_data_audit.md` §"Decision lock"; `project_plan/M2_manuscript_outline.md` |
| 2026-04-25 | **Ensemble synthetic generation considered, not pursued** | Audit's load-bearing confounds (Pavlick PII, length asymmetry, PROPN asymmetry, anonymization-method structural design) are upstream of which LLM authored the priv corpora. [^dl7] | `audit/data_audit.md` §9 |
| 2026-04-25 | **`results/audit_phase0.md` renamed to `results/analysis/data_audit.md`** | Phase numbering is sequencing language for the conversational work, not a stable artifact label. The raw script-generated report keeps the same domain name as the dossier (`audit/data_audit.md`) and analytical writeup (`project_plan/M2_data_audit.md`), parallelising the three views. | user directive |
| 2026-04-28 | **Main-track venue committed** — incorporate every advisor item as non-negotiable foundation; extend with multi-LLM replication, comprehensive test coverage, vendor-confound closure, and human evaluation; audit stays integrated with the main paper as methodological depth (not split off as a workshop submission) | Advisor's review (an internal advisor-review note, not in the public repo) flagged five gaps (phones, tone, single-model, single-vendor, no tests) and recommended workshop. [^dl8] | `project_plan/main_track_plan.md`; `project_plan/advisory_feedback.txt` |
| 2026-05-02 | **`audit.register_control` renamed to `audit.pii_specificity`; "register" prose replaced with "writing style"** | "Register" is sociolinguistics jargon (= formal/casual variety of language) and ambiguous to ML readers. [^dl9] | user directive |


**Notes**

[^dl1]: Outcome: H_C (minimal wins) for addresses + phones — M5 ρ drops by 0.35 and 0.38 respectively, OOD transfer equal-or-better. H_B for names — context not the main artifact axis. Inverts prior assumption that rich-context was the right design; minimal-context becomes per-PII-type config training corpus.
[^dl2]: Pre-pilot plan asked "does ensemble reduce ρ vs v1_rich?"; post-pilot gate asks "does ensemble add anything on top of minimal-context?" For 2 of 3 PII types the answer may be no; ensemble may remain relevant only for names.
[^dl3]: Tests whether cos(v_addr, v_formality) = 0.994 reflects model-level concept superposition. Per-cell orthogonalization: drop_addr 0.167 → 0.667–1.000 across three tone dims. Joint-subspace orthogonalization (n=80 re-run 2026-05-09): drop_names = 0.833 [CI 0.688, 0.958], drop_addr = 0.456 [CI 0.216, 0.714] — names preserved, not collapsed; the earlier n=20 "1.000 → 0.000" claim was bootstrap noise. Eight orthogonalized vectors saved at `vectors/privacy/{addresses,names}/.../orth/*.pt`; not deployed.
[^dl4]: Reviewer-driven concern about whether cos = 0.994 reflects model overlap or corpus overlap. Findings: Pavlick formality-high 56.4% PII, parallel length asymmetry on both sides, parallel PROPN-density asymmetry, style-prompt asymmetry between v0_minimal (formal) and v1_multipronoun (casual). Three converging confounds explain the cosine without invoking superposition.
[^dl5]: (the Pavlick survival check) Pavlick infeasible: n_remaining = 134 per polarity (Path A and Path C cancelled). (the phones audit extension) Phones is the cleanest priv corpus on every audited axis. (the PII specificity audit) L03 finding for addresses is PII-specific (style-robust) — both v0_minimal (formal) and v1_rich (casual) extracted v_addr peak at L03 with drop = 1.000.
[^dl6]: The audit follow-ups settled the A/B/C decision: Pavlick is structurally infeasible (the Pavlick survival check), phones is corpus-clean (the phones audit extension), L03 is PII-specific per the specificity audit (the PII specificity audit). Manuscript spine (as of 2026-04-25): per-PII layer profile (engineering) + phones SAE monosemanticity (interpretability) + names collapse under joint-subspace orthogonalization (residual interpretability). Reframed: addresses × tone "concept superposition" → corpus-driven cosine inflation; orthogonalization → deployment-time denoising. New Limitation: Pavlick formality is length-bimodal. Workshop-track venue at the time of this commit (upgraded to main-track on 2026-04-28; see entry below). The third spine item — names collapse — was retracted on 2026-05-09 under a larger-n bootstrap re-run; current manuscript spine is the two surviving items (per-PII layer profile + phones SAE monosemanticity), with the cross-corpus audit protocol itself as the methodology contribution.
[^dl7]: Audit's load-bearing confounds (Pavlick PII, length asymmetry, PROPN asymmetry, anonymization-method structural design) are upstream of which LLM authored the priv corpora. Documented in `audit/data_audit.md` §9 "Alternatives considered" with cost estimate (~1–2 days regeneration cycle) and manuscript treatment (§7 Limitations + §8 Future Work).
[^dl8]: Advisor's review (an internal advisor-review note, not in the public repo) flagged five gaps (phones, tone, single-model, single-vendor, no tests) and recommended workshop. User decision: those items are the *minimum* a main-track submission must clear, not blockers to a workshop fallback. If main-track execution slips on any required item, that item is named in §Limitations and the claim is narrowed accordingly (named in `§Limitations`); workshop is not a venue fallback. Phased execution plan + decision gates in `project_plan/main_track_plan.md`. M3 catalog (`project_plan/M3_plan.md`) consumed unchanged; main-track-specific deltas (multi-LLM, comprehensive tests, vendor closure, human eval, manuscript rewrite) live only in main_track_plan.md.
[^dl9]: "Register" is sociolinguistics jargon (= formal/casual variety of language) and ambiguous to ML readers. The audit measures whether PII suppression is *PII-specific* vs a side effect of writing style — call it what it measures. Pure rename: same code, same methodology, same outputs (now at `results/{alias}/audit/pii_specificity_addresses.md`). All linguistics-sense "register" mentions across code and docs replaced with "style" / "writing style" for clarity.

---

## 5. Evolution diagrams

### 5.1 Data flow — proposed (roadmap)

```
  synthetic PII (GPT-4/Llama-70B) ──┐
  AI4Privacy                        ├─► contrastive pairs ──► mean-diff at L1..16 ──► dense vectors
  Stanford Politeness / GYAFC / Yelp┤                                                     │
  WikiText-103 (coherence)          │                                                     ├─► inference hook
                                    │                                                     │
  i2b2 2014 (clinical OOD)          ├─► held out for RQ5                                  └─► SAE probe (fallback: GPT-2)
  TAB (legal OOD)                   ┘                                                          │
                                                                                               └─► RQ4 finding
```

### 5.2 Data flow — experimented (M2 actual)

```
  synthetic PII via Claude ─────────┐
  AI4Privacy (MMD gold set)         ├─► v1_rich pairs (1350) ──► mean-diff ──► 1071 v1_rich vectors ──► sanity check (pass on __PHH_00382__)
  Intel/polite-guard (politeness)   │             │                          │
  Pavlick (formality, ← GYAFC swap) ├             │                          ├─► SAE probe (chanind native, 6 reports)
  yelp_polarity                     │             │                          │
  WikiText-103 (cached for M3)      │             ▼                          ▼
  MTSamples + Claude PHI injection  ├─► synth clinical (199 notes, OOD)   6-metric diagnostics
  TAB (loaded 04-22)                ├             │
  [MIMIC pending]                   ┘             ▼
                                          augment_noise.py
                                                  │
                                                  ▼
                                           v2 noisy pairs (1350)
                                                  │
                                                  ▼
                                           mean-diff ──► 918 v2 vectors ──► vector_quality_check__llama-3-2-1b__full (triple-variant audit)
```

### 5.3 Data flow — expected (after v3 + M3)

```
  ensemble generators (Claude + GPT-4o + Gemini + Llama-70B-local, 25% each)
              │
              ├─► paired-rewrite v3 pairs
              │         │
              │         ├─► SAE-denoised variant for worst cells (addresses/phones L4)
              │         │
              │         ▼
              │   mean-diff ──► 918 v3 vectors ──┐
              │                                   │
  AI4Privacy anchored (40% of v3) ───────────────┤
                                                  │
                                                  ▼
                                   diagnostics_v1_rich_v2_v3.md
                                                  │
                                                  ▼
                                      §5.3 manuscript chapter
                                                  │
  v1_rich (Claude-only) + v2 (deterministic noise) + v3 (ensemble + real-anchored)
                                                  │
                                                  ▼
                                   per-PII-type config layer/scale sweep ──► per-entity-type breakdown
                                                  │                    │
                                                  ▼                    ▼
                              4-baseline comparison (vanilla /    composability matrix
                              Presidio / prompt / LoRA / steer)        (Privacy × Tone)
                                                  │                    │
                                                  ▼                    ▼
                                    cross-domain transferability:  failure taxonomy
                                    synth clinical → MIMIC (if     (6 categories)
                                    available) → TAB legal
                                                  │
                                                  ▼
                                    15-metric evaluation report
                                                  │
                                                  ▼
                                    camera-ready manuscript + reproduce.py + slides
```

---

## 6. Cross-references

Repo-local:
- [docs/RESULTS.md](RESULTS.md) — results summary (narrative index of findings + headline figures + links to detailed reports)
- [docs/8-week-roadmap.pdf](8-week-roadmap.pdf) — the *proposed* architecture (source roadmap PDF)
- [docs/manuscript/manuscript_38pp.md](manuscript/manuscript_38pp.md) — prose draft of the method
- [docs/manuscript/manuscript_38pp.md](manuscript/manuscript_38pp.md) — prose draft of the datasets section
- [audit/data_audit.md](../audit/data_audit.md) — standalone audit dossier (narrative + technical reference)
- `M2_data_audit.md` (internal planning doc; not in the public repo) — analytical writeup (cross-corpus audit + audit follow-ups; labeled *the cross-corpus audit* + *the audit follow-ups* there; Path A/B/C decision discussion + locked manuscript framing)
- `M2_manuscript_outline.md` (internal planning doc; not in the public repo) — Path B manuscript outline (workshop-targeted; absorbed as a *source* for main-track manuscript §6 per main_track_plan.md Phase 4.1, not a parallel deliverable)
- `main_track_plan.md` (internal planning doc; not in the public repo) — main-track execution plan (4 phases, decision gates, advisor items as Phase 1 foundation, multi-LLM + comprehensive tests + vendor closure + human eval + manuscript rewrite as Phases 2–4)
- `advisory_feedback.txt` (internal planning doc; not in the public repo) — advisor's review; every flagged item incorporated as a Phase 1 non-negotiable

Local-only (not committed — kept out of the shared repo):
- `project_plan/M2_plan.md` — M2 status table
- `project_plan/M2_execution.md` — M2 end-to-end walkthrough
- `project_plan/M2_overfitting.md` — v1_rich / v2 + 6-metric diagnostics
- `project_plan/M3_surface_form_v3.md` — v3 ensemble mitigation plan
- `memory/project_m2_decisions.md` — locked design choices (author's Claude auto-memory, outside the repo)
- `memory/feedback_notebook_sync.md` — notebook sync rule (author's Claude auto-memory, outside the repo)

## 7. Maintenance

This document is a **living architecture record**. Update the Decision Log whenever:
- A roadmap item is swapped for an alternative (e.g., GYAFC → Pavlick).
- A user directive changes methodology (e.g., notebook format preference).
- External constraints force a path change (e.g., dataset portal paused).
- The literature surfaces a mitigation that's folded into the architecture (e.g., 6-metric diagnostic suite).

The Decision Log is the paper trail — if a reviewer or collaborator later asks "why did you do X?", the answer should be here with a date and source.

---

## Changelog (presentation-only)

Structural and presentation edits applied 2026-05-09. No technical claims, dates, file paths, numbers, or decisions changed.

- **Top-of-doc.** Added a TL;DR section (5 bullets) after the H1; added a "Conventions & glossary" two-column table covering milestones, paths, RQs, corpus variants, diagnostic-metric codes, layer shorthand, and audit codes.
- **Opening paragraph.** Rewrote the line-3 single-sentence ~85-word opener as 3 short paragraphs ("Document scope" subsection); replaced the milestone enumeration with a phrase-level summary.
- **Section reorder.** Moved the "At a glance" block-diagram immediately after the new top-of-doc material so reviewers see the orientation diagram before the corpus-variant taxonomy.
- **Decision log §4.** Sorted all 41 entries strictly by ascending date; condensed nine rationale cells > 40 words to one tight claim each, with displaced detail moved to numbered footnotes [^dl1]–[^dl9] at the end of §4.
- **§3.3 fix.** Renamed the malformed heading "profile-lockin work Robustness" → "Robustness experiments (M3 Week 6)"; replaced the broken "§profile lockin above" cross-reference with the §2.10 anchor.
- **Internal milestone naming.** Replaced "profile lockin" / "profile-lockin work" / "post-lockin" prose phrasings with milestone-relative language ("M3 Week 1", "M3 Week 2", "after the M2 audit").
- **§3.6 retracted row.** Moved the strikethrough names-collapse contribution out of the main contributions table into a separate "Retracted / revised claims" sub-table immediately below.
- **Corpus-variant table.** Tightened the Construction and Purpose columns to one clause each; moved per-variant detail prose to a bullet list immediately after the table.
- **Run-on sentences.** Split the §3.5 main-track venue paragraph and the §"What survives the audit cleanly" passage into shorter sentences; no two-em-dash sentences remain in those passages.
- **Spelling.** Normalized to US English: anonymisation→anonymization, normalisation→normalization, labelled→labeled, artefact→artifact, behaviour→behavior, optimise→optimize, organise→organize, characterise→characterize, generalise→generalize, recognise→recognize, summarise→summarize, orthogonalisation→orthogonalization. File paths, citations, and code identifiers preserved.
- **Voice.** Standardized main-prose project-action phrasings to first-person plural ("we"); preserved "user directive" / "user update" / "user preference" inside the Decision Log Source column where they function as provenance labels.
- **Cross-references.** Standardized repo-file references to the `[\`path/to/file.md\`](../path/to/file.md)` Markdown-link form where they previously appeared as bare backticks or unbacticked strings.
