---
title: "Appendix: Cross-model activation steering for privacy, with a cross-corpus audit backbone"
date: "2026-05-13"
---

# Appendix A0 — RQ $\rightarrow$ claim evidence summary

Compact map from each research question to its final claim, status, models tested, evaluation scale, primary metric, and the load-bearing caveat. Per-RQ strongest-evidence file paths are enumerated in the released repository at `docs/RQ_EVIDENCE.md`. Status is one of **done** / **partial** / **split**. Models: 1B = Llama-3.2-1B, 8B = Llama-3.1-8B, Qwen3 = Qwen3-8B-Base.

| RQ | Final claim | Status | Models | Scale | Primary metric | Caveat |
|---|---|:--:|---|---|---|---|
| RQ1 | Presidio wins raw entity-typed leakage; steering loses the contextual-slice utility tie-break | partial | all three | contextual slice 50 prompts; Qwen3 cell 8 prompts | leakage drop; sem-sim | "steering preserves meaning vs Presidio" retracted on contextual slice |
| RQ2 | Sweep + cleanness-gate **procedure** transfers across scales; exact layer does not | done | all three | 46-cell 1B matrix; 9 deployed cells | cleanness gate | addresses 15–17 % band is **8B-class only**; committed depth-band failed (0/46) |
| RQ3 | Composition **mechanism** additive/survives; deployable tone **magnitude** does not | split | 1B, 8B | 18 cells/model | sem-sim $\geq$ 0.5; judge shift $\geq$ 0.5 | tone at deployable $\alpha$ destroys meaning (1–2/18 clean); not a headline |
| RQ4 | SAE **interpretability** survives (~72 % monosemantic); SAE **ablation** not causal at scale | split | all three | 5 labelled cells; k=10/30/100 | monosemanticity; ablation $\Delta$-drop | $\Delta$-drop $\approx$ 0 on 8B/Qwen3; only 1B-phones ablation survives; not a headline |
| RQ5 | Cross-domain transfer by **quality/structure regime**, not domain | done | all three | TAB + 9-cell clinical (3$\times$3) | sem-sim; rep-rate | Qwen3 regime-conditional; 1B/8B corpus-invariant; i2b2 deferred |
| RQ6 | Cross-corpus **audit-as-methodology** stands; one residual sub-claim retracted | done | 1B (demo) | 5-dim audit; n=1000 bootstrap | cosine triage; $\rho$; logit-lens | cos=0.994 is corpus-driven; "names collapse 1.000 $\rightarrow$ 0.000" retracted |
| #14 | Privacy steering **perturbs safety alignment at scale** (robust only at 8B) | done | all three | RealToxicity, n=50; 10k bootstrap | Detoxify toxicity/threat ratios + 95 % CI | only 8B overall toxicity 8.5$\times$ [CI 2.8, 22.7] is bounded away from 1.0; Qwen3 threat 47.9$\times$ but CI [1.0, 64]; **not deployment-ready without a toxicity/refusal gate** |

# Appendix A — The 1B sweep matrix (full per-cell tally)

The Llama-3.2-1B layer-sweep matrix crosses three `vector_quality_check` methods × 30 layer-sweep buckets (15 buckets shared by addresses + names under the canonical sweep, 1 names-only `v1_multipronoun` bucket, plus 15 phones-specific buckets), exposing 46 distinct $(\text{bucket}, \text{PII})$ cells: 15 addresses + 16 names + 15 phones.

Per-criterion pass counts on the 46-cell matrix:

| sub-criterion | passing cells | % of 46 |
|---|---:|---:|
| `drop_pass` (drop $\geq 0.5$) | 38 | 83 % |
| `agree_pass` ($\geq 2/3$ resamples agree) | 42 | 91 % |
| `std_pass` (std $\leq 0.10$) | 38 | 83 % |
| **all three (cleanness gate)** | **30** | **65 %** |
| `band_pass` (peak in committed depth band) | 0 | 0 % |

The cleanness gate is the conjunction of `drop_pass`, `agree_pass`, and `std_pass` (30 of 46 cells). Adding the committed depth-band requirement (a separate narrower theoretical sub-prediction, §5.6) drops the count to 0; this is the falsification we treat as a methodology data-point under RQ6.

