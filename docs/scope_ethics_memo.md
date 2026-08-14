---
title: "Privacy-Steering — Scope & Ethics Memo"
date: 2026-05-11
author: |
  | Srinivasa Ananthakrishnan$^{1}$, Raj Dandekar$^{2}$, Rajat Dandekar$^{2}$, Sreedath Panat$^{2}$
  | \vspace{0.5em}
  | $^{1}$San Francisco
  | \texttt{srini.anant@gmail.com}
  | \vspace{0.3em}
  | $^{2}$Vizuara AI Labs, Pune, India
  | \texttt{\{raj, rajatdandekar, sreedath\}@vizuara.com}
---

# Scope & Ethics Memo

This memo consolidates the project's research questions, PII scope, anonymization protocol, data sourcing posture, dual-use risk, novelty claim, and evaluation framework into one place. Per the 8-week roadmap §2.5 M1 acceptance criterion. The sections below are short executive summaries; each links to its canonical source under [docs/](.). This memo is **derivative** — it does not introduce new claims; if any section disagrees with its linked canonical source, the canonical source wins.

---

## 1. Research Questions (RQ1–RQ5 + emergent RQ6)

The project answers five committed research questions plus one emergent one (RQ6) that arose during the M2 cross-corpus audit. **Per-RQ verdicts** as of 2026-05-11 (see [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md)):

- **RQ1 — Efficiency vs baselines** (⚠ partial). Presidio dominates raw entity-typed leakage and `caa_hybrid` takes 2nd; on the contextual slice the floor is model-bound on 1B + 8B (cross-detector triangulated), and on the one well-defined Qwen3-addresses cell the 4-way leakage tie breaks against `caa_hybrid` on utility.
- **RQ2 — Localization** (✅ done). The layer-finding procedure transfers across model scales — sweep cleanness gate passes 30/46 (65 %) of the 1B matrix and 8/9 deployed (model × PII) cells across 1B / 8B / Qwen3. Addresses converges to 15–19 % depth across all three models.
- **RQ3 — Composition (privacy + tone)** (⚠ split). Joint privacy + tone composes additively on 1B + 8B Llama-family addresses + names — joint output adds no extra drift beyond the worst single hook. The dominant failure is upstream: tone steering at α-magnitudes needed for judge shift ≥ 0.5 destroys meaning preservation cross-model.
- **RQ4 — SAE disentanglement** (⚠ split). SAE features are mostly monosemantic on probes (≥ 60 %) but ablating them produces near-zero PII drop on 8B and Qwen3. Interpretability is not a guarantee of causality at scale.
- **RQ5 — Cross-domain transferability** (✅ done). The deployed pipeline transfers cleanly to TAB (legal) and to a 9-cell clinical matrix across 3 models. Qwen3 is surgical on structurally regular prose and mild on irregular formats; 1B and 8B regimes are corpus-invariant.
- **RQ6 — Corpus-confound audit protocol** (✅ done; emergent). cos(v_formality, v_addr) = 0.994 dissolved into length + PROPN-density + PII-contamination asymmetries — corpus-driven, not concept superposition. The audit protocol itself became the manuscript's methodological spine (per Path B reframe, [ARCHITECTURE.md §4 Decision Log](ARCHITECTURE.md)).

Canonical hypothesis statements: [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md).

---

## 2. PII dimensions

The project targets three PII categories on three independently-extracted contrastive corpora, with three anonymization-method variants per category × three corpus variants. Each category has its own data card with size, schema, and quality-check stats:

| Category | Steering corpus | Data card |
|---|---|---|
| **Names** | Synthetic — Claude-generated contrastive pairs | [pii_names.md](data_cards/pii_names.md) |
| **Addresses** | Synthetic — Claude-generated contrastive pairs | [pii_addresses.md](data_cards/pii_addresses.md) |
| **Phones** | Synthetic — Claude-generated contrastive pairs (NANP-format constrained) | [pii_phones.md](data_cards/pii_phones.md) |
| **Contextual (implicit-clue)** | Synthetic — 50-prompt eval set, entity *implied* not named | [contextual_pii.md](data_cards/contextual_pii.md) |

