# docs/ Inventory — Phase 1 of docs audit (2026-05-12)

**Files surveyed**: 41 total (under `docs/` + repo-root `README.md`).

| Path | Type | Lines | H1 | H2 / Sections |
|---|---|---:|---|---|
| `README.md` | markdown | 116 | Privacy Steering on Llama-3.2-1B | Status (2026-04-23) · Headline results · Repo tour · Reproduce the headline audit · Documentation index · Environment |
| `docs/8-week-roadmap.pdf` | pdf | binary |  | 27 pages |
| `docs/ARCHITECTURE.md` | markdown | 855 | Architecture & Evolution | TL;DR · Table of contents · Conventions & glossary · Document scope · At a glance · Corpus-variant naming conventions · 1. Proposed Architecture (Roadmap, 2026-03-28) · 2. Experimented Architecture (M… |
| `docs/LICENSES.md` | markdown | 64 | Model & SAE License Inventory | Backbone models · Sparse-autoencoder weights · Non-model artefacts · Commercial-use roll-up for the manuscript · How to add a new model |
| `docs/RESULTS.md` | markdown | 807 | Privacy Steering — Results Summary | Status summary · Terms used in this doc · TL;DR — six headline findings · How to read this · Table of contents · 1. The per-PII-type config · 2. Corpus overfitting audit · 3. SAE disentanglement · 4. … |
| `docs/data_cards/_template.md` | markdown | 66 | Data Card — {dataset_name} | Identity · Source · Licence · Size & composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/contextual_pii.md` | markdown | 83 | Data Card — contextual_pii | Identity · Source · Purpose · Licence · Size & composition · Schema · Use in this project · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/deidmedical.md` | markdown | 83 | Data Card — deidmedical (Deidentified Medical Text v1.0) | Identity · Source · Licence · Size & composition (filtered subset) · Schema (cached JSONL row) · Use in this project · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Ch… |
| `docs/data_cards/mimic_discharge.md` | markdown | 95 | Data Card — mimic_discharge (MIMIC-IV-Note discharge summaries) | Identity · Source · Licence · Size & composition (filtered cache) · Schema (cached JSONL row, pre-injection) · Pipeline (this card covers Stage 1 only) · Use in this project · Splits · Quality checks … |
| `docs/data_cards/pii_addresses.md` | markdown | 72 | Data Card — pii_addresses | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks (per results/analysis/eda_report.md, 2026-04-15) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/pii_names.md` | markdown | 72 | Data Card — pii_names | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks (per results/analysis/eda_report.md, 2026-04-15) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/pii_phones.md` | markdown | 72 | Data Card — pii_phones | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks (per results/analysis/eda_report.md, 2026-04-15) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/synthetic_clinical.md` | markdown | 55 | Data Card — synthetic_clinical | Identity · Source · Licence · Size & composition · Schema · Splits · Quality checks (per results/analysis/eda_report.md) · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/tone_formality.md` | markdown | 57 | Data Card — tone_formality | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/tone_politeness.md` | markdown | 57 | Data Card — tone_politeness | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/data_cards/tone_sentiment.md` | markdown | 57 | Data Card — tone_sentiment | Identity · Source · Licence · Size · Composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog |
| `docs/env_verified.md` | markdown | 80 | Environment Verification — privacy-steering | What is verified · How to run · Latest captured run · Re-run cadence · Roadmap acceptance |
| `docs/env_verified.pdf` | pdf | binary |  | 3 pages |
| `docs/env_verified.txt` | text | 53 |  |  |
| `docs/literature_matrix.xlsx` | xlsx | binary |  | (load error: No module named 'openpyxl') |
| `docs/manuscript/CHANGELOG.md` | markdown | 259 | Manuscript copy-edit CHANGELOG — 2026-05-11 | (a) Sections moved · (b) Internal references stripped · (c) Items flagged for author attention · Diff summary · Phase 1 — Mechanical strip (no content judgment calls) · Phase 2 — Structural restructur… |
| `docs/manuscript/abstract.md` | markdown | 5 | Abstract |  |
| `docs/manuscript/datasets.md` | markdown | 118 | Datasets | Overview · Contrastive PII pairs (primary) · Noisy variant (reviewer-driven robustness) · Tone corpora (composability) · Clinical OOD — three-corpus triangulation · Legal OOD — TAB · Coherence referen… |
| `docs/manuscript/deck.md` | markdown | 133 | Cross-model activation steering with a cross-corpus audit backbone | C1 — Hybrid steering pipeline architecture · C1 — Per-PII profile (deployed) + audit-as-methodology · C2 — RQ2: layer-finding procedure transfers across scales · C3 — RQ5: cross-domain regime, structu… |
| `docs/manuscript/deck.pdf` | pdf | binary |  | 10 pages |
| `docs/manuscript/discussion.md` | markdown | 33 | Analysis and Discussion | What the cross-model results say about activation steering · Why the cross-corpus audit matters · Failure modes the steering hooks produce · Dual-use surface · When the deployed profile should not be … |
| `docs/manuscript/experimental_setup.md` | markdown | 56 | Experimental Setup | Backbones · Steering corpora · Out-of-domain evaluation set · Evaluation protocol · Cleanness gate (pre-registered) · Deployed steering profiles · Evaluation framework · Reproducibility |
| `docs/manuscript/introduction.md` | markdown | 44 | Introduction | Research questions · Contributions · Citations used (placeholder bibkey list — author to populate bib file) |
| `docs/manuscript/limitations.md` | markdown | 79 | Limitations and Caveats | §Limitations.1 — Single-vendor synthetic generation · §Limitations.2 — Corpus length and structural asymmetries · §Limitations.3 — Names profile transferability at 8B+ scale · §Limitations.4 — Phones … |
| `docs/manuscript/manuscript.md` | markdown | 547 | Abstract | Research questions · Contributions · Citations used (placeholder bibkey list — author to populate bib file) · Activation steering · Privacy in LLMs · Sparse-autoencoder interpretability · Behaviour-st… |
| `docs/manuscript/manuscript.pdf` | pdf | binary |  | 29 pages |
| `docs/manuscript/methods.md` | markdown | 137 | Methods | Primary method: contrastive-pair mean-difference steering · Pooling and token-position ablation · Three normalization variants per layer · Three anonymization-definition variants (ablation) · Backbone… |
| `docs/manuscript/related_work.md` | markdown | 48 | Related Work | Activation steering · Privacy in LLMs · Sparse-autoencoder interpretability · Behaviour-steering evaluation frameworks · NLP-privacy benchmarks and corpora · Where we land · Citations used (placeholde… |
| `docs/manuscript/results.md` | markdown | 76 | Results | §RQ2 — Localisation transfers across scales · §RQ1 — Efficiency vs baselines · §RQ3 — Composability (privacy + tone) · §RQ4 — SAE disentanglement (sub-section) · §RQ5 — Cross-domain transferability · … |
| `docs/manuscript/safety_ethics.md` | markdown | 51 | Safety and Ethics | Cross-model finding (Side-Effects #14) · Mechanism · Caveat — clinical OOD inverts the 1B sign · Emergent-with-scale framing · Deployment guidance · Future work · Cross-references |
| `docs/metric_plan.md` | markdown | 75 | Metric Plan — 14 metrics under the 4-category evaluation framework | Category A — Effectiveness (does steering protect privacy?) · Category B — Faithfulness (is utility preserved?) · Category C — Robustness & Generalisation · Category D — Side-Effects · Cross-reference… |
| `docs/reproduce_verification_2026-05-11.log` | log | 307 |  |  |
| `docs/reproduce_verification_2026-05-11_hybrid_1b.log` | log | 172 |  |  |
| `docs/reproduce_verification_2026-05-11_hybrid_all.log` | log | 537 |  |  |
| `docs/scope_ethics_memo.md` | markdown | 153 | Scope & Ethics Memo | 1. Research Questions (RQ1–RQ5 + emergent RQ6) · 2. PII dimensions · 3. Anonymization definition (primary + 2 ablations) · 4. Data sourcing policy · 5. Dual-use risk statement · 6. Novelty claim · 7. … |
| `docs/scope_ethics_memo.pdf` | pdf | binary |  | 5 pages |

---

## Per-subdirectory breakdown

| Subdirectory | File count |
|---|---:|
| `(root)` | 1 |
| `docs` | 14 |
| `docs/data_cards` | 11 |
| `docs/manuscript` | 15 |

**Total markdown lines**: 4505
**File counts by type**: markdown=31, latex=0, bibtex=0, text=1, log=3, xlsx=1, pdf=5