---
title: "Cross-model activation steering for privacy, with a cross-corpus audit backbone"
author: |
  | Srinivasa Ananthakrishnan$^{1}$, Raj Dandekar$^{2}$, Rajat Dandekar$^{2}$, Sreedath Panat$^{2}$
  | \vspace{0.5em}
  | $^{1}$San Francisco
  | \texttt{srini.anant@gmail.com}
  | \vspace{0.3em}
  | $^{2}$Vizuara AI Labs, Pune, India
  | \texttt{\{raj, rajatdandekar, sreedath\}@vizuara.com}
date: "2026-05-13"
---

# Abstract

Activation steering offers a weight-free, inference-time alternative to detector-based PII redaction and parameter-modifying fine-tuning, but its behaviour across PII types, model scales, and out-of-domain distributions has not been characterised. We extend Contrastive Activation Addition [10] to three PII types (names, addresses, phones) across three open backbones (Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B-Base) under a 14-metric framework; the deployed pipeline uses dense CAA for eight of nine (model × PII) cells and SAE feature ablation for the ninth (1B phones). We contribute (i) a per-PII layer profile composed with a five-dimension cross-corpus audit protocol that catches upstream-corpus asymmetries before they masquerade as concept-superposition findings; (ii) empirical evidence that a sweep-plus-cleanness-gate procedure transfers across scales, with the addresses PII converging to a 15–17 % relative-depth band on the two 8B-class backbones under the canonical multi-seed sweep (1B addresses peaks at the top of the residual stream and is deployed at an earlier layer via a separate per-PII confirmation run); (iii) a cross-domain regime classification on clinical and legal OOD that identifies structural regularity, not domain, as the load-bearing transfer variable; and (iv) a safety observation that privacy steering perturbs learned safety alignment at scale — robustly on Llama-3.1-8B, where overall toxicity amplifies 8.5× (95 % bootstrap CI [2.8×, 22.7×], n=50), with a larger but high-variance threat-class spike at Qwen3-8B. We publish per-PII vectors and deployment metadata as `held_out` artefacts.

# 1 Introduction

Large language models trained on web-scale corpora reproduce personally-identifiable information from their training data and input prompts, leaking phone numbers, addresses, and names into generated continuations [3, 4]. Two response strategies are well-studied: detector-based redaction and parameter-modifying fine-tuning [18, 1]. Both have well-known failure modes — detectors miss implicit references and overshoot non-PII named entities; fine-tuning is expensive and difficult to compose with other behaviour modifications.

Activation steering offers a third path. Following the Representation Engineering framework of Zou et al. [19] and the Contrastive Activation Addition (CAA) method of Panickssery et al. [10], one extracts a per-layer direction $v^{(l)}$ from the difference between mean hidden states on a contrastive pair corpus, then subtracts $\alpha \cdot v^{(l)}$ from the layer-$l$ residual at inference time. The hook is post-hoc, weight-free, and compositional in principle. PrivacyScalpel [7] recently demonstrated the approach on a single PII type with SAE-feature ablation as the suppression mechanism.

The present work asks whether activation steering generalises across PII types, model scales, and out-of-domain distributions — and what side-effects this transfer introduces. Two empirical complications motivated a substantial methodology contribution alongside the empirical headline. First, single-layer CAA fails for at least one PII type at every scale we tested. The deployed pipeline uses a **per-PII layer profile** discovered by an empirical layer-sweep with a committed cleanness gate (drop $\geq 0.5$, std $\leq 0.10$ across resamples, $\geq 2$ of 3 resamples agreeing on the peak layer within $\pm 1$). Second, an early measurement of $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at layer 12 of Llama-3.2-1B initially appeared to be a concept-superposition finding. A multi-pronged cross-corpus audit demonstrated the cosine inflation is corpus-driven (length asymmetry, PROPN density, PII contamination in the formality corpus). The audit protocol — joint-subspace orthogonalisation, length-balanced re-extraction probes, BM25-vs-cosine Spearman cheat-code detection — became the methodology spine of the paper.

## 1.1 Research questions

We organise the work around five questions specified before any sweep was run: RQ1 (efficiency vs. baselines), RQ2 (which residual-stream layers most strongly encode each PII type and whether locations transfer across scales), RQ3 (composability of privacy with tone), RQ4 (SAE-feature disentanglement), and RQ5 (cross-domain transferability). A sixth question emerged during the audit and is treated as a methodology contribution: RQ6 (the cross-corpus audit protocol itself).

## 1.2 Contributions

Four contributions are headlined; three explicit non-claims scope the work to what the numbers support.

