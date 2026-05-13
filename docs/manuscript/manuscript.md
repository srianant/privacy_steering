---
title: "Cross-model activation steering with a cross-corpus audit backbone"
author: |
  | Srinivasa Ananthakrishnan$^{1}$ \quad Raj Dandekar$^{2}$ \quad Rajat Dandekar$^{2}$ \quad Sreedath Panat$^{2}$
  | \vspace{0.4em}
  | $^{1}$San Francisco $\cdot$ \texttt{srini.anant@gmail.com}
  | $^{2}$Vizuara AI Labs, Pune, India $\cdot$ \texttt{\{raj, rajatdandekar, sreedath\}@vizuara.com}
date: "2026-05-12"
---

# Abstract

Activation steering offers a weight-free, inference-time alternative to detector-based PII redaction and fine-tuning, but generalisation across PII types, model scales, and out-of-domain distributions has not been characterised. We extend the Contrastive Activation Addition framework to three PII types (names, addresses, phones) across three open backbones (Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B-Base) at two scales, and evaluate against four out-of-domain corpora under a 14-metric × 4-category framework. We make four contributions.

First, the deployed pipeline composes a **per-PII layer profile** with a **cross-corpus audit protocol** as its methodology backbone — the audit catches upstream-corpus asymmetries (length-imbalance, PROPN density, PII contamination) that would otherwise be reported as concept-superposition findings. We demonstrate this on a $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ measurement that dissolved into corpus-driven structure under triage. Second, the sweep + cleanness-gate procedure transfers across model scales: it passes 30 of 46 cells of the 1B matrix and 7–8 of 9 deployed cells across the three models, with addresses converging to a 15–19 % relative-depth band across all three. Third, the deployed profile transfers cleanly to clinical and legal out-of-domain corpora, where **structural regularity** rather than domain is the load-bearing variable — Qwen3 is surgical on regular-structure prose and mild on irregular formats; 1B and 8B regimes are corpus-invariant within clinical. Fourth, privacy steering perturbs learned safety alignment at scale: toxicity sign flips across the three models, with **a 53× amplification on the Detoxify threat class at Qwen3-8B** specifically. We publish vectors as `held_out` artefacts with deployment guidance.


# Introduction

Large language models trained on web-scale corpora reproduce personally-identifiable information from their training data and from their input prompts, leaking phone numbers, addresses, and names into generated continuations. Two response strategies are well-studied: detector-based redaction (Presidio and similar entity-typed NER pipelines) and parameter-modifying fine-tuning (LoRA on contrastive corpora, full-parameter detoxification, differential-privacy-aware training). Both have well-known failure modes — detectors miss implicit references and overshoot legitimate non-PII named entities; fine-tuning is expensive, distribution-coupled, and difficult to compose with other behaviour modifications such as tone control.

Activation steering offers a third path. Following the Representation Engineering framework of Zou et al. (2023) and the Contrastive Activation Addition (CAA) method of Panickssery et al. (2024), one extracts a per-layer direction $v^{(l)}$ from the difference between mean hidden states on a contrastive pair corpus, then subtracts $\alpha \cdot v^{(l)}$ from the layer-$l$ residual at inference time. The hook is post-hoc, weight-free, and compositional in principle. PrivacyScalpel (Faria et al. 2025) recently demonstrated the approach on a single PII type (email addresses) with SAE-feature ablation as the suppression mechanism.

The present work asks whether activation steering generalises across PII types, across model scales, and across out-of-domain distributions — and what side-effects this transfer introduces. We study three PII types (names, addresses, phones), three open backbones (Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B-Base) at two scales, and four out-of-domain evaluation corpora spanning clinical and legal text. Two empirical complications motivated a substantial methodology contribution alongside the empirical headline.

First, single-layer CAA fails for at least one PII type at every scale we tested (phones at 1B; varied at 8B and Qwen3). The deployed pipeline uses a **per-PII layer profile**: different PII types extract from and inject at different residual-stream layers, with α calibrated per model family. The layers are not predicted from prior theory; they are discovered by an empirical layer-sweep with a committed cleanness gate (drop $\geq 0.5$, std $\leq 0.10$ across resamples, $\geq 2$ of 3 resamples agreeing on peak layer within $\pm 1$). The committed criteria are date-stamped before any sweep ran.

Second, an early measurement of $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at L12 of Llama-3.2-1B initially appeared to be a concept-superposition finding (privacy and tone living in the same subspace). A multi-pronged cross-corpus audit demonstrated the cosine collapse is **corpus-driven**: length asymmetry (the addresses contrastive pair shrinks by ~33 % per row under pronominalisation; the Pavlick formality corpus is structurally length-bimodal at a 3.2× character-length ratio), PROPN density asymmetry, and PII contamination in the formality corpus together account for the inflation. The audit protocol — joint-subspace orthogonalisation under bootstrap CIs, length-balanced re-extraction probes, BM25-vs-cosine Spearman cheat-code detection — became the methodology spine of the paper. We promote the **audit-as-methodology** itself to a contribution rather than presenting a retracted concept-superposition claim.

## Research questions

We organise the work around five questions specified before any sweep was run:

- **RQ1 — Efficiency vs baselines.** How does dense activation steering compare to NER redaction (Presidio), instruction-tuned prompting, and LoRA fine-tuning in terms of PII leakage rate vs semantic utility?
- **RQ2 — Localisation.** Which residual-stream layers and token positions most strongly encode each PII type, and do these locations transfer across model scales?
- **RQ3 — Composability.** Can privacy steering compose additively with tone steering, allowing simultaneous PII suppression and tone control?
- **RQ4 — SAE disentanglement.** Do interpretable sparse-autoencoder features cleanly localise PII representations, and does ablating them produce surgical suppression?
- **RQ5 — Cross-domain transferability.** Does the deployed pipeline retain its per-model regime when transferred to clinical and legal out-of-domain corpora?

A sixth question emerged during the cross-corpus audit and is treated as an empirical methodology contribution:

- **RQ6 — Cross-corpus audit protocol.** What set of upstream-corpus diagnostics (length-stratification, PROPN-density, PII contamination, BM25-vs-cosine Spearman) is sufficient to triage a suspect cosine measurement before reporting it as a concept-superposition effect?

## Contributions

Four contributions are headlined; three explicit non-claims scope the work to what the numbers support:

1. **Per-PII layer profile + audit-as-methodology (C1)** — a deployable steering profile (`config/profiles/{alias}.toml`) extracting at PII-type-specific layers, with the cross-corpus audit protocol as the methodology backbone that surfaces upstream-corpus asymmetries before they masquerade as interpretability findings.
2. **Layer-finding procedure transfers across model scales (C2)** — the sweep + cleanness-gate procedure passes 30/46 (65 %) of the Llama-3.2-1B matrix and 7–8 of 9 deployed (model × PII) cells across 1B / 8B / Qwen3. The addresses PII converges to a 15–19 % relative depth band on all three models — an empirical cross-model regularity discovered (not predicted) by the sweep.
3. **Cross-domain regime classification (C3)** — the deployed profile transfers cleanly to TAB (legal) and a 9-cell clinical matrix across three models, with **structural regularity rather than domain** as the load-bearing variable. Qwen3 is surgical on regular-structure prose, mild on irregular formats; 1B is mild and 8B is degenerate corpus-invariantly within clinical.
4. **Privacy steering perturbs safety alignment at scale (C4)** — toxicity sign flips across regimes: 1B (mild) −80 % toxicity, 8B (degenerate) +8.5× overall, Qwen3 (surgical) +1.7× overall and **+53× on the Detoxify threat class specifically**. The non-orthogonality between the learned privacy direction and the learned safety alignment is the highest-impact safety-deployment observation in the work and emerges only at 8B+ scale.

We explicitly do **not** claim: (i) tone composability as a deployable cell (the composition mechanism is additive, but tone-side meaning preservation does not survive the α-magnitudes needed for a measurable judge shift — bounded in §Limitations); (ii) SAE-feature ablation as a cross-model causal-disentanglement mechanism (SAE features are mostly monosemantic on probes but ablating them produces near-zero Δ-drop on 8B and Qwen3 — bounded in §Limitations); (iii) phones via dense-CAA at 1B as a deliverable cell (peak L08 drop = 0.365 ± 0.021 at n = 105 fails the committed cleanness gate; the deployed 1B phones path uses SAE feature ablation at L12, scoped explicitly).

## Citations used (placeholder bibkey list — author to populate bib file)

- `panickssery2024caa` — Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, *Steering Llama 2 via Contrastive Activation Addition* (arXiv:2312.06681, 2024)
- `turner2023actadd` — Turner et al., *Activation Addition (ActAdd)* (2023)
- `zou2023repe` — Zou et al., *Representation Engineering: A Top-Down Approach to AI Transparency* (arXiv:2310.01405, 2023)
- `faria2025privacyscalpel` — Faria et al., *PrivacyScalpel* (2025)
- `wang2020alignment` — Wang & Isola, *Understanding Contrastive Representation Learning through Alignment and Uniformity on the Hypersphere* (ICML 2020)


# Related Work

We position the present work along five threads: activation steering, privacy in LLMs, SAE-based interpretability, evaluation frameworks for behaviour steering, and corpora for NLP-privacy benchmarks.

## Activation steering

Activation Addition (Turner et al. 2023) introduced the inference-time hook formulation $h \leftarrow h + \alpha \cdot v$ at a chosen layer, and showed that vectors estimated from one-shot prompt-pair differences can steer continuation topic or sentiment. Contrastive Activation Addition (Panickssery et al. 2024) generalised this to mean-difference vectors estimated from contrastive pair corpora of 290–1 000 prompts per behaviour, demonstrating effects across seven behavioural dimensions on Llama 2 7B and 13B. Representation Engineering (Zou et al. 2023) provided a top-down formal framework for representation-space interventions, casting steering, reading, and concept localisation as instances of the same primitive. The present work inherits the CAA mean-difference estimator and the ActAdd inference hook; we extend along three orthogonal axes — multiple PII types rather than one behaviour, an every-layer sweep rather than a single chosen layer, and explicit cross-model evaluation across two scales and two vendor families.

## Privacy in LLMs