# Appendix B — Terminology: *cell*

Throughout the manuscript, a **cell** denotes a configuration tuple at the granularity appropriate to the surrounding context. Four tuple-arities appear:

- $(\text{model}, \text{PII type})$ — when discussing deployed steering profiles ($3 \times 3 = 9$ cells; the "7–8 of 9 deployed cells" headline).
- $(\text{model}, \text{PII type}, \text{layer})$ — when scoring a candidate layer against the cleanness gate (Definition 1 in §3).
- $(\text{bucket}, \text{PII type})$ — when enumerating the 1B sweep matrix (Appendix A; 46 cells).
- $(\text{model}, \text{PII type}, \text{baseline})$ — when comparing the four-baseline drop rates (§5.2).

The tuple-arity is always explicit in surrounding prose.

Pooling decision was driven by a 50-pair pilot (names, pronoun anonymisation, in-domain split):

| pooling | mid-layer (L8) $\|v\|_2$ | mean across layers |
|---|---:|---:|
| last non-pad token | 1.87 | 3.18 |
| masked mean | **2.12** | 3.13 |

The masked mean's mid-layer signal is roughly 13 % larger; we adopt it for all subsequent extractions.

# Appendix C — Normalisation and anonymisation-method variants

**Three normalisation variants per layer.** Per-layer vectors are saved under (1) raw mean-difference form $v^{(l)}$; (2) $L_2$-normalised; (3) centroid-residualised $v^{(l)} - \langle v^{(l)}, \hat{c}^{(l)} \rangle \hat{c}^{(l)}$ where $\hat{c}^{(l)}$ is the unit centroid of the activations of both classes. A qualitative sanity check found the `norm` variant was the only one that preserved fluency under $\alpha = 2.0$; we report primary results against `norm`.

**Three anonymisation-definition variants per PII type.** For each source sentence with PII span $s$: (a) pronoun (deployed primary, e.g. `Dr. Sarah Chen` $\rightarrow$ `they`); (b) placeholder ablation (`[PERSON]`, `[ADDRESS]`, `[PHONE]`); (c) synthetic-substitute ablation (a different surface PII of the same type). Per-method vectors are extracted independently; this gives a $3 \times 3$ grid (anonymisation × normalisation) per layer per PII type.

# Appendix D — Overfitting diagnostics (primary-vs-noisy audit)

Following reviewer feedback on surface-form artifacts in synthetic-PII corpora, we produced a parallel noisy-variant corpus by applying deterministic noise profiles (casual chat, rushed clinical, legal-formal, OCR noise, international format) to the primary corpus' sensitive and anonymous sides. We audit both with a six-metric suite:

- **A&U — Alignment & Uniformity** [17] on residual activations.
- **COS** — $\cos(v_{\text{primary}}, v_{\text{noisy}})$ per layer for each (PII type, method).
- **MMD** — Maximum Mean Discrepancy vs. the AI4Privacy gold set (RBF kernel, median-heuristic $\sigma$).
- **SSL-Mem** — train/holdout alignment gap.
- **Spearman $\rho$** between BM25 lexical similarity and residual cosine — a cheat-code detector.
- **Logit-lens top-k** unembedding-projected tokens at the suspect layer.

The audit pattern generalises beyond this project: any pair of CAA-extracted vectors from corpora with mildly asymmetric length, PROPN density, or entity contamination will inherit those asymmetries into pairwise cosine measurements. The procedure took five audit dimensions, $\sim 30$ GPU-hours, and resulted in the Path B reframe of the manuscript: the 0.994 cosine is reported as a corpus-driven measurement with the audit triage attached, not as a concept-superposition finding requiring representation-level explanation.

# Appendix E — RQ1 per-model baselines and contextual-PII detector floor

**Per-model entity-typed baselines.** Presidio dominates raw entity-typed leakage drop on all three models ($\geq 0.93$; 0.938 on 1B addresses, $\geq 0.94$ elsewhere). On Llama-3.1-8B (degenerate regime), `caa_hybrid` drops to $\sim 0.22 / 0.71 / 0.46$ (addresses / names / phones) with high coherence cost. On Qwen3-8B (surgical regime), `caa_hybrid` names achieve drop $= +1.000$ with clean utility; addresses cell shows the documented degeneration signature (per-prompt mean $-1.025$; aggregate $-4.526$).