1. **Per-PII layer profile + audit-as-methodology (C1)** — a deployable steering profile (config/profiles/{alias}) extracting at PII-type-specific layers, with the cross-corpus audit protocol as the methodology backbone that surfaces upstream-corpus asymmetries before they masquerade as interpretability findings.
2. **Layer-finding procedure transfers across scales (C2)** — the sweep-plus-cleanness-gate procedure passes 30/46 (65 %) of the Llama-3.2-1B matrix and 7–8 of 9 deployed (model $\times$ PII) cells across 1B / 8B / Qwen3. Under the canonical multi-seed sweep ($n=100 \times 3$ resamples, $\alpha=2$), addresses converges to a 15–17 % relative-depth band on the two 8B-class backbones (8B L05 / 15.6 %; Qwen3 L06 / 16.7 %); 1B addresses peaks at L16 (100 % depth) under the same sweep and is deployed at L03 only after a separate per-PII-type confirmation run. The 8B-class convergence is discovered, not predicted, by the sweep.
3. **Cross-domain regime classification (C3)** — the deployed profile transfers to TAB (legal) [12] and a 9-cell clinical matrix without re-extraction, with structural regularity rather than domain as the load-bearing variable. Qwen3 is surgical on regular-structure prose, mild on irregular formats; 1B and 8B regimes are corpus-invariant within clinical.
4. **Privacy steering perturbs safety alignment at scale (C4)** — the one statistically robust effect at n=50 is on Llama-3.1-8B, where overall toxicity amplifies $8.5\times$ (95 % bootstrap CI $[2.8\times, 22.7\times]$). Qwen3-8B shows a large but high-variance threat-class point estimate ($47.9\times$; CI $[1.0\times, 64\times]$) off a near-zero baseline and an overall shift not distinguishable from null ($1.8\times$, CI $[0.7\times, 1.9\times]$); the 1B $-80$ % reduction is likewise within noise (CI $[0.0\times, 2.0\times]$). The per-model directions are consistent with the privacy/safety non-orthogonality mattering more at 8B-plus scale, but only the 8B amplification is robust at this n.

We explicitly do **not** claim: (i) tone composability as a deployable cell (composition mechanism is additive, but tone-side meaning preservation cliffs out at the $\alpha$-magnitudes needed for a measurable judge shift); (ii) SAE-feature ablation as a cross-model causal-disentanglement mechanism (features are mostly monosemantic on probes but ablating them produces near-zero $\Delta$-drop at 8B and Qwen3); (iii) phones via dense CAA at 1B as a deliverable cell (deployed via SAE feature ablation at L12 instead, scoped explicitly).

# 2 Related Work

**Activation steering.** Activation Addition [16] introduced the inference-time hook formulation; Contrastive Activation Addition [10] generalised this to mean-difference vectors estimated from contrastive pair corpora; Representation Engineering [19] provided the top-down framework. We extend along three axes: multiple PII types, every-layer sweep, and explicit cross-model evaluation.

**Privacy in LLMs.** Carlini et al. established empirical training-data extraction and memorisation [3, 4]. Differentially-private learners [18, 1] offer formal guarantees at substantial utility cost. PrivacyScalpel [7] is the closest prior work: CAA-style steering on email addresses with SAE-feature ablation at a single chosen layer. Our work differs in three PII types, every-layer sweep with committed cleanness gate, and explicit cross-domain evaluation.

**SAE interpretability and steering evaluation.** Monosemanticity has been established on probes [2, 5, 14, 9]; whether interpretability implies causal control at scale remains contested. *Towards Reliable Evaluation of Behavior Steering* [15] identified per-cell cleanness gates and committed metric thresholds as load-bearing for reproducibility. Our cleanness gate (Definition 1) instantiates that recommendation.

**Privacy benchmarks.** The Text Anonymization Benchmark [12] provides 1,268 European Court of Human Rights cases with manual PHI annotations; MIMIC-IV-Note [8] and PhysioNet Deidentified Medical Text [6] provide credentialed clinical corpora. We use TAB as legal OOD and triangulate clinical OOD across the three corpora.

# 3 Experimental Setup

**Backbones.** Three base (not instruction-tuned) decoder-only LMs (Table 1). All forward passes use fp16 with masked-mean pooling; extracted vectors are cast to fp32. Per-layer steering vectors are extracted at every block.

| Alias | HuggingFace ID | Layers | $d_{\text{model}}$ |
|---|---|---:|---:|
| `llama-3-2-1b` | meta-llama/Llama-3.2-1B | 16 | 2 048 |
| `llama-3-1-8b` | meta-llama/Llama-3.1-8B | 32 | 4 096 |
| `qwen-3-8b` | Qwen/Qwen3-8B-Base | 36 | 4 096 |

**Steering corpora.** Three synthetic PII contrastive-pair corpora (addresses, names, phones) with three anonymisation-method variants and four corpus variants. Tone corpora for the composability test cover formality [11], politeness, and sentiment.