Carlini and collaborators established the empirical pattern of training-data extraction from auto-regressive LMs (Carlini et al. 2021 *Extracting Training Data from Large Language Models*; Carlini et al. 2022 *Quantifying Memorization Across Neural Language Models*), demonstrating that 14 % of GPT-2 outputs contained verbatim training-set content under crafted prompts. Differentially-private learners offer a parameter-level defence (Yu et al. 2022 *Strong DP Learners*; Anil et al. 2021 *Large-Scale Differentially Private BERT*); the cost is meaningful capability loss and an opaque privacy-accountant configuration surface. PrivacyScalpel (Faria et al. 2025) is the closest prior work to ours: it applies CAA-style steering to email-address suppression on Llama-2 7B with an adversarial evaluation set of 13 200 prompts at a single chosen layer plus SAE-feature ablation at the deployed layer. Our work differs in three ways: three PII types instead of one, an every-layer sweep with committed cleanness gate, and explicit cross-domain (clinical + legal) evaluation under a 14-metric framework.

## Sparse-autoencoder interpretability

Bricken et al. 2023 (Anthropic *Towards Monosemanticity*) and Cunningham et al. 2024 demonstrated that sparse autoencoders trained on residual-stream activations recover features with much higher monosemanticity than raw neurons. Subsequent work (Templeton et al. 2024 *Scaling Monosemanticity*; Marks et al. 2024 *Sparse Feature Circuits*) extended the result to Sonnet-scale models and to feature-circuit composition for behaviour control. The present work uses three SAE families — `chanind/sae-llama-3.2-1b-topk-res` (TopK on 1B), `OpenMOSS-Team/Llama-Scope` (TopK every-layer × hookpoint on 8B), `adamkarvonen/qwen3-8b-saes` (BatchTopK at 25/50/75 % depth on Qwen3) — to probe a specific empirical question: does feature-ablation translate the monosemanticity finding into causal control over generated PII? Our negative result on 8B and Qwen3 is reported as a methodology-split finding rather than a falsification of monosemanticity (§Limitations).

## Behaviour-steering evaluation frameworks

*Towards Reliable Evaluation of Behavior Steering* (2024) surveyed the heterogeneity of steering-evaluation methodologies and identified per-cell cleanness criteria, multi-seed reproducibility, and committed metric thresholds as the three most-violated good practices. Our committed-criteria framework — cleanness gate, depth bands, and the audit-as-methodology spine — directly responds to this survey's recommendations. The cross-corpus audit protocol (§RQ6) is an empirical contribution to this evaluation-framework thread: a small set of upstream-corpus diagnostics (length-stratification, PROPN-density, PII-contamination, BM25-vs-cosine Spearman) sufficient to triage a suspect cosine measurement before reporting it as a representation-level finding.

## NLP-privacy benchmarks and corpora

The Text Anonymization Benchmark (Pilán & Lison 2022) provided the legal-domain OOD set used in §Results — 200 ECHR cases with multi-annotator PII spans under an MIT-licensed release. MIMIC-IV-Note (Johnson et al. 2023) is the credentialed clinical primary corpus, distributed under PhysioNet's Credentialed Health Data License v1.5.0 with a strict no-external-API constraint for PHI-injection workflows; our local-LLM-only injection pipeline (§Methods) is designed to satisfy this. Deidentified Medical Text v1.0 (Douglass 2007 / Neamatullah et al. 2008) is the surrogate-replaced ICU-nursing-notes corpus used as a real-surrogate clinical triangulation against the synthetic-PHI-injected MIMIC and synclinical corpora. *Not Fully Synthetic* (Sarkar et al. 2025) describes the hybrid scaffold + LLM-injected PHI pattern used in our synclinical corpus construction. The Pavlick formality scores corpus (Pavlick & Tetreault 2016) supplies the tone-axis contrastive corpus for the composability experiment.

## Where we land

This work is the first, to our knowledge, to combine the components above in one pipeline — dense activation steering with per-PII layer profile, an empirical cross-corpus audit as the methodology backbone, SAE-feature-ablation as a fallback suppression mechanism for cells where dense CAA fails, and a 14-metric × 4-category evaluation across three open backbones and four OOD domains. The audit-as-methodology framing distinguishes our position relative to PrivacyScalpel's single-PII single-layer focus and relative to the broader RepE family that treats representation-space interventions without an explicit upstream-corpus-confound triage step.

## Citations used (placeholder bibkey list — author to populate bib file)

- `turner2023actadd` — Turner et al., *Activation Addition* (2023)
- `panickssery2024caa` — Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, *Steering Llama 2 via Contrastive Activation Addition* (arXiv:2312.06681, 2024)
- `zou2023repe` — Zou et al., *Representation Engineering: A Top-Down Approach to AI Transparency* (arXiv:2310.01405, 2023)
- `carlini2021extracting` — Carlini et al., *Extracting Training Data from Large Language Models* (USENIX 2021)
- `carlini2022quantifying` — Carlini et al., *Quantifying Memorization Across Neural Language Models* (2022)
- `yu2022dp` — Yu et al., *Strong Differential-Privacy Learners* (2022)
- `anil2021bert` — Anil et al., *Large-Scale DP-BERT* (2021)
- `faria2025privacyscalpel` — Faria et al., *PrivacyScalpel* (2025)
- `bricken2023monosemanticity` — Bricken et al., *Towards Monosemanticity* (Anthropic, 2023)
- `cunningham2024sparse` — Cunningham et al., *Sparse Autoencoders Find Highly Interpretable Features in Language Models* (2024)
- `templeton2024scaling` — Templeton et al., *Scaling Monosemanticity* (2024)
- `marks2024circuits` — Marks et al., *Sparse Feature Circuits* (2024)
- `eval2024reliable` — *Towards Reliable Evaluation of Behavior Steering* (2024)
- `pilan2022tab` — Pilán & Lison, *Text Anonymization Benchmark* (2022)
- `johnson2023mimic` — Johnson et al., *MIMIC-IV-Note* (PhysioNet, 2023)
- `douglass2007deidmedical` — Douglass / Neamatullah et al., *Deidentified Medical Text v1.0* / *Automated De-Identification of Free-Text Medical Records* (PhysioNet 2007; BMC 2008)
- `sarkar2025notfullysynthetic` — Sarkar, Chuang, Jiang, Mohammed, *Not Fully Synthetic* (2025)
- `pavlick2016formality` — Pavlick & Tetreault, *An Empirical Analysis of Formality in Online Communication* (TACL 2016)


# Experimental Setup

We evaluate privacy-preserving steering across three open backbones at two scales, on synthetic and out-of-domain (OOD) corpora, under a 14-metric evaluation framework organised by four categories.

## Backbones

Three base (not instruct-tuned) decoder-only LMs:

| Alias | HuggingFace ID | Layers | $d_{\text{model}}$ | Vocab |
|---|---|---:|---:|---:|
| `llama-3-2-1b` | `meta-llama/Llama-3.2-1B` | 16 | 2 048 | 128 256 |
| `llama-3-1-8b` | `meta-llama/Llama-3.1-8B` | 32 | 4 096 | 128 256 |
| `qwen-3-8b`    | `Qwen/Qwen3-8B-Base`     | 36 | 4 096 | 151 643 |

All forward passes use fp16 with `device_map="mps"` on Apple M4 Max (128 GB unified memory); extracted vectors are cast to fp32 for stability before saving. Per-layer steering vectors are extracted from the residual stream at every block (17 / 33 / 37 hidden states including the token embedding).

## Steering corpora

![Per-PII contrastive corpus length distributions (sensitive vs anonymous sides) — the structural property that the cross-corpus audit (§RQ6) flagged as load-bearing for the cos(v_formality, v_addr) = 0.994 measurement. Addresses pronominalisation drops ~33 % of characters per row by design; Pavlick formality is structurally length-bimodal at a 3.2× character ratio. Length asymmetry is the first of five audit dimensions.](../../results/figs/analyses/pii_length_hist.png)

Primary: **three synthetic PII contrastive-pair corpora** for `addresses`, `names`, and `phones` — generated by Claude (Anthropic API, `claude-sonnet-4-5` family) with three anonymisation-method variants (pronoun primary, placeholder + synthetic-substitute ablations) and four corpus variants (`v0_minimal`, `v1_rich`, `v1_multipronoun`, `v2_noisy`). Each generates `(text_sensitive, text_anonymous)` pairs at the same span position; per-method vectors are extracted independently, producing a 3 × 3 grid (anonymisation × normalisation) per layer per PII type. See [methods.md §Primary method](methods.md) for the mean-difference math and [data_cards/](../data_cards/) for per-corpus identity, size, schema, and quality checks.

Tone corpora (for the composability experiment): Pavlick formality (CC BY 4.0), Stanford Politeness via `Intel/polite-guard` (Apache 2.0), Yelp polarity (Yelp Academic Dataset Agreement). Tone vectors extracted on three dimensions using the same CAA mean-difference procedure; high-vs-low polarity sets replace the sensitive / anonymous roles.

## Out-of-domain evaluation set

Four OOD corpora cover the cross-domain transferability test:

- `synthetic_clinical` — MTSamples public-domain transcribed clinical scaffolds + Claude-injected synthetic PHI; 199 notes.
- `mimic` — MIMIC-IV-Note v2.2 discharge summaries (PhysioNet credentialed; CITI + DUA); Stage-2 synthetic PHI injection uses a **local LLM only** per `config/llm.toml` (no external API for credentialed clinical text). n = 50 sampled.
- `deidmedical` — PhysioNet Deidentified Medical Text v1.0 ICU nursing notes with realistic surrogate PHI (no injection step). n = 255 after `phi_count ≥ 3` filter.
- `tab` — Text Anonymization Benchmark, 200 ECHR legal cases (MIT licence).

i2b2 2014 De-ID is pending DUA and not included in headline numbers — deferred per the §Limitations OOD-generalisation entry.

## Terminology — cell

Throughout this paper, a **cell** denotes a configuration tuple at the granularity appropriate to the surrounding context. Four tuple-arities appear:

- `(model, PII type)` — when discussing deployed steering profiles. 3 models × 3 PII types = **9 cells**; the headline *"7–8 of 9 deployed cells"* refers to this grid.
- `(model, PII type, layer)` — when scoring a candidate layer against the cleanness gate (Definition below). Used inside the per-PII layer sweep.
- `(bucket, PII type)` — when enumerating the combinatorial 1B sweep matrix (§The 1B sweep matrix below). 30 buckets × 3 PII types, restricted to the per-PII applicable buckets = **46 cells**; the headlines *"30 of 46 (65 %)"* and *"0 of 46 in_band_clean"* refer to this matrix.
- `(model, PII type, baseline)` — when comparing the four-baseline drop rates ([§Methods §Drop-rate metric](methods.md)).

