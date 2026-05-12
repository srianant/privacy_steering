# Methods

![**Figure 2.** Hybrid steering pipeline architecture. Each PII type is suppressed at its locked layer per the deployed steering profile (`config/profiles/{alias}.toml`); Hook #1 applies dense CAA at the addresses-deep layer and Hook #2 applies dense CAA + optional SAE feature ablation at the names/phones-deep layer. α is calibrated per model family (1B/8B α=2; Qwen3 α=4 for addresses + names). The forward hook subtracts $\alpha \cdot v^{(l)}_{\text{PII-type}}$ from the residual at layer $l$ broadcast across all token positions; the hook is removed after each generation to avoid stale-hook contamination.](../../results/figs/analyses/hybrid_architecture.png)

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