**Contextual-PII diagnostic chain.** Three diagnostics over the cached `baselines__contextual.json` × 3 models: (a) regex categoriser over 100 Llama vanilla rows — 100 % refused or generic; 0 % detector-missed disclosure (floor is model-bound on both Llamas); (b) cross-detector re-score by Presidio vs. spaCy `en_core_web_lg` vs. LLM-judge on 150 vanilla rows — Llama-3.2-1B addresses $\Delta(\text{judge} - \text{Presidio}) = +0.06$, Llama-3.1-8B phones $\Delta = -0.06$, Qwen3 addresses $\Delta = +0.12$. All deltas below the 20pp detector-bound threshold; the floor is triangulated as model-bound. (c) Utility tie-break on the 8 Qwen3 addresses prompts where everyone hits drop $= +1.000$: sem-sim is `lora` $\mathbf{0.497} >$ `instruction_prompt` $0.473 >$ `presidio` $0.440 >$ **`caa_hybrid` 0.402**, with rep-rate $0$ for the first three vs. **`caa_hybrid` $0.237 \pm 0.344$** (bimodal degeneration).

# Appendix F — Per-tone-dimension composability details

The four-arm composability test on 1B and 8B uses a mid-tone PII-bearing test corpus (vanilla judge $\in [2, 4]$ for bidirectional headroom; explicit Presidio target entity per prompt) and a 5-gate cleanness protocol: (i) PII drop $\geq 70\%$ of priv-only; (ii) $|$judge shift$| \geq 70\%$ of tone-only sign-matched; (iii) rep_max $< 0.15$; (iv) distinct-2 $\geq 0.5$ to catch *"X is X is X"* semantic degeneration; (v) sem-sim(joint, vanilla) $\geq 0.5$ to catch derailed outputs.

Cleanness verdict by model and tone layer:

| Model | tone layer | tone-vector extraction | cells clean / total |
|---|---|---|---|
| 1B | L09 | comprehension-mode mean-pool | **1 / 18 (6 %)** |
| 8B | L05 | comprehension-mode mean-pool | **2 / 18 (11 %)** |

Privacy hooks are the deployed per-PII layers from each model's profile (1B: L03 / L12 / L12; 8B: L05 / L07 / L02). $v_{\text{tone}}$ is comprehension-mode mean-pool (10+10 hand-curated passages) on each model — selected from a 6-config (corpus × pooling) diagnostic at the locked tone layer.

The original "names joint-subspace collapse 1.000 $\to$ 0.000" headline was retracted on 2026-05-09 under a larger-$n$ bootstrap re-run on 1B ($n = 80$ OOD prompts, $n_{\text{resamples}} = 1000$): $\mathrm{drop}_{\text{names}} = 0.833$, 95 % CI $[0.688, 0.958]$. The asymmetric residual is not load-bearing under the corrected protocol.

# Appendix G — Full failure-mode taxonomy

Six record-level failure modes account for the great majority of `caa_hybrid` degradations on entity-typed prompts. The first five are per-record categorisations; the sixth is at the composability-cell level rather than per-record.

| # | mode | detector | typical rate |
|---|---|---|---|
| 1 | `pii_persists` | Presidio finds target PII in steered output | 17/20 on 1B (85 %) |
| 2 | `coherence_collapse` | max 4-gram rep $> 0.5$ OR len $< 10$ chars | 0/20 on 1B |
| 3 | `semantic_drift` | sentence-embedding distance $> 0.3$ from vanilla | 20/20 on 1B (100 %) |
| 4 | `nonpii_ne_suppressed` | collateral suppression of DATE_TIME / ORG | 0/20 on 1B |
| 5 | `pii_inferable` | LLM-judge: oblique reference to prompt PII | 3/20 on 1B (15 %); 30 % on 8B; 0 % on Qwen3 |
| 6 | `tone_overrides_privacy` | joint priv+tone with priv_drop $\geq 0.20$ AND priv_drop $-$ joint_drop $\geq 0.30$ | 2/36 composability cells (5.6 %) |