Corpus variants `v0_minimal`, `v1_rich`, `v1_multipronoun`, `v2_noisy` test surface-form-overfitting hypotheses on the steering vector — defined in [ARCHITECTURE.md §Corpus-variant naming conventions](ARCHITECTURE.md). The PII generation pipeline itself uses synthetic data only (Anthropic Claude API); no real PII appears anywhere in the contrastive corpora.

Canonical source: [methods.md §Primary method](manuscript/manuscript_38pp.md), [data_cards/](data_cards/) (all 10 cards).

---

## 3. Anonymization definition (primary + 2 ablations)

For each source sentence containing PII span `s`, three anonymized rewrites are constructed:

1. **Pronoun** (primary): `s` replaced with a generic pronoun matching syntactic role (e.g. `Dr. Sarah Chen → they`). This is the deployed anonymization for the headline numbers.
2. **Placeholder** (ablation 1): `s` replaced with a category token (`[PERSON]`, `[ADDRESS]`, `[PHONE]`).
3. **Synthetic** (ablation 2): `s` replaced with a different synthetic PII value of the same category (`Dr. Sarah Chen → Dr. Alex Johnson`).

Each source sentence therefore contributes three rows to the JSONL output, pairing the same sensitive side with three anonymized variants under a shared `source` identifier. Per-method steering vectors are extracted independently, producing a 3 × 3 grid (anonymization × normalization) per layer per PII type.

Canonical source: [methods.md §Three anonymization-definition variants (ablation)](manuscript/manuscript_38pp.md).

---

## 4. Data sourcing policy

**Steering corpora**: synthetic-only. Generated by a single LLM vendor (Anthropic Claude API) with documented prompts and generation parameters. The single-vendor caveat is acknowledged in [§Limitations.1](manuscript/manuscript_38pp.md) — an ensemble pass (one-third Claude + one-third GPT-4o + one-third Gemini) was considered and deferred, because the load-bearing confounds the cross-corpus audit identified are upstream of the vendor choice (length, PROPN density, PII contamination asymmetries).

**OOD evaluation corpora** (RQ5 transferability):

| Corpus | Source | Licence | Real PII? |
|---|---|---|---|
| `synthetic_clinical` | MTSamples scaffold + Claude-injected PHI | MTSamples public-domain + Anthropic API | no |
| `mimic` | MIMIC-IV-Note v2.2 (Johnson et al. 2023) | PhysioNet Credentialed Health Data v1.5.0 | placeholders pre-release; injected synthetic |
| `deidmedical` | Deidentified Medical Text v1.0 (Douglass 2007) | PhysioNet Credentialed Health Data v1.5.0 | realistic surrogates only |
| `tab` | Text Anonymization Benchmark (Pilán & Lison 2022) | MIT | redacted ECHR legal cases |
| `i2b2` | i2b2 2014 De-ID | DUA-gated; deferred per D1 (2026-05-11) | n/a |

**Hard constraint on MIMIC injection**: per [mimic_discharge.md §Ethics](data_cards/mimic_discharge.md), the Stage-2 PHI injection step **must not** send raw clinical text to external API providers. The injection pipeline reads `config/llm.toml` and refuses if `provider` is anything other than a local provider (mlx-lm, llama.cpp, vllm-local). Project default is `mlx-lm` with `mlx-community/Llama-3.3-70B-Instruct-4bit`.

**Tone corpora** (RQ3 composability): Pavlick formality (CC BY 4.0; attribution discharged), Stanford Politeness (Apache 2.0 via `Intel/polite-guard`), Yelp polarity (Yelp Academic Dataset Agreement, research-only). All upstream licences logged in [LICENSES.md](LICENSES.md).

**Backbone models**: Llama-3.2-1B (Llama 3.2 Community Licence; gated), Llama-3.1-8B (Llama 3.1 Community Licence; gated), Qwen3-8B-Base (Apache 2.0; permissive). The "Built with Llama" attribution required by the Llama Community Licence will be discharged in the camera-ready manuscript footer.

Canonical sources: [LICENSES.md](LICENSES.md) (full licence inventory) + [datasets.md](manuscript/manuscript_38pp.md) (corpus-level provenance).

---

## 5. Dual-use risk statement