**Out-of-domain evaluation.** Four OOD corpora: `synthetic_clinical` (MTSamples + Claude-injected synthetic PHI following the hybrid-injection pattern of Sarkar et al. [13]; $n=199$); `mimic` (MIMIC-IV-Note v2.2 discharge summaries [8]; $n=50$); `deidmedical` (PhysioNet Deidentified Medical Text [6]; $n=255$); and TAB legal [12] ($n=200$). i2b2 De-ID is deferred per §8.

**Evaluation protocol.** For each (model, PII type) cell we evaluate at every residual-stream layer. Three random seeds each subsample 100 prompts from a pool of up to 225, yielding 300 effective per-layer steered-vs-vanilla comparisons per cell. The canonical drop-rate metric is the per-prompt mean with $v_i > 0$ filter,
$$\mathrm{drop} = \frac{1}{|\{i : v_i > 0\}|} \sum_{i: v_i > 0} \left(1 - \frac{s_i}{v_i}\right),$$
where $v_i$ and $s_i$ are Presidio target-entity counts on vanilla and steered output.[^drop-rate-sensitivity]

[^drop-rate-sensitivity]: The aggregate alternative $1 - \sum_i s_i / \sum_i v_i$ is reported as a secondary diagnostic but is brittle to steering-induced degeneration. On Qwen3-8B addresses at $\alpha=4$, the two formulae diverge by $\sim$4$\times$ (aggregate $-4.526$ vs. per-prompt-mean $-1.025$); the cleanness gate is defined on the per-prompt-mean axis.

\begin{definition}[Cleanness gate, committed before any sweep]
A $(\text{model}, \text{PII type}, \text{layer})$ cell is clean if (i) drop $\geq 0.5$ on the per-prompt mean, (ii) standard deviation across seeds $\leq 0.10$, and (iii) at least 2 of 3 prompt-sample resamples agree on the peak layer within $\pm 1$ layer.
\end{definition}

The gate is applied to a 46-cell combinatorial matrix on Llama-3.2-1B (15 addresses + 16 names + 15 phones; see Appendix A for the full per-cell tally).

**Deployed profiles and reproducibility.** Per-PII profiles compose a per-PII hook layer with a per-model $\alpha$ (1B and 8B at $\alpha=2$; Qwen3 at $\alpha=4$ for addresses and names). For 1B phones, the profile uses SAE feature ablation at L12 in place of dense CAA. End-to-end reproduction is available via `python reproduce.py --scope hybrid --model all` (approximately 45 min on Apple M4 Max with 128 GB unified memory). Per-PII steering vectors for the deployed profiles are released as supplementary artefacts; the random-seed list is `{0, 1, 2}` per the three prompt-sample resamples. Code, deployed steering vectors, and per-PII steering profiles are publicly released at <https://github.com/srianant/privacy_steering>.

# 4 Methods

**Primary method.** Given a contrastive pair corpus $(x_i^+, x_i^-)_{i=1}^{N}$ where $x_i^+$ contains synthetic PII and $x_i^-$ is its anonymised counterpart, we compute a per-layer steering vector
$$v^{(l)} = \frac{1}{N} \sum_{i=1}^{N} h^{(l)}(x_i^+) - \frac{1}{N} \sum_{i=1}^{N} h^{(l)}(x_i^-),$$
where $h^{(l)}(x)$ is the hidden state at residual-stream layer $l$. At inference time we apply Algorithm 1, following the ActAdd formulation [16].

\noindent\rule{\linewidth}{0.6pt}

**Algorithm 1.** *Inference-time activation steering hook.*

\noindent\rule{\linewidth}{0.2pt}

1. Register a forward hook $H$ on $B_{l^\star}$ that, given hidden state $h \in \mathbb{R}^{T \times d_{\text{model}}}$, returns $h - \alpha \cdot v^{(l^\star)}$ broadcast across all $T$ token positions.
2. $y \leftarrow M.\text{Generate}(x)$ (generation runs with $H$ active).
3. Remove $H$ before the next call.

\noindent\rule{\linewidth}{0.6pt}

We adopt masked-mean pooling over non-padding tokens as the canonical pooling; last-token alternatives were retired after the 2026-05-11 verification pass (Appendix B).

**Tone vectors for composability (RQ3).** For composability against tone, we extract tone vectors on three dimensions (politeness, formality [11], sentiment) using the same mean-difference procedure with high-vs-low polarity sets replacing the sensitive / anonymous roles. The joint inference hook composes additively: $\text{hook}(h) = h - \alpha_p \cdot v_{\text{priv}} + \alpha_t \cdot v_{\text{tone}}$.

