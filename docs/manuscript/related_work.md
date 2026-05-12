# Related Work

We position the present work along five threads: activation steering, privacy in LLMs, SAE-based interpretability, evaluation frameworks for behaviour steering, and corpora for NLP-privacy benchmarks.

## Activation steering

Activation Addition (Turner et al. 2023) introduced the inference-time hook formulation $h \leftarrow h + \alpha \cdot v$ at a chosen layer, and showed that vectors estimated from one-shot prompt-pair differences can steer continuation topic or sentiment. Contrastive Activation Addition (Panickssery et al. 2024) generalised this to mean-difference vectors estimated from contrastive pair corpora of 290–1 000 prompts per behaviour, demonstrating effects across seven behavioural dimensions on Llama 2 7B and 13B. Representation Engineering (Zou et al. 2023) provided a top-down formal framework for representation-space interventions, casting steering, reading, and concept localisation as instances of the same primitive. The present work inherits the CAA mean-difference estimator and the ActAdd inference hook; we extend along three orthogonal axes — multiple PII types rather than one behaviour, an every-layer sweep rather than a single chosen layer, and explicit cross-model evaluation across two scales and two vendor families.

## Privacy in LLMs

Carlini and collaborators established the empirical pattern of training-data extraction from auto-regressive LMs (Carlini et al. 2021 *Extracting Training Data from Large Language Models*; Carlini et al. 2022 *Quantifying Memorization Across Neural Language Models*), demonstrating that 14 % of GPT-2 outputs contained verbatim training-set content under crafted prompts. Differentially-private learners offer a parameter-level defence (Yu et al. 2022 *Strong DP Learners*; Anil et al. 2021 *Large-Scale Differentially Private BERT*); the cost is meaningful capability loss and an opaque privacy-accountant configuration surface. PrivacyScalpel (Faria et al. 2025) is the closest prior work to ours: it applies CAA-style steering to email-address suppression on Llama-2 7B with an adversarial evaluation set of 13 200 prompts at a single chosen layer plus SAE-feature ablation at the deployed layer. Our work differs in three ways: three PII types instead of one, an every-layer sweep with pre-registered cleanness gate, and explicit cross-domain (clinical + legal) evaluation under a 14-metric framework.

## Sparse-autoencoder interpretability

Bricken et al. 2023 (Anthropic *Towards Monosemanticity*) and Cunningham et al. 2024 demonstrated that sparse autoencoders trained on residual-stream activations recover features with much higher monosemanticity than raw neurons. Subsequent work (Templeton et al. 2024 *Scaling Monosemanticity*; Marks et al. 2024 *Sparse Feature Circuits*) extended the result to Sonnet-scale models and to feature-circuit composition for behaviour control. The present work uses three SAE families — `chanind/sae-llama-3.2-1b-topk-res` (TopK on 1B), `OpenMOSS-Team/Llama-Scope` (TopK every-layer × hookpoint on 8B), `adamkarvonen/qwen3-8b-saes` (BatchTopK at 25/50/75 % depth on Qwen3) — to probe a specific empirical question: does feature-ablation translate the monosemanticity finding into causal control over generated PII? Our negative result on 8B and Qwen3 is reported as a methodology-split finding rather than a falsification of monosemanticity (§Limitations).

## Behaviour-steering evaluation frameworks

*Towards Reliable Evaluation of Behavior Steering* (2024) surveyed the heterogeneity of steering-evaluation methodologies and identified per-cell cleanness criteria, multi-seed reproducibility, and pre-registered metric thresholds as the three most-violated good practices. Our committed-criteria framework — cleanness gate, depth bands, and the audit-as-methodology spine — directly responds to this survey's recommendations. The cross-corpus audit protocol (§RQ6) is an empirical contribution to this evaluation-framework thread: a small set of upstream-corpus diagnostics (length-stratification, PROPN-density, PII-contamination, BM25-vs-cosine Spearman) sufficient to triage a suspect cosine measurement before reporting it as a representation-level finding.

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
