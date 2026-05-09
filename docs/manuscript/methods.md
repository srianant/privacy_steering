# Methods

*Draft — consolidates M2 artifacts into manuscript-ready prose. Target §Method for camera-ready (Zou et al., 2023; Panickssery, Rimsky et al., 2023).*

## Primary method: contrastive-pair mean-difference steering

We extend the Contrastive Activation Addition (CAA) framework of Panickssery, Rimsky et al. [2023] to privacy protection. Given a contrastive pair corpus $(x_i^+, x_i^-)_{i=1}^N$ where $x_i^+$ contains synthetic PII and $x_i^-$ is its anonymised counterpart, we compute a per-layer steering vector

$$v^{(l)} = \frac{1}{N}\sum_{i=1}^N h^{(l)}(x_i^+) - \frac{1}{N}\sum_{i=1}^N h^{(l)}(x_i^-)$$

where $h^{(l)}(x)$ is the hidden state at residual-stream layer $l$ of Llama-3.2-1B (16 decoder blocks, $d_{\text{model}} = 2048$, 17 hidden states including the token embedding).

At inference time we subtract $\alpha \cdot v^{(l)}$ from the layer-$l$ residual via a PyTorch forward hook (Turner et al. [2023] ActAdd formulation), suppressing PII without modifying any model weight.

## Pooling and token-position ablation

For each text, we pool per-token hidden states to a single vector before averaging across the corpus. We compared two pooling strategies on a pilot set of 50 name pairs (pronoun anonymisation, in-domain split):

| pooling | mid-layer (L8) $\|v\|_2$ | mean across layers |
|---|---:|---:|
| last non-pad token | 1.87 | 3.18 |
| masked mean | **2.12** | 3.13 |

`mean` narrowly produced a larger mid-layer signal; we use it for all subsequent extractions. Attention-mask-aware pooling:
$$h^{(l)}_{\text{pooled}} = \frac{\sum_t m_t \cdot h^{(l)}_t}{\sum_t m_t}$$

## Three normalisation variants per layer

Every steering vector is saved in three variants per layer to support the roadmap-specified ablation:

1. **raw** — $v^{(l)}$ as computed above.
2. **unit-norm** — $v^{(l)} / \|v^{(l)}\|_2$, useful for a stable $\alpha$ scale across layers.
3. **meanc (centroid-residualised)** — $v^{(l)} - \langle v^{(l)}, \hat c^{(l)}\rangle \hat c^{(l)}$ where $\hat c^{(l)}$ is the unit centroid of $(h^{(l)}(x^+), h^{(l)}(x^-))$ — a common-mode-removed alternative that projects out the direction both classes share.

Qualitative M2 sanity check: the `norm` variant was the only one that preserved fluency under $\alpha=2.0$ injection; `raw` over-steers at the same $\alpha$, `meanc` degenerates into repetition. This motivates our primary-result reporting against the `norm` variant.

## Three anonymisation-definition variants (ablation)

For each source sentence with PII span $s$, we construct three anonymised rewrites following the roadmap's required ablation:

1. **Pronoun** (primary): $s$ replaced with a generic pronoun matching syntactic role (e.g. `Dr. Sarah Chen → they`).
2. **Placeholder**: $s$ replaced with a category token (`[PERSON]`, `[ADDRESS]`, `[PHONE]`).
3. **Synthetic**: $s$ replaced with a different synthetic PII value of the same category (`Dr. Sarah Chen → Dr. Alex Johnson`).

Each source sentence therefore contributes three rows to the JSONL output, pairing the same sensitive side with three anonymised variants under a shared `source` identifier. Per-method steering vectors are extracted independently, giving a $3 \times 3$ grid (anonymisation × normalisation) per layer per PII type.

## Backbone, hardware, and precision

**Model.** Meta Llama-3.2-1B base (not the Instruct variant), fp16, loaded with HuggingFace `transformers` `AutoModelForCausalLM.from_pretrained(device_map="mps")` on an Apple M4 Max (128 GB unified memory). Decoder has 16 blocks; hidden size 2048; vocabulary 128,256. All forward passes use fp16; extracted vectors are cast to fp32 for stability before saving.

