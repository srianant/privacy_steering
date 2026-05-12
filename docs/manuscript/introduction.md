# Introduction

Large language models trained on web-scale corpora reproduce personally-identifiable information from their training data and from their input prompts, leaking phone numbers, addresses, and names into generated continuations. Two response strategies are well-studied: detector-based redaction (Presidio and similar entity-typed NER pipelines) and parameter-modifying fine-tuning (LoRA on contrastive corpora, full-parameter detoxification, differential-privacy-aware training). Both have well-known failure modes — detectors miss implicit references and overshoot legitimate non-PII named entities; fine-tuning is expensive, distribution-coupled, and difficult to compose with other behaviour modifications such as tone control.

Activation steering offers a third path. Following the Representation Engineering framework of Zou et al. (2023) and the Contrastive Activation Addition (CAA) method of Panickssery et al. (2024), one extracts a per-layer direction $v^{(l)}$ from the difference between mean hidden states on a contrastive pair corpus, then subtracts $\alpha \cdot v^{(l)}$ from the layer-$l$ residual at inference time. The hook is post-hoc, weight-free, and compositional in principle. PrivacyScalpel (Faria et al. 2025) recently demonstrated the approach on a single PII type (email addresses) with SAE-feature ablation as the suppression mechanism.

The present work asks whether activation steering generalises across PII types, across model scales, and across out-of-domain distributions — and what side-effects this transfer introduces. We study three PII types (names, addresses, phones), three open backbones (Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B-Base) at two scales, and four out-of-domain evaluation corpora spanning clinical and legal text. Two empirical complications motivated a substantial methodology contribution alongside the empirical headline.

First, single-layer CAA fails for at least one PII type at every scale we tested (phones at 1B; varied at 8B and Qwen3). The deployed pipeline uses a **per-PII layer profile**: different PII types extract from and inject at different residual-stream layers, with α calibrated per model family. The layers are not predicted from prior theory; they are discovered by an empirical layer-sweep with a pre-registered cleanness gate (drop $\geq 0.5$, std $\leq 0.10$ across resamples, $\geq 2$ of 3 resamples agreeing on peak layer within $\pm 1$). The committed criteria are date-stamped before any sweep ran.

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