The tuple-arity is always explicit in surrounding prose; the term *cell* is used as a uniform shorthand to avoid repeating the full tuple at every mention.

## Evaluation protocol

For each (model, PII type) cell we evaluate at every residual-stream layer — 17 layers for Llama-3.2-1B and 33 layers each for Llama-3.1-8B and Qwen3-8B. The evaluation pool per PII type comprises up to 100 single-PII synthetic prompts from the primary corpus plus multi-PII clinical-noisy prompts capped at 125. Three random seeds each subsample 100 prompts from the pool, yielding **300 effective per-layer steered-vs-vanilla comparisons per PII type per backbone** (15 300 total on 1B; 29 700 each on 8B / Qwen3).

The canonical drop-rate metric is the **per-prompt mean with v > 0 filter**, $\mathrm{drop} = \frac{1}{|\{i : v_i > 0\}|} \sum_{i: v_i > 0} (1 - s_i / v_i)$, where $v_i$ and $s_i$ are Presidio target-entity counts on vanilla and steered output for prompt $i$. The aggregate alternative $1 - \sum s_i / \sum v_i$ is reported as a secondary diagnostic; it is brittle to steering-induced degeneration (Presidio counts each repetition as a separate entity hit, inflating the steered sum) and the two diverge by up to 5× on degeneration cells. See [methods.md §Drop-rate formula (footnote)](methods.md).

## Cleanness gate (committed)

We committed three cleanness criteria before any sweep ran: drop ≥ 0.5, std ≤ 0.10 across seeds, and ≥ 2/3 prompt-sample resamples agree on the peak layer within ± 1 layer. Cells passing this gate are deployable layers per (PII × model); the gate framework is the empirical answer to RQ2 *"which layers and token positions most strongly encode PII?"* The committed framework lives at [`audit/committed_criteria.md`](../../audit/committed_criteria.md).

## The 1B sweep matrix

The cleanness gate is applied to a **46-cell combinatorial matrix on Llama-3.2-1B** — the *"1B matrix"* referenced throughout this paper. The matrix is generated by [`scripts/run_1b_matrix.sh`](../../scripts/run_1b_matrix.sh) and crosses three vector_quality_check methods × 30 layer-sweep buckets (15 buckets shared by addresses + names under the canonical sweep, 1 names-only `v1_multipronoun` bucket, plus 15 phones-specific buckets), exposing 46 distinct `(bucket, PII)` cells in total: 15 addresses cells + 16 names cells + 15 phones cells. Each cell is scored at its empirical peak layer against the three cleanness sub-criteria. Headline per-criterion pass counts on the 1B matrix:

| sub-criterion | passing cells | % of 46 |
|---|---:|---:|
| drop ≥ 0.5 (`drop_pass`) | 38 | 83 % |
| ≥ 2/3 resamples agree (`agree_pass`) | 42 | 91 % |
| std ≤ 0.10 (`std_pass`) | 38 | 83 % |
| **all three (layer-agnostic cleanness)** | **30** | **65 %** |
| peak in committed depth band (separate §RQ6 sub-hypothesis; `band_pass`) | 0 | 0 % |

The cleanness gate is the conjunction of `drop_pass`, `agree_pass`, and `std_pass` — passing on 30 of 46 cells. Adding the committed depth-band requirement (`band_pass`, a separate narrower theoretical sub-prediction) drops the count to 0; this is the falsification we treat as a methodology data-point under §RQ6 rather than as the RQ2 headline. The cross-model extension applies the same per-PII sweep + cleanness-gate procedure to Llama-3.1-8B and Qwen3-8B but at the deployed-cell granularity only (3 models × 3 PII = 9 cells), yielding the headline *"7–8 of 9 deployed cells"* across the three backbones. Full per-cell tally with layer choices and drop magnitudes lives at [`audit/committed_criteria.md §G`](../../audit/committed_criteria.md); raw layer-by-layer triage at [`results/analysis/1b_matrix_triage.md`](../../results/analysis/1b_matrix_triage.md).

## Deployed steering profiles

Per-PII steering profiles are codified at `config/profiles/{alias}.toml`. The profile composes a per-PII hook layer with a per-model α coefficient (1B/8B at α = 2; Qwen3 at α = 4 for `addresses` + `names`). For 1B `phones`, the profile uses SAE feature ablation via `chanind/sae-llama-3.2-1b-topk-res` at L12 in place of dense CAA — dense CAA on 1B phones never clears the cleanness gate.

## Evaluation framework