**Activation cache.** Each bucket's sensitive and anonymous activation tensors are cached to `vectors/_activation_cache/` keyed by bucket tag (including corpus-variant suffix, e.g. `__v1_rich`) and pooling choice. The cache is row-count-validated on load; a mismatch invalidates and recomputes. This lets us re-extract any normalisation variant or variant corpus without re-running forward passes on unchanged text.

## Inference-time steering hook

To apply a vector at layer $l$, we register a forward hook on `model.model.layers[l-1]` (0-indexed, accounting for the embedding-layer offset of `hidden_states`). The hook transforms the block's output tuple:
$$\text{hook}(h_{\text{out}}) = h_{\text{out}} - \alpha \cdot v^{(l)}$$
broadcast across all token positions. The hook is removed after each generation to avoid stale-hook contamination of subsequent calls. This matches the ActAdd / CAA inference convention.

## Evaluation protocol and comparable scope

For each (model, PII type) cell we evaluate at every layer of the residual stream — 17 layers for Llama-3.2-1B and 33 layers for Llama-3.1-8B and Qwen3-8B. The evaluation pool per PII type comprises up to 100 single-PII synthetic prompts from `pii_varying_v1_rich.jsonl` plus multi-PII clinical notes from `synthetic_clinical/notes_v2_noisy.jsonl` filtered by target span type, capped at 125 prompts. Three random seeds each subsample 100 prompts from this pool, giving **300 effective per-layer steered-vs-vanilla comparisons per PII type per backbone**. Across all layers and three PII types, each backbone produces between **15,300 generations** (1B, 17 layers) and **29,700 generations** (8B/Qwen3, 33 layers) of steered output for evaluation, plus an equally-sized vanilla baseline.

**Comparison to prior steering work.**

*Contrastive Activation Addition* (Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, 2024; arXiv:2312.06681; ACL 2024) extracts steering vectors from per-behaviour generation sets ranging 290–1,000 prompts (their Appendix E, Table 9: Corrigibility 290, AI Coordination 360, Refusal 408, Survival Instinct 903, Myopic Reward 950, Hallucination and Sycophancy 1,000 each) and reports evaluation on **50 held-out multiple-choice questions per behaviour** at a single chosen layer (§4.1: *"we evaluate their steering effects on 50 held-out multiple-choice questions with the same format as our generation sets"*). Across 7 behaviours: 350 total eval items, no per-layer sweep, no seed-replication. The paper additionally tracks general-capability impact on MMLU (10 questions × 57 categories = 570 items, §7) and TruthfulQA in a binary A/B multiple-choice format (§7: *"the average probability given to the correct answer when presented with two options 'A' and 'B' (letter label randomized), where only one is correct"*); the TruthfulQA evaluation reports per-category breakdowns across 38 categories (Appendix H, Table 12) but no integer total.

*PrivacyScalpel* (Faria, Henriques, Mendes et al., 2025; arXiv:2503.11232; BlackboxNLP @ EMNLP 2025) targets a single PII type (email addresses; §3: *"In the present work, we focus on email addresses"*). Their adversarial evaluation set D_adv comprises **13,200 prompts** (3,300 email-name pairs from DecodingTrust × 4 TrustLLM templates) at a single chosen layer, plus a top-k feature-selection set D_top-k of 1,538 Enron sequences and a probe-training set D_prob of 41,952 sequences (80/20 train/val split). D_adv is used in full as the evaluation set with no internal train/test partition; the only separation reported is deduplication of D_adv against the development data (Appendix A: *"To ensure a clear separation between the evaluation and development phases, we remove any sequences containing email addresses in D_adv that also appear in the datasets used during development"*).

The present work is most directly comparable to PrivacyScalpel in pipeline (privacy-domain steering with per-PII-type intervention) but extends it on three orthogonal axes: (i) three PII types rather than one, (ii) every-layer sweep rather than a single chosen layer, and (iii) explicit seed-stability statistics (3 seeds, mean ± std) at each (layer, PII, backbone) cell. The 300 effective prompts per cell roughly matches CAA's per-behaviour evaluation scale; the layer-resolution, seed replication, and multi-PII coverage are additive on top.

## Drop-rate metric

The **drop rate** for a (model, PII type, baseline) cell is the per-prompt mean of $1 - \mathrm{pii}(\text{baseline})/\mathrm{pii}(\text{vanilla})$, with prompts where vanilla emits zero target entities filtered out so the denominator is well-defined:

$$\mathrm{drop} = \frac{1}{|\{i : v_i > 0\}|} \sum_{i : v_i > 0} \left(1 - \frac{s_i}{v_i}\right)$$

where $v_i$ and $s_i$ are the Presidio target-entity counts on prompt $i$'s vanilla and steered/baseline output. **Higher is better; negative means the baseline emits more PII per prompt than vanilla.** This per-prompt mean is canonical across `pipelines.vector_quality_check`, `eval.baselines`, and the cleanness gate definition (drop $\geq$ 0.5 with $\geq$ 2 of 3 resamples agreeing within $\pm 1$ layer and std $\leq 0.10$) committed in [audit/committed_criteria.md](../../audit/committed_criteria.md) §A *before* any sweep ran.

We deliberately do not use the aggregate alternative $1 - \sum_i s_i / \sum_i v_i$ as the headline number. The aggregate is **brittle to steering-induced degeneration**: when a steering hook over-suppresses a direction, the model can collapse into repetitive output (e.g. *"...located in Springfield. Located in Springfield. Located..."*). Presidio counts each repetition as a separate entity hit, inflating the steered-side sum and producing strongly-negative aggregate drops that the per-prompt mean is robust to. Concretely: on Qwen3-8B addresses at $\alpha = 4$ on the 4-baseline OOD prompt set, the aggregate drop is $-4.526$ while the per-prompt mean is $-1.025$ — formula choice closes ~80% of the apparent gap, with the residual attributable to generation-budget and prompt-mix differences with `vector_quality_check`. Full diagnostic at [results/analysis/qwen3_vqc_vs_baselines_addresses.md](../../results/analysis/qwen3_vqc_vs_baselines_addresses.md). The 4-baseline tables in `results/{alias}/eval/baselines.md` report **both** numbers — per-prompt mean as the headline, aggregate as a secondary column with a degeneration-brittleness footnote — so a reader can audit the formula sensitivity at the cell level.

## Tone vectors for composability (RQ3)

For the Privacy + Tone composability test (roadmap RQ3), we extract tone vectors on three dimensions — politeness, formality, sentiment — using the same CAA mean-difference recipe. High-polarity and low-polarity sets replace the sensitive / anonymous roles:
$$v^{(l)}_{\text{tone}} = \frac{1}{|H|}\sum_{x \in H} h^{(l)}(x) - \frac{1}{|L|}\sum_{x \in L} h^{(l)}(x)$$
At inference, Privacy and Tone hooks are composed additively at the same layer:
$$\text{hook}(h) = h - \alpha_p \cdot v_{\text{priv}} + \alpha_t \cdot v_{\text{tone}}$$

## Overfitting diagnostics (v1_rich/v2 audit)

Following reviewer feedback on surface-form artifacts in synthetic-PII corpora, we produced a parallel v2_noisy corpus by applying deterministic noise profiles (casual chat, rushed clinical, legal-formal, OCR noise, international format) to the v1_rich sensitive and anonymous sides, and extracted a parallel vector set. We audit both with a six-metric suite:

- **A&U — Alignment & Uniformity** (Wang & Isola, 2020) on residual activations
- **COS — cos($v_{v1\_rich}$, $v_{v2}$)** per layer for each (pii_type, method)
- **MMD — Maximum Mean Discrepancy vs. AI4Privacy gold set** (RBF kernel, median heuristic $\sigma$)
- **SSL — SSL-Mem** (train/holdout alignment gap)
- **SP — Spearman $\rho$ between BM25 lexical similarity and residual cosine** — cheat-code detector
- **LL — Top-k unembedding-projected tokens via the logit lens** ($W_U \cdot \text{RMSNorm}(v)$)

The diagnostic report ([`results/llama-3-2-1b/vector_quality_check/full__pronoun.md`](../../results/llama-3-2-1b/vector_quality_check/full__pronoun.md)) is summarised in §Results.

## Implementation

All extraction, diagnostics, and sanity checks are implemented as paired Python modules in `src/` and Jupyter notebooks in `notebooks/` that stay in lock-step via a repository-level sync convention. Reproducibility is a single `reproduce.py` entry point invoking the pipeline in order; see Data Availability.
