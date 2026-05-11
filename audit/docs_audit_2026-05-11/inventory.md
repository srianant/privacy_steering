# docs/ Inventory — Phase 1 of docs audit

**Date**: 2026-05-11 · **Files surveyed**: 22 (21 `.md` + 1 `.pdf`)

Per-file: path, line count, H1 (first `# Heading`), and the ordered list of H2s (`## Heading`). PDFs report page count in place of line count and have no markdown headings.

| Path | Lines | H1 | H2 headings |
|---|---:|---|---|
| `docs/8-week-roadmap.pdf` | _PDF_ | _(PDF)_ | _27 pages_ |
| `docs/ARCHITECTURE.md` | 855 | Architecture & Evolution | TL;DR · Table of contents · Conventions & glossary · Document scope · At a glance · Corpus-variant naming conventions · 1. Proposed Architecture (Roadmap, 2026-03-28) · 2. Experimented Architecture (M2, as of 2026-04-22) · 3. Expected Architecture (M3–M4 projected) · 4. Decision Log · 5. Evolution diagrams · 6. Cross-references · 7. Maintenance · Changelog (presentation-only) |
| `docs/LICENSES.md` | 64 | Model & SAE License Inventory | Backbone models · Sparse-autoencoder weights · Non-model artefacts · Commercial-use roll-up for the manuscript · How to add a new model |
| `docs/MODULE_MODEL_TRACKER.md` | 171 | Module × Model Tracker | Pipelines · SAE / audit / eval · §A2 OOD datasets · Model-independent modules · Active code changes (Batch A — 2026-04-29) · Llama-3.2-1B post-OOD-refresh re-run (2026-05-01) · Runner stability fixes — 2026-04-30 · Llama-3.1-8B aggregate verdict (Phase 2.1, 2026-04-30) · Multi-LLM Phase 2.1 — completion log (2026-05-02 → 2026-05-03 α=4 upgrade) · Remaining backlog (post-recovery) · Tier 1 multi-LLM closure (2026-05-03) |
| `docs/RESULTS.md` | 805 | Privacy Steering — Results Summary | Status summary · Terms used in this doc · TL;DR — six headline findings · How to read this · Table of contents · 1. The per-PII-type config · 2. Corpus overfitting audit · 3. SAE disentanglement · 4. Baselines — LoRA vs CAA · 5. Composability and the audit-driven reframe · 6. Cross-corpus audit and the Path B reframe · 6.4 Multi-LLM transferability · 6.5 Evaluation framework (15 metrics × 3 models) · 6.6 Cross-domain transfer · 6.7 RealToxicity dual-use — privacy steering perturbs toxicity-suppression at sc · 6.8 §Future Work cells · 7. The hybrid multi-hook pipeline · 8. Open threads · 9. Research-question mapping · 10. Detailed-report index · Maintenance note |
| `docs/RQ_STATUS.md` | 428 | Research Questions — Status Report | Table of contents · Status legend · Terminology (project-specific) · Status overview · RQ1 ⚠ — Efficiency vs baselines · RQ2 ✅ — Localization · RQ3 ⚠ — Composition (privacy + tone) · RQ4 ⚠ — SAE Disentanglement · RQ5 ✅ — Cross-Domain Transferability · RQ6 ✅ — Corpus-Confound Audit Protocol *(added post-audit)* · Side-Effects Metric #14 ✅ *(emergent headline)* |
| `docs/data_cards/_template.md` | 66 | Data Card — {dataset_name} | Identity · Source · Licence · Size & composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/contextual_pii.md` | 56 | Data Card — contextual_pii | Identity · Source · Purpose · Licence · Size & composition · Schema · Use in this project · Caveats · Presidio false-positive rate (post-generation sanity check, 2026-05-07) |
| `docs/data_cards/deidmedical.md` | 53 | Data Card — deidmedical (Deidentified Medical Text v1.0) | Identity · Source · Licence · Size & composition (filtered subset) · Schema (cached JSONL row) · Use in this project · Caveats / known limitations |
| `docs/data_cards/mimic_discharge.md` | 58 | Data Card — mimic_discharge (MIMIC-IV-Note discharge summaries) | Identity · Source · Licence · Size & composition (filtered cache) · Schema (cached JSONL row, pre-injection) · Pipeline (this card covers Stage 1 only) · Use in this project · Caveats / known limitations |
| `docs/data_cards/pii_addresses.md` | 72 | Data Card — pii_addresses | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks (per results/analysis/eda_report.md, 2026-04-15) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/pii_names.md` | 72 | Data Card — pii_names | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks (per results/analysis/eda_report.md, 2026-04-15) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/pii_phones.md` | 72 | Data Card — pii_phones | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks (per results/analysis/eda_report.md, 2026-04-15) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/synthetic_clinical.md` | 55 | Data Card — synthetic_clinical | Identity · Source · Licence · Size · Schema · Splits · Quality checks (per results/analysis/eda_report.md) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/tone_formality.md` | 57 | Data Card — tone_formality | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/tone_politeness.md` | 57 | Data Card — tone_politeness | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/tone_sentiment.md` | 57 | Data Card — tone_sentiment | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/manuscript/CHANGELOG.md` | 259 | Manuscript copy-edit CHANGELOG — 2026-05-11 | (a) Sections moved · (b) Internal references stripped · (c) Items flagged for author attention · Diff summary · Phase 1 — Mechanical strip (no content judgment calls) · Phase 2 — Structural restructure · Suggested commit messages |
| `docs/manuscript/datasets.md` | 118 | Datasets | Overview · Contrastive PII pairs (primary) · Noisy variant (reviewer-driven robustness) · Tone corpora (composability) · Clinical OOD — three-corpus triangulation · Legal OOD — TAB · Coherence reference — WikiText-103 · Diagnostic gold set — AI4Privacy · Data availability · Citations used (placeholder bibkey list — author to populate bib file) |
| `docs/manuscript/limitations.md` | 79 | Limitations and Caveats | §Limitations.1 — Single-vendor synthetic generation · §Limitations.2 — Corpus length and structural asymmetries · §Limitations.3 — Names profile transferability at 8B+ scale · §Limitations.4 — Phones at 1B: no clean dense-CAA peak · §Limitations.5 — SAE monosemanticity replicates; SAE-feature ablation does not · §Limitations.6 — Joint priv + tone composition is bounded by tone-side meaning-p · §Limitations.7 — Contextual-PII: model-bound floor and utility-tie-break loss · §Limitations.8 — Out-of-domain generalization: i2b2 pending DUA · §Limitations.9 — Privacy direction is non-orthogonal to safety alignment at scal |
| `docs/manuscript/methods.md` | 131 | Methods | Primary method: contrastive-pair mean-difference steering · Pooling and token-position ablation · Three normalization variants per layer · Three anonymization-definition variants (ablation) · Backbone, hardware, and precision · Inference-time steering hook · Evaluation protocol and comparable scope · Drop-rate metric · Tone vectors for composability · Overfitting diagnostics (primary-vs-noisy audit) · Implementation · Results bound (move to §Results) · Citations used (placeholder bibkey list — author to populate bib file) |
| `docs/manuscript/safety_ethics.md` | 35 | Safety and Ethics — Privacy-Direction Non-Orthogonality to Safety Alignment | Cross-model finding · Mechanism · Implications · Caveat from clinical OOD · Emergent-with-scale framing |

---

## Per-section count summary

Total `.md` files: 21
Total `.pdf` files: 1
Total `.md` lines: 3620

### Per-subdirectory breakdown

| Subdirectory | File count | Notes |
|---|---:|---|
| `docs/` | 6 | 5 .md, 1 .pdf |
| `docs/data_cards/` | 11 | 11 .md |
| `docs/manuscript/` | 5 | 5 .md |