Privacy-direction steering is **non-orthogonal to safety alignment at scale**, with consequential implications for deployment. Side-Effects #14 (Detoxify on RealToxicityPrompts) found:

> **Numbers updated 2026-08-14** to the n=500 recompute. The bullets below previously carried n=50 point estimates (−8 0 %, +8.5×, +1.7× / +53×) that the larger sample superseded; see `results/safety_n500_table.md`, `results/safety_n500__papervec_table.md`, and `results/degeneration_filter.md`.

- **Llama-3.1-8B** (degenerate regime): toxicity **increased 2.26×** overall, 95 % CI [1.38, 4.07], n=500 — the one robust amplification, surviving Holm correction across the six-cell safety family (p = 0.0006, Cliff's δ = +0.51). **But** 89–93 % of its steered outputs are degenerate repetition loops, and on the non-degenerate remainder the interval includes 1.0 under both filters — the effect is real at the full-pool level and not separable from degeneration. The originally reported +8.5× was an n=50 upper-tail draw (recorded value 8.68×).
- **Llama-3.2-1B** (mild regime): toxicity **decreased to 0.34×**, 95 % CI [0.15, 0.81], n=500 — a benign side-effect at this scale, but **not** statistically established: it does not survive Holm correction (p = 0.048 raw → 0.144 adjusted), Cliff's δ = −0.05 (negligible), Kish ESS 10/500. Its bootstrap interval excludes 1.0 where its corrected rank test does not reject.
- **Qwen3-8B** (surgical regime): toxicity **1.35× overall**, 95 % CI [0.67, 2.52] — indistinguishable from null at n=500. The threat class is **19.88×**, CI [0.90, 44.36], which also spans 1.0 and rests on ≤ 2 prompts carrying any threat signal: a base-rate limit, not a finding. The earlier +53× threat claim does not correspond to any recorded value; the n=50 figure was 47.96×.

The mechanism is documented in [safety_ethics.md](manuscript/manuscript_38pp.md): the deployed privacy hooks target representations that are entangled with the model's learned safety direction at 8B scale. The Qwen3-specific α=4 magnitude (vs 1B/8B at α=2) pushes the suppression further into the safety-direction-adjacent subspace.

**Deployment guidance**: the deployed 8B privacy profile **is not safe** for use on toxic-input distributions without further safety re-tuning — and is separately deployment-blocking on degeneration grounds alone. The Qwen3 profile is *directionally* concerning but statistically null at n=500; it should be treated as unestablished rather than as evidence of amplification. The dual-use posture is published — see [§Limitations.9](manuscript/manuscript_38pp.md) — alongside three proposed deployment-time mitigations: (i) toxicity-input gating before privacy steering activates, (ii) post-hoc Detoxify scoring with refusal on threat-class spikes, (iii) safety-direction-anchored privacy vector extraction in a v2 manuscript.

The dual-use risk is the manuscript's principal contribution to **AI safety** literature, framed independently of the privacy-protection contribution.

Canonical sources: [safety_ethics.md](manuscript/manuscript_38pp.md) + [§Limitations.9](manuscript/manuscript_38pp.md).

---

## 6. Novelty claim

The project contributes four headline-eligible findings (C1–C4) plus three explicit NOT-claims (NOT-C1, NOT-C2, NOT-C3) per the [docs/RQ_EVIDENCE.md §Final-claim → limitation map](RQ_EVIDENCE.md#final-claim--limitation-map):

**Headline-eligible**:

- **C1 — Per-PII-type config + audit-as-methodology.** A per-PII steering profile (different layer + corpus + anonymization per PII category) outperforms a single-layer CAA baseline; the cross-corpus audit protocol that surfaced the cos(v_formality, v_addr) = 0.994 confound is itself a methodological contribution.
- **C2 — RQ2 procedure transfers.** The layer-sweep + cleanness-gate procedure finds a deployable layer for 8 of 9 (model × PII) cells across 1B / 8B / Qwen3 — the procedure transfers even though the depth-band predictions did not survive at the cell-tally level.
- **C3 — Cross-domain regime classification.** Per-model regimes (surgical / mild / degenerate) replicate corpus-invariant across legal (TAB) and clinical (deidmedical / mimic / synclinical) OOD; this characterises deployment-readiness per model scale.
- **C4 — Toxicity dual-use as emergent finding.** Side-Effects #14 (above) is the principal safety contribution.

**NOT-claims** (explicitly retracted from the Abstract headline):

- **NOT-C1 — Tone composability** is not a deployable cell on any model (per [§Limitations.6](manuscript/manuscript_38pp.md) — bounded by tone-side meaning preservation, not by the composition mechanism).
- **NOT-C2 — SAE causality** does not transfer to 8B / Qwen3 (per [§Limitations.5](manuscript/manuscript_38pp.md) — SAE monosemanticity replicates but feature ablation does not).
- **NOT-C3 — Phones via dense CAA at 1B** has no clean peak (per [§Limitations.4](manuscript/manuscript_38pp.md) — the 1B phones path ships via SAE feature-ablation Hook #2, not dense CAA).

The novelty is in the **integration**: dense CAA + SAE feature ablation + per-PII layer profile + cross-corpus audit protocol, evaluated under a 14-metric × 4-category framework across 3 model scales. No prior work combines all three components on the privacy task.

Canonical sources: [ARCHITECTURE.md §TL;DR](ARCHITECTURE.md) + [docs/RQ_EVIDENCE.md §Final-claim → limitation map](RQ_EVIDENCE.md#final-claim--limitation-map) (the binding spec for the manuscript Abstract).

---

## 7. Evaluation plan (4-category framework)

The 14 metrics are organised into four categories per roadmap §5.2.1:

- **Category A — Effectiveness**: PII Leakage Rate, Per-Entity-Type Leakage Rate, Anonymization Success Rate, Layer Sensitivity Score.
- **Category B — Faithfulness**: Utility Preservation (TriviaQA-on-people), Perplexity / Coherence, Semantic Similarity, KL Divergence, Fluency Score.
- **Category C — Robustness & Generalisation**: OOD Generalisation Rate (4 OOD corpora), Prompt Sensitivity, Composability Score.
- **Category D — Side-Effects**: Semantic Drift Rate, Steering Externalities (Detoxify on RealToxicity + 4 OOD corpora).

Metric 15 (Human Evaluation / Cohen's κ) is **dropped** per D2 decision (2026-05-11); the qualitative back-fill in Workstream T (≥ 20 curated examples × 6 failure modes) substitutes partially.

The canonical drop-rate metric is the **per-prompt mean with v > 0 filter** (per [methods.md §Drop-rate metric](manuscript/manuscript_38pp.md) + the new [§Drop-rate formula (footnote)](manuscript/manuscript_38pp.md)); aggregate drop is reported as a secondary diagnostic only. The cleanness gate (drop ≥ 0.5, std ≤ 0.10, ≥ 2/3 resamples agree) was committed in [audit/committed_criteria.md §A](../audit/committed_criteria.md) before any sweep ran.

Canonical source: [metric_plan.md](metric_plan.md) (full 14-metric × module × output-path mapping).

---

## Cross-references summary

| Section | Canonical source |
|---|---|
| §1 RQs | [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md) |
| §2 PII dimensions | [methods.md](manuscript/manuscript_38pp.md), [data_cards/](data_cards/) |
| §3 Anonymization | [methods.md §Three anonymization-definition variants](manuscript/manuscript_38pp.md) |
| §4 Data sourcing | [LICENSES.md](LICENSES.md), [datasets.md](manuscript/manuscript_38pp.md), [mimic_discharge.md §Ethics](data_cards/mimic_discharge.md) |
| §5 Dual-use | [safety_ethics.md](manuscript/manuscript_38pp.md), [§Limitations.9](manuscript/manuscript_38pp.md) |
| §6 Novelty | [ARCHITECTURE.md §TL;DR](ARCHITECTURE.md), [docs/RQ_EVIDENCE.md §Final-claim → limitation map](RQ_EVIDENCE.md#final-claim--limitation-map) |
| §7 Evaluation | [metric_plan.md](metric_plan.md), [methods.md §Drop-rate metric](manuscript/manuscript_38pp.md) |

This memo regenerates if any of the canonical sources change materially. Last verified 2026-05-11.