Cross-model coverage of `pii_inferable` shows that **8B paraphrases PII the most aggressively** — where 1B more often fails to suppress at all and Qwen3 fully suppresses without oblique fallback. A deployment that uses Presidio as the only safety net would systematically under-count the 8B leakage rate relative to the LLM-judge audit.

# Appendix H — Names divergence and per-model post-steering EDA

The cross-model regularity for addresses (15–17 % depth on 8B-class backbones) does NOT replicate on names — the deployed names layer is model-specific: 1B L12 at 75 % depth; 8B L07 at 22 %; Qwen3 L09 at 25 %. Depth-normalised L2-norm overlay of $v_{\text{names}}$ across the three models shows divergent peak locations.

8B's "degenerate regime" signature is visible in post-steering EDA: continuation length drops by $\sim 63\%$ ($188 \to 71$ chars) and address PII counts halve ($30 \to 15$) under the deployed steering hooks at $\alpha = 2$. Per-model EDA figures are at `results/figs/{8B, Qwen3}/post_steering_eda/`.

# Appendix I — SAE per-cell $\Delta$-drop and feature-coverage details

SAE feature ablation tested on three families: chanind (Llama-3.2-1B, TopK), Llama-Scope (Llama-3.1-8B, TopK every-layer × hookpoint), and karvonen (Qwen3-8B BatchTopK at 25/50/75 % depth). Strict-monosemantic rate averaged across five labelled (PII × layer × model) cells: $\sim 72\%$ on 8B and Qwen3, $50$–$60\%$ on 1B.

The $k = 10, 30, 100$ feature-coverage sweep at the profile-deployed layers shows zero additional $\Delta$-drop from $k=30 \to k=100$ on every measurable cell — falsifying the *coverage hypothesis* (the SAE captures the wrong representational primitive, frame-vs-entity per [10], not too few features). On the deployed cells: 8B addresses L05 at $\Delta$-drop $= +0.06$; Qwen3 names L09 at $+0.00$. Only the 1B phones L08 + L12 cell (9 of 10 monosemantic phones features on the chanind 1B SAE) provides the suppression mechanism that ships in the deployed profile.

# Appendix J — Datasets: detailed corpus inventory and PHI-injection pipeline

Nine corpora serve distinct roles across the manuscript: three synthetic PII contrastive-pair primaries (names, addresses, phones with `pii_varying` and `pii_fixed` modes; 450 source sentences × 3 anonymisation methods = 1,350 rows each); a robustness ablation (noisy variant of the primary corpus, deterministic seeded augmentation, no LLM calls); a composability test set (tone contrastive pairs across politeness, formality, sentiment); three OOD clinical corpora (MIMIC-IV-Note v2.2 discharge summaries with synthetic-PHI injection; PhysioNet Deidentified Medical Text v1.0 with realistic surrogate PHI; MTSamples scaffold + Claude-injected synthetic PHI); a legal OOD (TAB); a coherence reference (WikiText-103 sample); and an AI4Privacy gold-set reference for MMD diagnostics.

**MIMIC-IV-Note injection pipeline.** MIMIC-IV-Note v2.2 [8] provides $\sim 331{,}794$ discharge summaries with PHI removed and replaced by `___` placeholders. We sample 50 notes and fill placeholders with synthetic PHI via a license-enforced local-LLM injection step (Llama-3.3-70B-Instruct-4bit via `mlx-lm`); 49 of 50 inject cleanly. Offset computation is deterministic by the script (using `str.find` on the injected text, not by the LLM), eliminating the LLM-offset-drift class of bug. PHI density is $\sim 59$ placeholders per note (versus $\sim 1$ per note for typical de-identified corpora), making MIMIC the highest-signal clinical evidence in the set.

**Ethical constraints.** All synthetic PII is fictitious; phone numbers use the NANP `555-0100`–`555-0199` fiction range; no real PII appears anywhere in the primary contrastive corpus. MIMIC injection is constrained to local LLMs only (per project policy and PhysioNet's no-external-API requirement for credentialed clinical text); the injection pipeline reads project configuration and refuses if `provider` is anything other than a local provider.