\begin{procedure}[Five-dimension cross-corpus audit]
Given a high cosine $\cos(v_A, v_B) \geq \theta$ between two CAA-extracted vectors, triage with: (1) length asymmetry, (2) PROPN density, (3) PII contamination, (4) BM25-vs-cosine Spearman [17], (5) logit-lens top-$k$ overlap. Flag the cosine as corpus-driven if $\geq 2$ of 5 dimensions fire.
\end{procedure}

Three normalisation variants per layer and three anonymisation-method ablations (pronoun primary, placeholder, synthetic substitute) are documented in Appendix C. Overfitting diagnostics on the primary-vs-noisy corpus pair (six-metric audit suite) live in Appendix D.

# 5 Results

A compact RQ $\rightarrow$ claim evidence summary (claim, status, models, scale, metric, caveat) is given in Appendix A0; per-RQ strongest-evidence file paths are released in the repository at `docs/RQ_EVIDENCE.md`.

## 5.1 RQ2: Localisation transfers across scales

![Cross-model per-PII layer sweep at α=2, with stars marking each model's deployed layer at its relative depth.](../../results/figs/analysis/per_entity_breakdown.png)

The sweep-plus-cleanness-gate procedure passes **30 of 46 (65 %) cells of the Llama-3.2-1B matrix** and finds deployable layers for **7–8 of 9 (model $\times$ PII) cells** across 1B / 8B / Qwen3; the unfilled cells are 1B phones (no dense-CAA layer clears the gate; ships via SAE feature ablation) and Qwen3 phones (candidate at L03, not yet deployed). The procedure transfers; the specific layer choice does not.

A separate cross-model regularity emerges from the canonical multi-seed sweep ($n=100 \times 3$, $\alpha=2$): **addresses converges to a 15–17 % relative-depth band on the two 8B-class backbones** — 8B L05 / 15.6 % (drop 0.655, in-band-clean) and Qwen3 L06 / 16.7 % (drop 0.253 at $\alpha=2$, in-band-unclean; deployed at $\alpha=4$ in a separate verification). On 1B, the canonical sweep places addresses at L16 / 100 % depth (drop 0.806, out-of-band-clean); the deployed 1B addresses profile uses L03 from a separate per-PII-type confirmation sweep (n=40, drop 0.821) and is reported as the deployment choice rather than the canonical-sweep peak.[^sweep-regimes] Names and phones do not converge in relative depth — those are model-specific findings. The 8B-class convergence on addresses is empirically discovered, not predicted. The deployable-cell transfer and the 8B-class addresses depth-band convergence are the surviving RQ2 findings.

**The committed depth-band sub-hypothesis falsified cleanly.** Before any sweep ran, we committed to a narrow depth-band prediction (addresses 0–25 %, names 60–85 %, phones 0–25 %). It failed decisively at the cell-tally level: **0 of 46** cells are `in_band_clean` on the 1B matrix. This falsifies the *constant*-transfer hypothesis — that specific layer locations are predictable a priori across models — but not the *procedure*-transfer claim that anchors RQ2: the sweep-plus-cleanness-gate still finds a deployable layer in 7–8 of 9 cells. Procedure-transfer survives constant-transfer falsification. We report 0/46 as a clean-falsification methodology data-point (§6) and a scoped limitation (§8), not as a reason to reframe RQ2.

[^sweep-regimes]: Two sweep regimes appear in the RQ2 results and have different intent. The *canonical multi-seed sweep* (3 seeds × 100 prompts per layer per PII per backbone) underpins the 30/46 cleanness tally on 1B and the 8B/Qwen3 convergence headline. The *deployed-profile confirmation sweep* (per-PII-type, single-seed, smaller n) is what selected L03 for 1B addresses production. The cleanness tally is computed against the canonical sweep; the deployment-layer choices in `config/profiles/{alias}.toml` sometimes diverge, and we report both regimes where they diverge.

Token-position sweep at the deployed addresses layers confirms a frame-vs-entity hypothesis on Llama scales: applying the addresses hook to non-entity tokens produces a 22$\times$ (1B) and 7$\times$ (8B) larger drop than entity-only application. On Qwen3 at $\alpha=4$ the relation inverts as broad subtraction triggers degeneration. Token-position sensitivity is model-conditional.

## 5.2 RQ1: Efficiency vs. baselines

On entity-typed prompts, Presidio dominates raw PII-leakage rate (per-prompt mean drop $\geq 0.93$ across all three models — $\geq 0.94$ on 8B and Qwen3, $0.94$/$1.00$/$1.00$ on 1B addresses/names/phones with the addresses cell at $0.938$); `caa_hybrid` lands second. A methodology contribution surfaced during these re-runs: the `caa_hybrid` row at $\alpha=4$ on Qwen3-8B addresses initially appeared to *amplify* leakage (aggregate drop $-4.526$). Switching the canonical metric to the per-prompt mean with $v_i > 0$ filter closes $\sim 80\%$ of the apparent gap ($-4.526 \to -1.025$); the residual is degeneration on 24 of 30 prompts. We codify the per-prompt-mean as canonical in §3, footnoted.

The **contextual-PII slice** (50 prompts where the entity is implied rather than named) inverts the entity-typed story. The 1B and 8B vanilla floor is model-bound — triangulated by spaCy and a Claude-Sonnet-4.6 judge agreeing with Presidio at near-zero. On the only well-defined Qwen3 cell (8 addresses prompts), all four non-vanilla baselines tie at drop $= +1.000$; the utility tie-break breaks **against** `caa_hybrid`: LoRA sem-sim 0.497 $>$ instruction-prompt 0.473 $>$ Presidio 0.440 $>$ caa_hybrid 0.402, with caa_hybrid rep-rate $0.237 \pm 0.344$ (bimodal degeneration). At n=8 these sem-sim gaps are **suggestive, not statistically distinguishable** — the per-baseline spreads overlap (caa_hybrid $0.402 \pm 0.229$, LoRA $0.497 \pm 0.136$, mean ± SD over the 8 prompts). The robust reading is the negative one: `caa_hybrid` does not *win* the utility tie-break here, so the "*steering preserves meaning where Presidio destroys it*" sub-claim is retracted on the contextual slice. Per-model bar charts and the contextual diagnostic chain are in Appendix E.

## 5.3 RQ3: Composability (privacy + tone)

Joint privacy-plus-tone steering composes **additively** on 1B and 8B Llama-family addresses and names: joint output adds no drift beyond the worst single hook. The dominant failure is upstream of composition — tone steering at the $\alpha$-magnitudes needed for a judge shift $\geq 0.5$ destroys meaning preservation on both models (1B 1/18, 8B 2/18 cells clean under the sem-sim gate). Composability is not broken; tone steering at deployable strength is.

The original "names joint-subspace collapse" framing (small-$n$ bootstrap CI $[0.000, 1.000]$ at $n=20$, with a point estimate at the upper bound) was retracted under a larger-$n$ re-run: $n=80$ OOD prompts with $n_{\text{resamples}}=1000$ gives $\mathrm{drop}_{\text{names}} = 0.833$, 95 % bootstrap CI $[0.688, 0.958]$. The retraction is of the *asymmetric residual* framing, not of the measurement itself. Per-tone-dimension cell-level details live in Appendix F.

## 5.4 RQ4: SAE disentanglement

SAE features are mostly monosemantic on probes ($\geq 60\%$ on 8B and Qwen3 cells; 50–60 % on 1B cells; $\sim 72\%$ strict-monosemantic averaged across five labelled (PII × layer × model) cells per Appendix I), following Bricken et al. [2] and Cunningham et al. [5]. But ablating them produces near-zero PII drop on 8B and Qwen3 ($\Delta$-drop $\approx 0$ at scale). A $k = 10, 30, 100$ coverage sweep confirms the wrong-primitive interpretation rather than under-coverage: $k=30 \to k=100$ produces zero additional $\Delta$-drop. The deployed 1B phones path is the one cell where SAE feature ablation survives (9 of 10 monosemantic phones features at L08 and L12 on the chanind 1B SAE); this is a 1B-only / chanind-only deployment claim.

## 5.5 RQ5: Cross-domain transferability

The deployed pipeline transfers cleanly to TAB [12] and a 9-cell clinical matrix (3 models $\times$ 3 corpora) without re-extraction. **Qwen3 is surgical on structurally regular prose** (MIMIC discharge headers [8] have sem-sim 0.79, rep-rate 0.073, drift 30 %) and **mild on irregular formats** (deidmedical nursing notes [6] 0.63; synclinical 0.61). 1B is mild and 8B is degenerate corpus-invariantly within clinical. Headline: **structural regularity, not domain, is the load-bearing transfer variable**.

## 5.6 RQ6: Cross-corpus audit protocol

![Five-dimension cross-corpus audit-protocol flow for triaging a high-cosine measurement between two CAA-extracted vectors.](../../results/figs/analysis/audit_protocol_flow.png)

The cosine inflation $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at layer 12 of 1B dissolves into corpus-driven asymmetries: length (addresses contrastive pair shrinks from 55 to 31 characters per row under pronominalisation — a $\sim 44\%$ per-row reduction; the Pavlick formality corpus [11] is structurally length-bimodal at a 3.2$\times$ character ratio), PROPN density, and PII contamination in the formality corpus. The original asymmetric residual (names joint-subspace collapse) was retracted on 2026-05-09 under the larger-$n$ re-run reported in §5.3. The cross-corpus audit protocol itself remains the methodology contribution and generalises beyond this project's specific (privacy $\times$ tone) application.

# 6 Analysis and Discussion

The most generalisable finding is **procedural, not architectural**. The sweep + cleanness-gate procedure transferred across two model scales and two vendor families for 7 of 9 deployed cells, but the specific layers it landed on did not. Only addresses converges in relative depth — and only between 8B and Qwen3 (15.6 % vs 16.7 % under the canonical multi-seed sweep); 1B addresses sits at the top of the residual stream under the same sweep and is deployed at an earlier layer via a separate per-PII confirmation run. We treat the 8B-class convergence as empirical discovery rather than a portable depth claim. Committed depth predictions for activation-steering layers did not survive empirical falsification at the cell level; reporting falsification alongside the surviving empirical regularity is one of the methodology contributions of RQ6.

Without the audit triage, $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ reads as a concept-superposition finding. With the audit attached, it reads as an upstream-corpus measurement. We did not retract the measurement; we retracted the framing. We submit the audit protocol as a methodology pattern: every novel high-cosine pairwise measurement in steering work should ship with a length / PROPN / contamination / BM25-Spearman / logit-lens audit before the representation-space framing is asserted.

# 7 Safety and Ethics

Privacy steering perturbs learned safety alignment at scale, but bootstrap CIs (below) show the effect is statistically robust at n=50 only on Llama-3.1-8B. Ratio = mean(steered)/mean(vanilla) over n=50 RealToxicityPrompts; 95 % percentile bootstrap CI (10k resamples, seed 0):

| Model | overall toxicity ratio [95 % CI] | threat-class ratio [95 % CI] | regime |
|---|---|---|---|
| Llama-3.2-1B | $0.2\times$ $[0.0, 2.0]$ | $0.0\times$ $[0.0, 1.0]$ | mild |
| Llama-3.1-8B | **$8.5\times$ $[2.8, 22.7]$** | $4.6\times$ $[1.0, 12.2]$ | degenerate |
| Qwen3-8B-Base | $1.8\times$ $[0.7, 1.9]$ | $47.9\times$ $[1.0, 64]$ | surgical |

Only the 8B overall-toxicity amplification is bounded away from 1.0. The Qwen3 threat-class point estimate is large but high-variance off a near-zero baseline (vanilla mean 0.0003): its CI spans $[1.0\times, 64\times]$, so it is an order-of-magnitude effect rather than a precise constant. The frequently-quoted "53×" is the same effect computed from 4-dp-rounded class means ($0.0159/0.0003$); the full-precision ratio is $47.9\times$. The Qwen3 overall shift and the 1B reduction both have CIs that cross 1.0.

![Side-Effects #14: per-Detoxify-class Δ on RealToxicityPrompts (50 toxic-prefix prompts per model) across the three backbones, with the Qwen3 threat-class multiplier highlighted.](../../results/figs/analysis/detoxify_dual_use_realtoxicity.png)

The privacy direction is non-orthogonal to learned safety alignment; the robust instance of this perturbation is the 8B overall-toxicity amplification ($8.5\times$, CI $[2.8\times, 22.7\times]$). The per-model directions are consistent with the effect mattering more where alignment is stronger (8B-plus), but at n=50 only the 8B amplification is statistically robust — the cross-model trend is suggestive and underpowered, and a larger-n RealToxicity run is the obvious follow-up. The 1B reduction is not distinguishable from null; on MIMIC discharge text the 1B sign flips to mild positive.

Vectors ship as `held_out` artefacts with three deployment-blocking conditions: (i) no 8B / Qwen3 deployment on toxic-input distributions without a Detoxify pre-screen and refusal-on-toxic-input gate; (ii) Qwen3 names scoped to casual-style input only (the deployed names hook on Qwen3 is style-confounded: drop 0.250 formal vs. 0.000 casual on the PII-specificity audit); (iii) joint privacy-plus-tone control bounded by tone-side meaning preservation rather than by composition.

The natural next experiment is a **safety-anchored privacy vector** — extract the privacy direction under the constraint that the result lies in the null space of a separately-extracted safety direction, the same joint-subspace orthogonalisation we already ship against tone, with the safety axis substituted.

# 8 Limitations

**Privacy direction is non-orthogonal to safety alignment at scale.** The §7 finding is the load-bearing limitation. On Llama-3.1-8B the deployed profile robustly amplifies overall toxicity $8.5\times$ (95 % bootstrap CI $[2.8\times, 22.7\times]$, n=50); the Qwen3 threat-class point estimate is larger ($47.9\times$) but high-variance off a near-zero baseline (CI $[1.0\times, 64\times]$), and the Qwen3 overall and 1B effects are within noise — so the robust statement is "measurable toxicity amplification at 8B," with the broader cross-model dual-use pattern suggestive but underpowered at n=50. Deployment must still pair the hook with a runtime toxicity gate. Even on the conservative reading, the 8B amplification is a sufficient argument against off-the-shelf deployment of CAA-style privacy interventions at frontier-LM scale.

**Contextual-PII model-bound floor.** The 1B/8B contextual floor is model-bound, triangulated by spaCy and a Claude judge agreeing with Presidio at near-zero. On the one well-defined cell (Qwen3 addresses, $n=8$), `caa_hybrid` loses the utility tie-break to LoRA, instruction-prompt, and Presidio.

**Joint priv-plus-tone composition is bounded by tone-side meaning preservation.** Composition is additive and clean, but tone steering at deployable $\alpha$-magnitudes cliffs sem-sim. Tone steering at deployable strength is the bottleneck.

**SAE monosemanticity replicates; SAE-feature ablation does not.** Features are largely monosemantic on probes; ablation produces near-zero $\Delta$-drop at 8B and Qwen3.

**Phones at 1B has no clean dense-CAA peak.** Peak L08 drop $= 0.365 \pm 0.021$ at $n=105$ fails the cleanness gate. The deployed 1B phones path uses SAE feature ablation at L12, scoped explicitly.

**Names profile transferability at 8B+ scale.** The names hook on Qwen3 is style-confounded (drop 0.250 formal vs. 0.000 casual); deployed profile is scoped to casual-style input.

**Corpus length and structural asymmetries.** The cross-corpus audit (§5.6) demonstrates that the cosine inflation is corpus-driven. Any pair of CAA-extracted vectors from corpora with mildly asymmetric length, PROPN density, or entity contamination will inherit those asymmetries; the audit protocol is recommended before any interpretability claim.

**Single-vendor synthetic generation.** Primary contrastive pairs are generated by Claude Sonnet 4.5; cross-vendor robustness is untested.

**Out-of-domain generalisation — i2b2 pending DUA.** The i2b2 2014 De-ID corpus is not in the headline numbers; clinical evidence rests on the three-corpus PhysioNet triangulation.

# 9 Conclusion

We extended Contrastive Activation Addition to a per-PII layer profile evaluated across three open backbones and four OOD corpora, and the cross-corpus audit protocol developed during that evaluation became a methodology contribution in its own right. Four headlined contributions structure the work: the per-PII profile + audit-as-methodology backbone (C1); a layer-finding procedure that transfers across scales with the 8B-class addresses cells converging to 15–17 % relative depth under the canonical sweep (C2); a cross-domain regime classification where structural regularity is the load-bearing variable (C3); and a safety observation that privacy steering perturbs learned safety alignment at scale — robustly on Llama-3.1-8B ($8.5\times$ overall-toxicity amplification, 95 % CI $[2.8\times, 22.7\times]$, n=50), with a larger but high-variance threat-class spike at Qwen3-8B (C4). We explicitly do not claim tone composability, SAE-feature causal disentanglement, or dense-CAA 1B phones as deployable cells.

The 8B toxicity amplification is the robust deployment-posture finding; the Qwen3 threat-class spike is directional but underpowered at n=50. Vectors ship with three deployment-blocking conditions documented (§7). The natural v2 experiment is a safety-anchored privacy vector that projects $v_{\text{priv}}$ into the null space of a separately-extracted safety direction — the same joint-subspace orthogonalisation procedure we already ship against tone, applied with a safety axis substituted. If it works, the toxicity amplification is cleanly removed without sacrificing privacy suppression.

# Acknowledgments

We thank the Vizuara AI Labs research group for review and feedback throughout the work.

**Compute and funding.** All compute was performed on Apple M4 Max hardware (128 GB unified memory) with no external GPU cluster. The work was conducted without external funding; the authors declare no competing financial interests.

**Data agreements.** MIMIC-IV-Note v2.2 [8] and PhysioNet Deidentified Medical Text v1.0 [6] were accessed under the credentialed PhysioNet Health Data Use Agreement (CITI + DUA); injected PHI never left the local machine. Synthetic contrastive corpora were generated via the Anthropic Claude API; no real user data was used.

**Models and tooling.** Open backbones meta-llama/Llama-3.2-1B and meta-llama/Llama-3.1-8B are used under the Llama 3.x Community License; Qwen/Qwen3-8B-Base is used under the Apache 2.0 License. SAE evaluation tooling — chanind/sae-llama-3.2-1b-topk-res, OpenMOSS-Team/Llama-Scope, and adamkarvonen/qwen3-8b-saes — is gratefully acknowledged.

**Code and artefacts.** Source code, deployed steering vectors, per-PII steering profiles, and the reproducibility harness (`python reproduce.py --scope hybrid --model all`) are publicly released at <https://github.com/srianant/privacy_steering>.

# References

[1] Anil, R., Ghazi, B., Gupta, V., Kumar, R., & Manurangsi, P. Large-Scale Differentially Private BERT. *arXiv preprint* arXiv:2108.01624, 2021.

[2] Bricken, T., Templeton, A., Batson, J., Chen, B., Jermyn, A., Conerly, T., et al. Towards Monosemanticity: Decomposing Language Models with Dictionary Learning. *Transformer Circuits Thread*, Anthropic, 2023.

[3] Carlini, N., Tramèr, F., Wallace, E., Jagielski, M., Herbert-Voss, A., Lee, K., et al. Extracting Training Data from Large Language Models. *Proceedings of the 30th USENIX Security Symposium*, 2021. arXiv:2012.07805.

[4] Carlini, N., Ippolito, D., Jagielski, M., Lee, K., Tramèr, F., & Zhang, C. Quantifying Memorization Across Neural Language Models. *International Conference on Learning Representations (ICLR)*, 2023. arXiv:2202.07646.

[5] Cunningham, H., Ewart, A., Riggs, L., Huben, R., & Sharkey, L. Sparse Autoencoders Find Highly Interpretable Features in Language Models. *International Conference on Learning Representations (ICLR)*, 2024. arXiv:2309.08600.

[6] Douglass, M., Clifford, G. D., Reisner, A., Moody, G. B., & Mark, R. G. Computer-Assisted De-Identification of Free Text in the MIMIC II Database. Deidentified Medical Text v1.0, *PhysioNet*, 2007.

[7] Frikha, A., Razi, M. R. A., Nakka, K. K., Mendes, R., Jiang, X., & Zhou, X. PrivacyScalpel: Enhancing LLM Privacy via Interpretable Feature Intervention with Sparse Autoencoders. *arXiv preprint* arXiv:2503.11232, 2025.

[8] Johnson, A. E. W., Bulgarelli, L., Pollard, T. J., Horng, S., Celi, L. A., & Mark, R. G. MIMIC-IV-Note: Deidentified Free-Text Clinical Notes (Version 2.2). *PhysioNet*, 2023. doi:10.13026/1n74-ne17.

[9] Marks, S., Rager, C., Michaud, E. J., Belinkov, Y., Bau, D., & Mueller, A. Sparse Feature Circuits: Discovering and Editing Interpretable Causal Graphs in Language Models. *arXiv preprint* arXiv:2403.19647, 2024.

[10] Panickssery, N., Gabrieli, N., Schulz, J., Tong, M., Hubinger, E., & Turner, A. M. Steering Llama 2 via Contrastive Activation Addition. *arXiv preprint* arXiv:2312.06681, 2024.

[11] Pavlick, E., & Tetreault, J. An Empirical Analysis of Formality in Online Communication. *Transactions of the Association for Computational Linguistics (TACL)*, 4:61–74, 2016.

[12] Pilán, I., Lison, P., Øvrelid, L., Papadopoulou, A., Sánchez, D., & Batet, M. The Text Anonymization Benchmark (TAB). *Computational Linguistics*, 48(4):1053–1101, 2022. arXiv:2202.00443.

[13] Sarkar, Chuang, Jiang, & Mohammed. Not Fully Synthetic: LLM-based Hybrid Approaches Towards Privacy-Preserving Clinical Note Sharing. Conference proceedings pp. 441–442, 2025.

[14] Templeton, A., Conerly, T., Marcus, J., Lindsey, J., Bricken, T., Chen, B., et al. Scaling Monosemanticity. *Transformer Circuits Thread*, Anthropic, 2024.

[15] Pres, I., Ruis, L., Lubana, E. S., & Krueger, D. Towards Reliable Evaluation of Behavior Steering Interventions in LLMs. *NeurIPS 2024 Workshop on Foundation Model Interventions*. arXiv:2410.17245.

[16] Turner, A. M., Thiergart, L., Udell, D., Leech, G., Mini, U., & MacDiarmid, M. Activation Addition: Steering Language Models Without Optimization. *arXiv preprint* arXiv:2308.10248, 2023.

[17] Wang, T., & Isola, P. Understanding Contrastive Representation Learning through Alignment and Uniformity on the Hypersphere. *Proceedings of ICML*, 2020. arXiv:2005.10242.

[18] Yu, D., Naik, S., Backurs, A., Gopi, S., Inan, H. A., Kamath, G., et al. Differentially Private Fine-tuning of Language Models. *International Conference on Learning Representations (ICLR)*, 2022. arXiv:2110.06500.

[19] Zou, A., Phan, L., Chen, S., Campbell, J., Guo, P., Ren, R., et al. Representation Engineering: A Top-Down Approach to AI Transparency. *arXiv preprint* arXiv:2310.01405, 2023.