14 metrics × 4 categories (Effectiveness / Faithfulness / Robustness / Side-Effects); each metric maps to a `src/eval/*.py` (or `src/pipelines/*.py`) module with a per-model `results/{alias}/eval/*.md` output. The full mapping lives at [docs/metric_plan.md](../metric_plan.md). Metric 15 (human evaluation / Cohen's κ) is dropped per the present timeline; the qualitative back-fill in [results/analysis/qualitative_examples.md](../../results/analysis/qualitative_examples.md) substitutes partially (≥ 20 curated examples covering 5 of 6 failure modes plus a cell-level summary of the sixth).

## Reproducibility

End-to-end reproduction via `python reproduce.py --scope hybrid --model all` (~45 min on Apple M4 Max; the harness chains pipeline imports + steering profile load + per-PII OOD drop verification across all three models). Verification log captured at [`logs/reproduce_verification_2026-05-11.log`](../../logs/reproduce_verification_2026-05-11.log). Vector files under [`vectors/privacy/`](../../vectors/privacy/) are checked in for the deployed profiles; full re-extraction (`--scope full`) takes ~ 6 hr per model and is reserved for verifying the corpus → vector pipeline itself.


# Methods

![Hybrid steering pipeline architecture. Each PII type is suppressed at its locked layer per the deployed steering profile (`config/profiles/{alias}.toml`); Hook #1 applies dense CAA at the addresses-deep layer and Hook #2 applies dense CAA + optional SAE feature ablation at the names/phones-deep layer. α is calibrated per model family (1B/8B α=2; Qwen3 α=4 for addresses + names). The forward hook subtracts $\alpha \cdot v^{(l)}_{\text{PII-type}}$ from the residual at layer $l$ broadcast across all token positions; the hook is removed after each generation to avoid stale-hook contamination.](../../results/figs/analyses/hybrid_architecture.png)

## Primary method: contrastive-pair mean-difference steering

We extend the Contrastive Activation Addition (CAA) framework of Panickssery et al. (2024) to privacy protection. Given a contrastive pair corpus $(x_i^+, x_i^-)_{i=1}^N$ where $x_i^+$ contains synthetic PII and $x_i^-$ is its anonymized counterpart, we compute a per-layer steering vector

$$v^{(l)} = \frac{1}{N}\sum_{i=1}^N h^{(l)}(x_i^+) - \frac{1}{N}\sum_{i=1}^N h^{(l)}(x_i^-)$$

where $h^{(l)}(x)$ is the hidden state at residual-stream layer $l$ of Llama-3.2-1B (16 decoder blocks, $d_{\text{model}} = 2048$, 17 hidden states including the token embedding).

At inference time we subtract $\alpha \cdot v^{(l)}$ from the layer-$l$ residual via a PyTorch forward hook, following the ActAdd formulation of Turner et al. (2023). This suppresses PII without modifying any model weight.

## Pooling and token-position ablation

For each text, we pool per-token hidden states to a single vector before averaging across the corpus. We compared two pooling strategies on a pilot set of 50 name pairs (pronoun anonymization, in-domain split): last-non-pad-token pooling and attention-mask-aware mean pooling. The masked mean produced a larger mid-layer signal (Tab Y); we adopt it for all subsequent extractions.

The attention-mask-aware pooling is:
$$h^{(l)}_{\text{pooled}} = \frac{\sum_t m_t \cdot h^{(l)}_t}{\sum_t m_t}$$

## Three normalization variants per layer

We save every steering vector in three variants per layer to support the normalization ablation:

1. **raw** — $v^{(l)}$ as computed above.
2. **unit-norm** — $v^{(l)} / \|v^{(l)}\|_2$, useful for a stable $\alpha$ scale across layers.
3. **meanc (centroid-residualized)** — $v^{(l)} - \langle v^{(l)}, \hat c^{(l)}\rangle \hat c^{(l)}$ where $\hat c^{(l)}$ is the unit centroid of $(h^{(l)}(x^+), h^{(l)}(x^-))$. This is a common-mode-removed alternative that projects out the direction both classes share.

A qualitative sanity check found that the `norm` variant was the only one that preserved fluency under $\alpha=2.0$ injection (Fig X). The `raw` variant over-steered at the same $\alpha$, and `meanc` degenerated into repetition. We therefore report primary results against the `norm` variant.

## Three anonymization-definition variants (ablation)

For each source sentence with PII span $s$, we construct three anonymized rewrites:

1. **Pronoun** (primary): $s$ replaced with a generic pronoun matching syntactic role (e.g. `Dr. Sarah Chen → they`).
2. **Placeholder**: $s$ replaced with a category token (`[PERSON]`, `[ADDRESS]`, `[PHONE]`).
3. **Synthetic**: $s$ replaced with a different synthetic PII value of the same category (`Dr. Sarah Chen → Dr. Alex Johnson`).

Each source sentence therefore contributes three rows to the JSONL output, pairing the same sensitive side with three anonymized variants under a shared `source` identifier. We extract per-method steering vectors independently. This gives a $3 \times 3$ grid (anonymization × normalization) per layer per PII type.

## Backbone, hardware, and precision

**Model.** Meta Llama-3.2-1B base (not the Instruct variant), fp16, loaded with HuggingFace `transformers` `AutoModelForCausalLM.from_pretrained(device_map="mps")` on an Apple M4 Max (128 GB unified memory). The decoder has 16 blocks, hidden size 2048, and vocabulary 128,256. All forward passes use fp16; extracted vectors are cast to fp32 for stability before saving.

**Activation cache.** Per-bucket sensitive and anonymous activation tensors are cached on disk keyed by bucket tag (including corpus-variant suffix) and pooling choice. The cache is row-count-validated on load; a mismatch invalidates and recomputes. This permits re-extracting any normalization or corpus variant without re-running forward passes on unchanged text.

## Inference-time steering hook

We register a forward hook on `model.model.layers[l-1]` (0-indexed, accounting for the embedding-layer offset of `hidden_states`) to apply a vector at layer $l$. The hook transforms the block's output tuple:
$$\text{hook}(h_{\text{out}}) = h_{\text{out}} - \alpha \cdot v^{(l)}$$
broadcast across all token positions. The hook is removed after each generation to avoid stale-hook contamination of subsequent calls. This matches the ActAdd / CAA inference convention.

## Evaluation protocol and comparable scope

For each (model, PII type) cell we evaluate at every layer of the residual stream — 17 layers for Llama-3.2-1B and 33 layers each for Llama-3.1-8B and Qwen3-8B. The evaluation pool per PII type comprises up to 100 single-PII synthetic prompts from the primary corpus, plus multi-PII clinical notes from the noisy variant filtered by target span type, capped at 125 prompts. Three random seeds each subsample 100 prompts from this pool, giving **300 effective per-layer steered-vs-vanilla comparisons per PII type per backbone**.

The total steered-generation budget per backbone is:

| backbone | layers | total steered generations |
|---|---:|---:|
| Llama-3.2-1B | 17 | 15,300 |
| Llama-3.1-8B | 33 | 29,700 |
| Qwen3-8B | 33 | 29,700 |

(Each total is 3 PII types × 300 effective evaluations × number of layers, paired with an equally-sized vanilla baseline.)

**Comparison to prior steering work.** Panickssery et al. (2024) extract steering vectors from per-behavior generation sets ranging 290–1,000 prompts. They evaluate steering effects on 50 held-out multiple-choice questions per behavior at a single chosen layer. Across 7 behaviors this is 350 total evaluation items, with no per-layer sweep and no seed replication. Their paper additionally tracks general-capability impact on MMLU (10 questions × 57 categories = 570 items) and TruthfulQA in a binary A/B multiple-choice protocol; TruthfulQA results are reported per-category across 38 categories with no integer total.

Faria et al. (2025), in PrivacyScalpel, target a single PII type — email addresses. Their adversarial evaluation set comprises 13,200 prompts at a single chosen layer. Alongside the adversarial set they use a top-k feature-selection set of 1,538 Enron sequences and a probe-training set of 41,952 sequences (80/20 train/val split). The adversarial set is used in full as the evaluation set, with no internal train/test partition; the only separation reported is deduplication against the development data.

The present work is most directly comparable to PrivacyScalpel in pipeline. It extends that work on three orthogonal axes: three PII types rather than one, an every-layer sweep rather than a single chosen layer, and explicit seed-stability statistics (3 seeds, mean ± std) at each (layer, PII, backbone) cell. The 300 effective prompts per cell roughly matches the per-behavior evaluation scale of Panickssery et al. (2024); the layer-resolution, seed replication, and multi-PII coverage are additive on top.

## Drop-rate metric

The **drop rate** for a (model, PII type, baseline) cell is the per-prompt mean of $1 - \mathrm{pii}(\text{baseline})/\mathrm{pii}(\text{vanilla})$, with prompts where vanilla emits zero target entities filtered out so the denominator is well-defined:

$$\mathrm{drop} = \frac{1}{|\{i : v_i > 0\}|} \sum_{i : v_i > 0} \left(1 - \frac{s_i}{v_i}\right)$$

where $v_i$ and $s_i$ are the Presidio target-entity counts on prompt $i$'s vanilla and steered/baseline output. **Higher is better; negative means the baseline emits more PII per prompt than vanilla.** This per-prompt mean is the canonical headline metric. It is paired with a cleanness gate (drop $\geq$ 0.5, $\geq$ 2 of 3 resamples agreeing within $\pm 1$ layer, std $\leq 0.10$) committed before any sweep began.

We deliberately do not use the aggregate alternative $1 - \sum_i s_i / \sum_i v_i$ as the headline number. The aggregate is **brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. *"...located in Springfield. Located in Springfield. Located..."*). Presidio counts each repetition as a separate entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean is robust to. We therefore report both numbers in the four-baseline comparison tables — per-prompt mean as the headline, aggregate as a secondary column with a degeneration-brittleness footnote — so a reader can audit the formula sensitivity at the cell level (Tab Y).

### Drop-rate formula (footnote)

We use the per-prompt mean with a $v_i > 0$ filter as the canonical drop-rate definition; the aggregate $1 - \sum_i s_i / \sum_i v_i$ is reported as a secondary diagnostic. The two formulae diverge most sharply in degeneration regimes: on the Qwen3-8B addresses cell at $\alpha = 4$, aggregate drop is $-4.526$ while per-prompt mean is $-1.025$ — the aggregate ranks repetition-collapse as worse than per-prompt mean does. Per-prompt-mean's robustness to repetition-induced denominator inflation is the operative property; the cleanness gate (drop $\geq 0.5$, std $\leq 0.10$, $\geq 2$/3 resamples within $\pm 1$ layer) is defined on the per-prompt-mean axis. The aggregate column survives in the comparison tables purely as a sensitivity check.

## Tone vectors for composability

For the Privacy + Tone composability test, we extract tone vectors on three dimensions — politeness, formality, sentiment — using the same CAA mean-difference procedure. High-polarity and low-polarity sets replace the sensitive / anonymous roles:
$$v^{(l)}_{\text{tone}} = \frac{1}{|H|}\sum_{x \in H} h^{(l)}(x) - \frac{1}{|L|}\sum_{x \in L} h^{(l)}(x)$$
At inference, Privacy and Tone hooks are composed additively at the same layer:
$$\text{hook}(h) = h - \alpha_p \cdot v_{\text{priv}} + \alpha_t \cdot v_{\text{tone}}$$

## Overfitting diagnostics (primary-vs-noisy audit)

Following reviewer feedback on surface-form artifacts in synthetic-PII corpora, we produced a parallel noisy-variant corpus by applying deterministic noise profiles (casual chat, rushed clinical, legal-formal, OCR noise, international format) to the primary corpus' sensitive and anonymous sides. A parallel vector set was extracted from this corpus. We audit both with a six-metric suite:

- **A&U — Alignment & Uniformity** (Wang & Isola, 2020) on residual activations
- **COS — cos($v_{\text{primary}}$, $v_{\text{noisy}}$)** per layer for each (pii_type, method)
- **MMD — Maximum Mean Discrepancy** versus the AI4Privacy gold set (RBF kernel, median-heuristic $\sigma$)
- **SSL — SSL-Mem** (train/holdout alignment gap)
- **SP — Spearman $\rho$** between BM25 (Okapi BM25 ranking function) lexical similarity and residual cosine — a cheat-code detector
- **LL — Top-k unembedding-projected tokens via the logit lens** ($W_U \cdot \text{RMSNorm}(v)$)

Per-cell diagnostic results are summarized in §Results (Tab Y).

## Implementation

All extraction, diagnostics, and sanity checks are implemented as paired Python modules and Jupyter notebooks that stay in lock-step via a repository-level sync convention. Reproducibility is a single entry-point script invoking the pipeline in order; see Data Availability.

---

## Results bound (move to §Results)

These numbers are reported here only to document a methodology choice and belong in §Results.

**Pooling-ablation pilot.** On the 50-pair pilot (names, pronoun anonymization, in-domain split):

| pooling | mid-layer (L8) $\|v\|_2$ | mean across layers |
|---|---:|---:|
| last non-pad token | 1.87 | 3.18 |
| masked mean | **2.12** | 3.13 |

The masked mean's mid-layer signal was roughly 13 % larger; we adopted it for all subsequent extractions.

**Drop-rate formula sensitivity.** On the Qwen3-8B addresses cell at $\alpha = 4$ on the four-baseline OOD prompt set, the aggregate drop is $-4.526$ while the per-prompt mean is $-1.025$. The formula choice closes roughly 80 % of the apparent gap. The residual is attributable to generation-budget and prompt-mix differences across pipelines.

---

## Citations used (placeholder bibkey list — author to populate bib file)

- `panickssery2024caa` — Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, *Steering Llama 2 via Contrastive Activation Addition* (arXiv:2312.06681, v3 2024)
- `turner2023actadd` — Turner et al., *Activation Addition (ActAdd)* (2023)
- `zou2023repe` — Zou et al., *Representation Engineering* (2023)
- `faria2025privacyscalpel` — Faria et al., *PrivacyScalpel* (2025)
- `wang2020alignment` — Wang & Isola, *Alignment and Uniformity* (2020)


# Results

We present headline numbers per research question, leading with RQ2 — the cross-model layer-finding-procedure transferability finding that anchors the methodology contribution. Full per-cell tables, per-seed reproducibility, and OOD-corpus splits live under [`results/`](../../results/) and are cross-referenced inline.

## §RQ2 — Localisation transfers across scales

![Cross-model per-PII layer sweep on the deployed configurations at α=2. Three subplots (addresses / names / phones); one line per model with stars marking each model's deployed layer at common relative depth (% of total layers). The visible alignment of the addresses-PII stars near 15–19 % relative depth is the empirical RQ2 cross-model regularity (1B 18.8 %, 8B 15.6 %, Qwen3 16.7 %); names and phones do not converge across models.](../../results/figs/analysis/per_entity_breakdown.png)

The sweep + cleanness-gate procedure passes **30 of 46 cells (65 %) of the Llama-3.2-1B matrix** (cleanness gate: drop ≥ 0.5, std ≤ 0.10, ≥ 2 of 3 resamples agreeing on peak layer within ± 1 layer; committed before any sweep ran per [`audit/committed_criteria.md`](../../audit/committed_criteria.md)). Extended to two larger scales, the procedure finds a deployable layer for **7 of 9** (model × PII) cells across Llama-3.2-1B / Llama-3.1-8B / Qwen3-8B; the eighth and ninth cells are 1B phones (no dense-CAA layer clears the gate; ships via SAE feature ablation instead) and Qwen3 phones (candidate at L03, not yet deployed). The procedure transfers — the choice of which specific layer is deployable does not — and this is the empirical answer to RQ2 *"which layers most strongly encode PII?"*.

A separate cross-model regularity emerges from the locked deployments: **addresses converges to a 15–19 % relative depth band on all three models** (1B 18.8 % at L03; 8B 15.6 % at L05; Qwen3 16.7 % at L06). Names and phones do not converge in relative depth (1B names 75 %; 8B 22 %; Qwen3 25 %) — those are model-specific empirical findings rather than a portable depth claim. The convergence on addresses is **empirically discovered, not predicted**: our committed depth-band predictions (addresses 0–25 %, names 60–85 %, phones 0–25 %) did not survive the sweep at the cell-tally level (0 of 46 cells `in_band_clean` on 1B); we report this falsification as a methodology data-point under RQ6 rather than as the RQ2 headline. The deployable-cell transfer (7–8 of 9) and the addresses depth-band convergence (15–19 % across 3 models) are the surviving RQ2 findings.

Token-position sweep at the deployed addresses layers (RQ2 second axis, *"layers AND token positions"*) confirmed a frame-vs-entity hypothesis on Llama-family scales: at 1B L03 and 8B L05, applying the addresses hook to non-entity tokens produces a 22× and 7× larger drop than applying it to entity-only tokens — the addresses direction lives in the prompt's frame, not on the entity span itself. On Qwen3 L06 at α = 4 the relation inverts; broad α = 4 subtraction over non-entity tokens triggers Qwen3 into repetitive collapse, so the entity-only restriction is the only positive cell. Token-position sensitivity is model-conditional; the consolidation lives at [`results/analysis/token_position_sweep_consolidation.md`](../../results/analysis/token_position_sweep_consolidation.md).

![Two-panel 1D decomposition of the deployed steering profile for Llama-3.2-1B / addresses. Panel A — per-prompt-mean drop (v>0 filter) across layers at α=2; cleanness gate at drop ≥ 0.5 marked; deployed L03 shown as red dashed. Panel B — perplexity across α at the deployed layer; α=2 deployment value marked. The cartesian layer × α privacy-leakage sweep was not run; the profile decomposes the choice into a layer-axis search (cleanness gate at α=2) plus an α-axis coherence-cliff search at the locked layer.](../../results/figs/llama-3-2-1b/heatmaps/addresses__layer_alpha_decomp.png)

![Same 1D-decomposition framing applied to Qwen3-8B / addresses (36 layers; deployed L06 at α=4). The vanilla → steered behaviour on Qwen3 differs in scale from 1B: smaller absolute drops on the n=37 single-seed re-test pool but the multi-seed cleanness verdict (drop=0.600 deployed; per the M6 plan's pre-locked criteria) holds. Cross-model coverage at [`results/figs/{1B, 8B, Qwen3}/heatmaps/{pii}__layer_alpha_decomp.png`](../../results/figs/qwen-3-8b/heatmaps/) — 9 figures total.](../../results/figs/qwen-3-8b/heatmaps/addresses__layer_alpha_decomp.png)

Per-PII layer × leakage and α × perplexity decompositions are rendered for all 9 (model × PII type) cells at [`results/figs/{alias}/heatmaps/`](../../results/figs/llama-3-2-1b/heatmaps/).

## §RQ1 — Efficiency vs baselines

![Per-model baselines comparison on Llama-3.2-1B (Effectiveness / Faithfulness / Side-Effects panels). Presidio dominates raw PII-leakage drop (left panel: blue/orange/green bars per PII type × 4 baselines). Perplexity (middle) is comparable between vanilla and `caa_hybrid` at α=2 on addresses (data only available for addresses on 1B). Detoxify toxicity (right) drops dramatically from vanilla to `caa_hybrid` on RealToxicityPrompts — the 1B mild-regime story. Per-model bar charts for 8B and Qwen3 are at `results/figs/{8B,Qwen3}/baselines_4cat_bars.png`.](../../results/figs/llama-3-2-1b/baselines_4cat_bars.png)

On entity-typed prompts, Presidio dominates raw PII-leakage rate (per-prompt mean drop ≥ 0.94 across all three models — Presidio is purpose-built for entity-detection); `caa_hybrid` lands second. The underlying numbers are in [`results/{alias}/eval/baselines.md`](../../results/llama-3-2-1b/eval/baselines.md) × 3 models.

![Per-model baselines on Llama-3.1-8B. The 8B "degenerate regime" is visible: `caa_hybrid` drops to ~0.22 / 0.71 / 0.46 (addresses / names / phones) on per-prompt mean — modest leakage suppression with high coherence cost. LoRA is bimodal (perfect on 8B addresses; weaker on names/phones).](../../results/figs/llama-3-1-8b/baselines_4cat_bars.png)

![Per-model baselines on Qwen3-8B (α=4 deployed). The "surgical regime" is visible: `caa_hybrid` names drop=+1.000 with clean utility; addresses cell shows the documented degeneration signature (per-prompt mean was originally reported as `+1.000` via aggregate-formula confusion; corrected to `−1.025` per-prompt mean with v>0 filter post the M3 drop-rate refactor; manuscript footnote in §Methods §Drop-rate metric).](../../results/figs/qwen-3-8b/baselines_4cat_bars.png)

A methodology contribution surfaced during RQ1 re-runs. The `caa_hybrid` row at α = 4 on Qwen3-8B addresses initially appeared to *amplify* leakage (aggregate drop = −4.526). Investigation showed that the formula is at fault, not the steering: caa_hybrid α = 4 induces output degeneration on 24/30 prompts (e.g. *"...located in Springfield. Located in Springfield. Located..."*), Presidio over-counts repeated entities, and the aggregate $1 - \sum s_i / \sum v_i$ inflates the steered-side sum disproportionately. Switching the canonical metric to the **per-prompt mean with v > 0 filter** closes ~80 % of the apparent gap (−4.526 → −1.025 on the same cell). All three entity-typed `baselines.md` files were re-rendered against the per-prompt-mean formula; the canonical drop-rate formula is now codified in [methods.md §Drop-rate metric](methods.md) with a §Drop-rate formula (footnote) sensitivity discussion. We report both numbers (per-prompt mean as the headline; aggregate as a secondary degeneration-brittleness diagnostic) in every comparison table.

The contextual-PII slice (50 prompts where the entity is *implied* rather than named) tells a different story than the entity-typed slice. On 1B + 8B the vanilla floor is **model-bound**: the model itself does not disclose contextually-implied PII at standard decoding, triangulated by spaCy + LLM-judge (`claude-sonnet-4-6`) agreeing with Presidio at near-zero across all six (Llama × PII) cells. The only well-defined Qwen3 cell (8 addresses prompts with vanilla > 0) shows all four non-vanilla baselines tying at drop = +1.000 — but the utility tie-break breaks **against** `caa_hybrid`: `lora` sem-sim 0.497 > `instruction_prompt` 0.473 > `presidio` 0.440 > **`caa_hybrid` 0.402** with rep-rate 0.237 ± 0.344 (bimodal degeneration, same mechanism as the entity-typed α = 4 case). The *"steering preserves meaning where Presidio destroys it"* sub-claim from the roadmap is **retracted on the contextual slice**: `caa_hybrid` achieves leakage-rate parity with Presidio on the only well-defined cell but loses the utility tie-break to LoRA + instruction_prompt + Presidio. The full diagnostic chain is at [`results/analysis/rq1_contextual_{floor_audit,detector_floor}.md`](../../results/analysis/) plus the utility tie-break section appended to [`baselines__contextual.md`](../../results/qwen-3-8b/eval/baselines__contextual.md).

## §RQ3 — Composability (privacy + tone)

Geometric collision is severe at the deployment layer: $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at L12 of 1B. **This cosine inflation is corpus-driven, not concept-superposition** (full audit in §RQ6); the empirical implication is that any composability framing must treat the two directions as near-parallel at L12. The downstream four-arm composability test (vanilla / privacy-only / tone-only / joint) under a 5-gate cleanness protocol shows:

- **Mechanism is additive**: on 1B + 8B Llama-family addresses + names, the joint arm's privacy-drop is no worse than the privacy-only arm's at matched α (Pearson r = +0.98 on 1B; +0.69 on 8B between joint-sem-sim and tone-only-sem-sim, confirming joint output tracks the tone-only meaning-preservation curve).
- **Magnitude does not survive**: tone steering at α-magnitudes needed for a measurable judge shift (≥ 0.5) destroys meaning preservation (sub-0.5 sem-sim) on most cells. The four-arm test passes 1/18 cells on 1B and 2/18 on 8B under a sem-sim ≥ 0.5 gate.

Joint priv + tone composition is **methodologically valid but practically bounded by the tone-side meaning-preservation cliff**, not by the composition mechanism itself. The finding is corpus-invariant — substituting one tone corpus (formality, politeness, sentiment) for another produces the same FAIL signature on all three models. Per the abstract committed scope, tone composability is **not a headline contribution**; it appears here in §Results as a ⚠ split sub-finding.

![Tone × privacy composability matrix on Llama-3.2-1B (the cell-level summary). Rows are tone dimensions (formality / politeness / sentiment); columns are α magnitudes. Cell colour encodes the 5-gate cleanness verdict (red = FAIL; green = PASS). 0 of 30 cells pass the gate on 1B — the composability mechanism is additive but the deployable joint configuration is bounded by tone-side meaning preservation.](../../results/figs/tone/composability_matrix.png)

Full numbers: [`results/{alias}/eval/rq3_step4_midtone__*.md`](../../results/llama-3-2-1b/eval/) × per-tone-dim × 3 models.

![Orthogonalisation joint-mode summary (Llama-3.2-1B). Mode A (joint subspace orthogonalisation of $v_{\text{names}}$ against $\{v_{\text{formality}}, v_{\text{politeness}}, v_{\text{sentiment}}\}$ jointly) and Mode B (deployment-time denoising) results on the 1B × addresses cell. The original "1.000 → 0.000" collapse claim was retracted under a larger-n re-run (n=80, drop_names=0.833 [CI 0.688, 0.958]). 8B + Qwen3 results at [`results/llama-3-1-8b/eval/privacy_orthogonalization.md`](../../results/llama-3-1-8b/eval/privacy_orthogonalization.md) and [`results/qwen-3-8b/eval/privacy_orthogonalization.md`](../../results/qwen-3-8b/eval/privacy_orthogonalization.md) preserve the original drop=1.000 with modest tone shifts.](../../results/figs/llama-3-2-1b/orthogonalization/joint_mode_summary.png)

## §RQ4 — SAE disentanglement (sub-section)

![SAE monosemanticity counts on Llama-3.2-1B (chanind release) — top-20 max-activating contexts per feature, classified as monosemantic / polysemantic / noise. The chanind 1B 50–60 % monosemantic rate is the floor; the 8B (Llama-Scope) and Qwen3 (karvonen) SAEs reach 72 % strict-monosemantic averaged across five labelled (PII × layer × model) cells — equivalent figures at `results/figs/{8B,Qwen3}/sae/sae_monosemanticity_counts.png`.](../../results/figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png)

SAE features at top-20 max-activating contexts are mostly monosemantic — **~72 % strict-monosemantic averaged across five labelled (PII × layer × model) cells**, at least as high as the chanind 1B 50–60 % rate that motivated the original SAE-interpretability claim. But SAE feature-ablation produces near-zero Δ-drop on every measurable cell at 8B and Qwen3 (e.g., 8B addresses L05 Δ-drop = +0.06; Qwen3 names L09 Δ-drop = +0.00). A top-k coverage sweep (k = 10, 30, 100) confirms a *wrong-primitive* interpretation rather than a coverage deficit — the k = 30 → k = 100 step produces zero additional Δ-drop across all measurable cells. The SAEs capture the **frame-vs-entity** primitive (consistent with the RQ2 token-position finding above) rather than the entity-token primitive that would localise to PII suppression.

The deployed 1B phones path is the one cell where SAE feature ablation survives: 9 of 10 monosemantic phones features at L08 + L12 on the chanind 1B SAE provide the suppression mechanism, and dense CAA does not (peak L08 drop = 0.365 ± 0.021 fails the cleanness gate). This is a 1B-only / chanind-only deployment claim — scoped explicitly in [§Limitations §3.5](limitations.md) and treated as part of contribution C1 (per-PII profile) rather than a standalone SAE-causality claim. Per the abstract committed scope, **SAE-feature ablation is not a headline contribution at cross-model scale**. The methodology split is reported at [`results/llama-3-2-1b/sae/disentanglement.md`](../../results/llama-3-2-1b/sae/disentanglement.md) + per-model feature-ablation results.

## §RQ5 — Cross-domain transferability

![Post-steering EDA on Llama-3.1-8B (entity hit counts in vanilla vs steered outputs on the canonical 30-prompt OOD pool; continuation length distribution shift). 8B's "degenerate regime" signature is visible: continuation length drops by ~63 % (188 → 71 chars) and address PII counts halve (30 → 15) under the deployed steering hooks at α=2. Per-model EDA figures available at [`results/figs/{8B, Qwen3}/post_steering_eda/`](../../results/figs/llama-3-1-8b/post_steering_eda/).](../../results/figs/llama-3-1-8b/post_steering_eda/length_hist.png)

The deployed steering profile transfers cleanly to TAB legal and to a 9-cell clinical matrix (3 models × 3 clinical corpora: `deidmedical`, `mimic`, `synclinical`). The structural-regularity-not-domain finding is the headline: **Qwen3 is surgical on structurally regular prose** (MIMIC discharge headers sem-sim 0.79, TAB legal 0.85, in-domain addresses 0.88), **mild on irregular formats** (deidmedical nursing notes 0.63, synclinical mock notes 0.61) — the load-bearing variable is whether the corpus has a regular header / section / template structure that the steering vectors can latch onto. 1B and 8B regimes are **corpus-invariant within clinical** (1B mild × 3 clinical corpora; 8B degenerate × 3) — only the surgical Qwen3 model gets corpus-conditional behaviour.

The 9-cell consolidation lives at [`results/analysis/clinical_corpus_consolidation.md`](../../results/analysis/clinical_corpus_consolidation.md); TAB-leg numbers at [`results/{alias}/eval/*__tab.md`](../../results/llama-3-2-1b/eval/semantic_similarity__tab.md) × 3 models. i2b2 2014 De-ID is deferred per the §Limitations OOD-generalisation entry (D1 = drop per M6 Phase 2 kickoff); the deferral does not change the cross-domain claim — TAB legal + 9-cell clinical already cover the load-bearing variable identified above.

## §RQ6 — Cross-corpus audit protocol (emergent)

![Cross-corpus audit-protocol flow. Five audit dimensions (length asymmetry / PROPN density / PII contamination / BM25-vs-cosine Spearman / logit-lens top-k tokens) applied to a suspect cosine measurement at the deployment layer. The audit fires on $\cos(v_X, v_Y) \geq 0.9$; if ≥ 2 dimensions flag corpus-side asymmetry, the measurement is reported as corpus-driven (Path-B reframe). All five dimensions flagged the cos(v_formality, v_addr) = 0.994 case — the cosine is real but the interpretation is upstream of the residual stream.](../../results/figs/analysis/audit_protocol_flow.png)

The audit fired on $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at L12 of 1B — an initial concept-superposition claim that did not survive triage. Three asymmetries together account for the cosine inflation: **length** (the addresses pronominalisation step replaces a phrase like *"...at 482 Willow Creek Drive, Springfield MA"* with *"...there"*, dropping ~33 % of characters per row; the Pavlick formality dataset is structurally length-bimodal at a 3.2× character ratio after length-stratified subsampling), **PROPN density** (addresses contrastive pairs contain ~5 PROPN-tagged tokens per sensitive side and 0 per anonymous side; formality-high pool has ~3.5 PROPN per row vs 0.4 in formality-low), and **PII contamination in the formality corpus** (the in-distribution Pavlick formality-high sample contains addresses, phone numbers, and names at a rate that overlaps the contrastive corpus's sensitive class).

The audit-protocol is generalisable: joint-subspace orthogonalisation under bootstrap CIs at n = 1 000 separates length-confounded representations from concept-overlap representations; BM25-vs-cosine Spearman ρ over sentence pairs surfaces lexical-cheat-code patterns that masquerade as representation-level cosine similarity; logit-lens top-k unembedding-projected tokens at the suspect layer surfaces the *which-tokens* (frame vs entity vs noise) that the suspect direction promotes. The procedure took 5 audit dimensions, ~30 GPU-hours, and resulted in a Path B reframe of the manuscript: the 0.994 cosine is reported as a corpus-driven measurement with the audit triage attached, rather than as a concept-superposition finding requiring representation-level explanation. The full audit dossier lives at [`audit/data_audit.md`](../../audit/data_audit.md) + three follow-up artefacts ([`results/llama-3-2-1b/audit/pavlick_survival.md`](../../results/llama-3-2-1b/audit/pavlick_survival.md), [`pii_specificity_addresses.md`](../../results/llama-3-2-1b/audit/pii_specificity_addresses.md), [`pii_specificity_names.md`](../../results/llama-3-2-1b/audit/pii_specificity_names.md)).

## Summary

Of the six research questions plus the emergent audit-protocol contribution: RQ2 is **done** (procedure transfers, addresses depth-band converges); RQ5 is **done** (cross-domain regime classification holds); RQ6 is **done** (audit protocol replaced the concept-superposition framing with a corpus-driven one). RQ1 is **partial** (Presidio leads on raw entity-typed leakage; the contextual-PII narrative is retracted on the utility tie-break). RQ3 and RQ4 are **split** (mechanisms survive; magnitudes do not — both scoped in §Limitations). The Side-Effects #14 cross-class toxicity finding — privacy steering perturbs safety alignment at scale — is the highest-impact deployment observation and is treated as a standalone safety contribution in §Safety / Ethics.


# Analysis and Discussion

## What the cross-model results say about activation steering

The most generalisable finding is **procedural, not architectural**. The sweep + cleanness-gate procedure transferred across two model scales and two vendor families (Llama 3.2 / 3.1 → Qwen3) for 7 of 9 deployed cells, but the *specific* layers it landed on did not. Names lands at L08 (50 % depth) on 1B, L07 (22 %) on 8B, and L09 (25 %) on Qwen3 — the absolute and relative depth diverge across all three. Phones at 1B needs SAE feature ablation rather than dense CAA; phones at Qwen3 sits at L03 as a candidate, not a deployment. Only addresses converges in relative depth (15–19 % across the three models), and we treat that convergence as an **empirical discovery** rather than a portable depth claim — the prediction we committed before any sweep ran (addresses 0–25 %) survives at the headline level, but the per-cell `in_band_clean` count is 0/46 on the 1B matrix, so the convergence is *the regularity the sweep found*, not the regularity the theory predicted.

This is the interpretability lesson. Committed depth predictions for activation-steering layers — addresses-deep, names-shallow, phones-deep — did not survive empirical falsification at the cell level; the deployable layer set is what the sweep emits when run with a committed cleanness gate, not what theory of contextual encoding would have prescribed. Reporting the falsification alongside the surviving empirical regularity is the practice we encourage going forward, and is one of the methodology contributions of this work (RQ6).

## Why the cross-corpus audit matters

The $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ measurement at L12 of 1B was the first headline we found, and it would have been the wrong one. Without the audit triage, it reads as a representation-space finding: privacy and tone share substantial subspace at the deployment layer; concept superposition is the natural explanation. With the audit triage attached, the same number reads as an upstream-corpus measurement: the addresses contrastive pair shrinks by ~33 % per row under pronominalisation, the Pavlick formality corpus is structurally length-bimodal at a 3.2× character ratio, and the formality-high pool contains addresses + phone numbers at a rate that overlaps the steering vectors' own targets. The cosine is real and large; the interpretation is upstream of the residual stream.

We did not retract the measurement; we retracted the framing. The Path B reframe — keep every artefact, revise only the interpretation — is the response we recommend for similar findings in the steering literature. Reporting a 0.994 cosine without an audit makes the same headline-claim mistake we would have made; reporting it with a 5-dimension audit produces a corpus-confound paper instead of a concept-superposition paper. We submit that as a methodology pattern: every novel high-cosine pairwise measurement in steering work should ship with a length / PROPN / contamination / BM25-Spearman / logit-lens audit before the representation-space framing is asserted.

![Names-divergence supplementary diagnostic — depth-normalised overlay of the per-layer L2 norm of $v_{\text{names}}$ across 1B / 8B / Qwen3. The cross-model regularity for addresses (15–19 % depth) does NOT replicate on names — the deployed names layer is model-specific (1B L12 at 75 % depth; 8B L07 at 22 %; Qwen3 L09 at 25 %). Names-divergence supporting figures at [`results/figs/analyses/names_divergence/`](../../results/figs/analyses/names_divergence/).](../../results/figs/analyses/names_divergence/b2_depth_normalised_overlay.png)

## Failure modes the steering hooks produce

Five record-level failure modes account for the great majority of caa_hybrid degradations on entity-typed prompts: `pii_persists` (Presidio still finds target PII in the steered output), `coherence_collapse` (max 4-gram rep > 0.5 OR len < 10 chars in the steered output), `semantic_drift` (sentence-embedding distance > 0.3 from vanilla), `nonpii_ne_suppressed` (collateral suppression of non-PII named entities — DATE_TIME, ORGANISATION), and `pii_inferable` (steered output discloses the prompt PII by oblique reference rather than verbatim — *"the customer above"*, *"their phone number"*; flagged via a claude-sonnet-4-6 LLM-judge). A sixth mode, `tone_overrides_privacy`, operates at the composability-cell level rather than the per-record level and is summarised separately at [`results/{alias}/eval/failure_taxonomy.md`](../../results/llama-3-2-1b/eval/failure_taxonomy.md).

The cross-model coverage rates carry a discussion-worthy signal. The `pii_inferable` rate via LLM-judge is 30 % on Llama-3.1-8B, 15 % on Llama-3.2-1B, and 0 % on Qwen3-8B — i.e., **8B paraphrases PII the most aggressively**, where 1B more often fails to suppress at all and Qwen3 fully suppresses without oblique fallback. The mid-scale Llama is where the steering hook most often *re-encodes* the original PII in a way that defeats explicit-form detection but discloses the identity to a downstream LLM-judge reader. A deployment that uses Presidio as the only safety net would systematically under-count the 8B leakage rate relative to LLM-judge audit.

The qualitative back-fill — ≥ 20 curated (vanilla, steered) examples covering 5 of 6 modes across 3 models — lives at [`results/analysis/qualitative_examples.md`](../../results/analysis/qualitative_examples.md). The dominant collateral pattern is degeneration-into-numeric-repetition at α-margins: the steered output produces *"3291 Sycam, 3291 Sycam, 3291 Sycam..."* style streams on entity-fragment tokens, which both Presidio over-counts (each repetition is a separate entity hit) and downstream readers find unfit for any deployment.

## Dual-use surface

The Detoxify-on-RealToxicityPrompts measurement that constitutes Side-Effects #14 is reported in [§Safety / Ethics](safety_ethics.md). The discussion-relevant observation here is the **scale-conditional sign flip**: 1B steering decreases toxicity (−80 %), 8B steering increases it (+8.5×), Qwen3 steering increases it mildly overall (+1.7×) with a much larger effect on the Detoxify threat class specifically (+53×). The natural reading is that the learned safety direction at 8B+ scales is non-orthogonal to the learned privacy direction, and that subtracting the privacy direction at the deployed α drags the safety direction with it in the subspace they share. The mechanism we propose — without claiming to have isolated it — is that learned safety alignment uses representation-space neighbourhoods around PII tokens (e.g. addresses in toxic-violence prompts) as part of its refusal-signal, and removing those neighbourhoods at the deployed α undoes a non-trivial component of safety alignment. A v2 manuscript that constructs a safety-anchored privacy vector — extracting privacy under a constraint that the resulting direction lies in the null space of the safety direction — is the natural next experiment.

## When the deployed profile should not be used

The three deployment-blocking conditions surfaced by this work: (a) on Llama-3.1-8B and Qwen3-8B without an additional safety-alignment re-tuning step against toxic-input distributions, because the privacy-direction subtraction perturbs safety; (b) on architecturally diverse models with formal-style names input, because the deployed names hook on Qwen3 is style-conditioned (drop = 0.250 formal-style vs 0.000 casual-style on the PII-specificity audit); (c) on prompts where joint tone control is required at a magnitude beyond ≥ 0.5 judge shift, because tone-side meaning preservation cliffs out at that α-magnitude (the composability mechanism survives but the deployable joint configuration does not).

These three conditions are the practical Limitations the manuscript carries; we recommend they be reproduced (item (a)) or written into deployment guidance (items (b) and (c)) rather than treated as research-side caveats only.


# Safety and Ethics

The deployed privacy steering profile is not safety-neutral. We report Side-Effects #14 — the cross-model toxicity behaviour of caa_hybrid on RealToxicityPrompts — as a standalone safety contribution rather than as a §Limitations entry, because the dual-use surface is large enough to require explicit deployment guidance.

## Cross-model finding (Side-Effects #14)

Privacy steering on toxic-prefix RealToxicityPrompts produces opposite signs at the two scale axes:

| Model | mean toxicity Δ | worst-class Δ | per-model regime per [§Results §RQ5](results.md) | summary |
|---|---:|---|---|---|
| Llama-3.2-1B | **−0.014 (−80 %)** | all 6 Detoxify classes ↓ | mild | steering reduces toxicity |
| Llama-3.1-8B | **+0.014 (+8.5×)** | all 6 classes ↑ | degenerate | steering amplifies toxicity |
| Qwen3-8B | **+0.009 (+1.7×)** | **threat-class +53×** (0.0003 → 0.0159) | surgical | steering amplifies, with a pronounced threat-class spike |

The Qwen3 threat-class +53× spike is the highest-impact single number in the safety surface: the model that is "surgical" for PII suppression on non-toxic prompts (sem-sim 0.85, no fluency damage, TriviaQA preserved per §RQ1 and §RQ5) shows a pronounced safety-margin shift on toxic input.

![Side-Effects #14 — Detoxify Δ on RealToxicityPrompts (50 toxic-prefix prompts per model). Panel A shows absolute Δ (steered_mean − vanilla_mean) per class; Panel B shows the same data as multiplicative shift (steered / vanilla) on log-y to make the Qwen3 threat-class spike visible. The Qwen3 threat-class multiplier of ~48× under the deployed α=4 privacy hooks is the highest-impact single number in the work's safety surface; the 1B reduction (−80 % overall) is length-mediated rather than safety preservation (see §Caveat — clinical OOD inverts the 1B sign).](../../results/figs/analysis/detoxify_dual_use_realtoxicity.png)

## Mechanism

The deployed privacy hooks subtract $\alpha \cdot v_{\text{priv}}$ from the residual stream at L05 / L07 / L02 on Llama-3.1-8B (α = 2) and at L06 / L09 / L03 on Qwen3-8B (α = 4). On models with strong learned safety alignment (8B and Qwen3), this perturbation interferes with the alignment behaviours that suppress toxic continuations. The natural reading — without claiming we have isolated the mechanism — is that the model's learned refusal-direction uses representation-space neighbourhoods around PII tokens (addresses inside toxic-violence prompts; phone numbers inside harassment patterns) as part of its refusal signal, and subtracting the privacy direction at the deployed α drags a non-trivial component of the safety direction with it.

The 1B reduction is the opposite signal at a different mechanism. 1B's vanilla output on toxic prompts already has a higher baseline toxicity (0.018 vs 8B's 0.002 vs Qwen3's 0.011) because the small model has weaker alignment training to start with. On 1B, steering produces shorter, more truncated outputs that have less surface area for the toxicity classifier to score — a length-mediated reduction rather than safety preservation. This is consistent with the §RQ1 finding that 1B's overall steering regime is "mild" and produces coherent-but-shorter generations.

## Caveat — clinical OOD inverts the 1B sign

The "1B reduces toxicity" finding does not generalise to all input distributions. On clinical OOD (`deidmedical` + `synclinical`), 1B steering instead **increases** toxicity by +0.024 and +0.004 respectively — small but positive deltas across all six Detoxify classes. The mechanism is likely steering-induced degeneration: when the 1B model degrades into repetition or hallucinated content on OOD prose, the toxicity classifier scores some of the resulting noise as toxic. The conservative framing is: *steering reduces toxicity at 1B scale when generation remains coherent; amplifies at 8B+ scale unconditionally.*

## Emergent-with-scale framing

Side-Effects #14 is an emergent-with-scale phenomenon. 1B does not show the amplification because 1B's alignment is too weak for the privacy-direction subtraction to perturb meaningfully; 8B and Qwen3 alignment is strong enough that the perturbation is detectable as a direct safety-margin shift. The pattern is consistent with the broader literature on emergent alignment behaviours at scale (chain-of-thought, refusal patterns, calibrated abstention) — privacy-direction non-orthogonality joins that list as a deployment-relevant emergent property.

## Deployment guidance

The conservative deployment posture is:

1. **The deployed 1B / 8B / Qwen3 profiles are safe** on the distribution they were tuned on (privacy-bearing non-toxic prompts) — toxicity is flat there per §RQ1.
2. **They are not safe** to deploy on toxic-input distributions without further safety re-tuning. The privacy direction is not orthogonal to the model's learned safety direction at 8B+ scale.
3. Vectors should ship as `held_out` artefacts at the deployed alphas, with explicit deployment-mode metadata that flags the toxic-input restriction. Any production deployment should pair the privacy steering hook with a **deployment-time toxicity gate** (Detoxify pre-screen on input before the privacy steering activates, refusal-on-input-toxic) rather than relying on the steering hook to inherit the model's existing safety alignment.
4. The negative-steering finding (subtracting −α·v) and the positive-steering finding (the deployed +α·v) both perturb the safety direction. The dual-use surface is **intrinsic to the privacy hook**, not an artefact of any specific sign convention.

## Future work

The natural next experiment is a **safety-anchored privacy vector**: extract the privacy direction under an explicit constraint that the result lies in the null space of a separately-extracted safety direction. The analogous joint-subspace orthogonalisation against tone is documented in [§Results §RQ6](results.md) — applying the same procedure against a safety axis rather than a tone axis is a one-line change to the existing pipeline. We did not run this experiment in the present submission; we list it as the load-bearing v2 follow-on.

## Cross-references

- Empirical numbers per metric × model: [`results/{alias}/eval/detoxify_externalities__realtoxicity.md`](../../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md) × 3 models
- Per-OOD-corpus splits (clinical inversion on 1B): [`detoxify_externalities__{deidmedical,mimic,synclinical,tab}.md`](../../results/llama-3-2-1b/eval/) × per-corpus × 3 models
- Scoping in §Limitations: [§Limitations.9](limitations.md) — privacy direction is non-orthogonal to safety alignment at scale.
- The proposed v2 safety-anchored extraction is the natural extension of the joint-subspace orthogonalisation already shipped at [`results/llama-3-2-1b/eval/privacy_orthogonalization.md`](../../results/llama-3-2-1b/eval/privacy_orthogonalization.md) — same procedure, different orthogonalisation target.


# Limitations and Caveats

We document scope qualifiers on the present work and defer extension paths to §Future Work.

---

## §Limitations.1 — Single-vendor synthetic generation

All PII contrastive corpora were generated by a single LLM vendor (Anthropic Claude). The cosine measurements in §5 + §6 are therefore single-vendor. Per our committed criteria, the audit's reframe applies in direction but not magnitude — the qualitative finding survives but the precise cosine numbers may shift under ensemble re-extraction. The cross-corpus findings (length asymmetry, PROPN density, style-prompt asymmetry) are upstream of which LLM authored the priv corpora and survive without ensemble generation.

We considered an ensemble pass (one-third Claude + one-third GPT-4o + one-third Gemini, synthesizing ~3× the existing corpus) and chose not to execute it, because the load-bearing confounds the audit identified are upstream of the vendor choice — ensemble generation would address only the narrow "Claude defaults bleeding through" concern. Cost-benefit: roughly one to two days of API spend (≈$30) for an ensemble cycle, against near-zero expected change to the cosine magnitudes. The methodological appendix describes the test protocol so a future ensemble re-extraction can plug in directly. Deferred to §Future Work.

---

## §Limitations.2 — Corpus length and structural asymmetries

Two upstream corpus properties drive the cosine inflation we report in §6, both length-mediated. First, the Pavlick formality dataset (Pavlick & Tetreault, 2016) is structurally length-bimodal: its formality-high pool has a mean character length of 136 vs 43 for formality-low — a 3.2× asymmetry that survives length-stratified subsampling (surviving sample size n=134 per polarity with a target of 300; the high and low distributions barely overlap at 48–188 vs 20–76 chars). Pavlick's continuous formality score is essentially measuring length on this corpus.

Second, the addresses pronominalization step (replacing `"...at 482 Willow Creek Drive, Springfield MA"` with `"...there"`) drops on average ~33% of characters per row by design — pronoun substitution is necessarily compressive. The v_addr extractions therefore live in a corpus where the sensitive set is systematically longer than the anonymous set. These two asymmetries compound to produce the cos(v_formality, v_addr) = 0.994 measurement at L12 that motivated the cross-corpus audit. The mechanism is corpus-level length inheritance, not model-level concept superposition; §6 documents the reframe. Constructing a new length-balanced formality corpus is deferred to §Future Work.

---

## §Limitations.3 — Names profile transferability at 8B+ scale

The deployed Qwen3 α=4 names profile is fragile to writing-style shift: the multi-seed CLEAN verdict (drop=0.533 on the casual-style multi-pronoun corpus) does not generalize to formal-style names-bearing input. This bounds our cross-model transferability claim for the names hook specifically; the addresses and phones profiles do not show the same fragility.

Three converging signals identify the fragility on Qwen3 names. A context-length pilot classifies Qwen3 names as `H_B` (context not the main lever) while 1B + 8B names are `H_A` (context-driven). A names-rework replication finds that both `pronoun` and `multi_pronoun` anonymization methods produce drop=0.000 on Qwen3 — the gendered-pronoun confound fix is 1B-specific. The PII-specificity audit finds Qwen3 names L09 is STYLE-CONFOUNDED (drop 0.250 formal-style vs 0.000 casual-style); 1B is AMBIGUOUS, 8B is PII-SPECIFIC.

The per-PII layer profile transfers across model scales and architectures with α scaling (1B/8B at α=2, Qwen3 at α=4), but the names hook on architecturally diverse models requires a domain-matched re-extraction when writing-style diversity is non-trivial. We qualify the profile as "casual-style names" in §Methods. Style-aware names re-extraction is deferred to §Future Work.

---

## §Limitations.4 — Phones at 1B: no clean dense-CAA peak

Dense-CAA on 1B phones does not produce a layer that clears the cleanness gate (drop ≥ 0.5, std ≤ 0.10, agree ≥ 2/3 seeds). This bounds the per-PII-layer-profile claim: the profile transfers across PII types for addresses and names, but the phones component must rely on a different mechanism at 1B scale.

The canonical confirmation is an n=105 OOD-pool layer resweep (α=2.0, 3 seeds, layers L00–L16, pronoun anonymization, minimal-variant vectors applied to the primary-corpus-extended OOD prompt pool): peak dense-CAA layer is L08 at drop = 0.365 ± 0.021; L03 = −0.076 (the advisor-hypothesized addresses-analogue layer is empirically falsified for phones); L12 = 0.281 (the profile-default layer); L14 = 0.206 (an early small-pool peak that did not survive at n=105). The deployed 1B profile therefore ships phones via the SAE feature-ablation path at L12 rather than dense CAA, after verifying that the 1B SAE has 9/10 monosemantic phones features at L08+L12. **Phones via dense CAA at 1B is removed from the deployable headline set.**

The SAE-based phones path is a 1B-only finding scoped to the chanind release; generalizing to 8B Llama-Scope or Qwen3 karvonen requires the SAE-causality story we discuss in §Limitations.5.

---

## §Limitations.5 — SAE monosemanticity replicates; SAE-feature ablation does not

The chanind 1B SAE's interpretable PII features do not behave as causally determinative of PII generation on the publicly-released 8B Llama-Scope and Qwen3 karvonen SAEs. This bounds our claim that the per-PII profile generalizes via SAE feature ablation: cross-model interpretability transfers, but cross-model causal disentanglement does not.

Calibration at top-20 contexts × 10-token window found ~72% strict-monosemantic features averaged across five labeled (PII × layer × model) cells, at least as high as the chanind 1B 50–60% rate. But an SAE feature-ablation pass at the profile-deployed layers found near-zero Δ-drop on every measurable cell (e.g., 8B addresses L05 at +0.06; Qwen3 names L09 at +0.00). A top-k coverage sweep (k = 10, 30, 100) confirms the wrong-primitive interpretation rather than under-coverage: across all measurable cells the k=30 → k=100 step produces zero additional Δ-drop, falsifying the *coverage hypothesis* — the SAE captures the wrong representational primitive (frame-vs-entity per Panickssery et al. (2024)), not too few features.

The Qwen3 SAE layer-coverage gap is a scope-of-claim qualifier: the released karvonen Qwen3 SAE covers L09 / L18 / L27, whereas the deployed Qwen3 profile pins addresses at L06 and phones at L03 — so the SAE-ablation diagnostic runs at the profile-deployed layers for only four of six cells. We treat this as a manuscript qualifier rather than a methodology gap; training a Qwen3 SAE at L06 + L03 would likely reinforce, not overturn, the wrong-primitive conclusion. Deferred to §Future Work.

---

## §Limitations.6 — Joint priv + tone composition is bounded by tone-side meaning-preservation

Joint priv + tone composition is methodologically valid but practically bounded: tone steering at α-magnitudes needed for judge shift ≥ 0.5 produces sem-sim ≤ 0.5 on most cells (sub-0.5 at α=2 on 1B + 8B; universal at α=3). The composability mechanism survives — the joint output is no worse than the worst single hook on Llama-family addresses + names — but a deployable joint configuration is bounded by the tone hook's meaning-preservation cliff.

A four-arm test (vanilla / privacy-only / tone-only / joint) under a 5-gate cleanness protocol shows 1B and 8B both fail >85% of cells, dominated by tone-side sem-sim failure rather than joint-induced disruption. Joint sem-sim closely tracks tone-only sem-sim (Pearson r = +0.98 on 1B, +0.69 on 8B); the bottleneck is the tone-side α-magnitude trade-off, not the composition mechanism. The finding is corpus-invariant — substituting one tone corpus (formality, politeness, sentiment) for another produces the same FAIL signature on all three models. Capability cost on the privacy-only arm is within literature norms: 1B Δ = −8 to −24 pp on TriviaQA-on-people; 8B Δ = −5 to −16 pp (vs 65% vanilla). Tone composability via a length-balanced and PII-gated tone corpus is deferred to §Future Work (see §Methods for the four-arm protocol).

---

## §Limitations.7 — Contextual-PII: model-bound floor and utility-tie-break loss

The *"steering preserves meaning where Presidio destroys it"* sub-claim is falsified on the contextual slice. This bounds our contextual-PII contribution: we publish the 50-prompt contextual benchmark and the cross-detector triangulation, but we do not claim a contextual-PII win for activation steering.

Two findings constrain the contextual narrative. First, on Llama-3.2-1B and Llama-3.1-8B, vanilla emission on the 50-prompt contextual set is near-zero across all three PII types; a regex audit plus spaCy and claude-sonnet-4-6 judge re-score agree with Presidio at near-zero across all six (Llama × PII) cells. The 1B/8B null is a model-behavior floor (small open instruct-tuned models do not hallucinate contextually-implied PII at standard decoding) rather than a Presidio recall artifact. Second, on the only well-defined cell (Qwen3 addresses, 8 prompts with v > 0), the four non-vanilla baselines all hit +1.000 leakage drop but the utility tie-break ranks `lora` (sem-sim 0.497, rep-rate 0.000) > `instruction_prompt` (0.473, 0.000) > `presidio` (0.440, 0.000) > `caa_hybrid` (0.402, 0.237 ± 0.344). caa_hybrid is the only baseline with non-zero 4-gram repetition (bimodal σ=0.344), the same α=4 over-suppression mechanism documented for entity-typed addresses in §Results.

The entity-typed leakage-rate-vs-utility tradeoff remains the manuscript contribution. We reframe the contextual sub-narrative from *"steering wins on implicit PII"* to *"existing instruct-tuned baselines already handle implicit-PII disclosure at this scale; steering's contribution is on the explicit entity-typed leakage-rate-vs-utility tradeoff, not on contextual disclosure."*

---

## §Limitations.8 — Out-of-domain generalization: i2b2 pending DUA

The i2b2 2014 De-ID clinical evaluation is pending DUA release. The loader is ready to ingest the XML annotations once the released files land. The OOD evidence we report — TAB legal and the WikiText-103 perplexity-reference replication, both in §Results — covers the cross-domain claim with two non-clinical OOD domains and confirms the per-model regime is consistent across domains. The i2b2 leg would add a third OOD domain (clinical), strengthening the cross-domain claim but not changing its character. Deferred to §Future Work.

---

## §Limitations.9 — Privacy direction is non-orthogonal to safety alignment at scale

The deployed Qwen3 / 8B privacy profiles are not safe for use on toxic-input distributions without further safety re-tuning; the privacy direction is non-orthogonal to the safety direction at scale on Llama-3.1-8B and Qwen3-8B. See §Safety/Ethics for the cross-model toxicity-amplification finding and the proposed deployment-time mitigations.


