# Figure interpretation guide

One-line reader-facing interpretation for every figure under `results/figs/`.
Reports that embed these figures carry a shortened form of the same sentence
immediately below the embed.

## `diagnostics/` — M2 triple-variant audit

**`summary_L12.png`** — Five headline diagnostic metrics at L12 across v0_minimal/v1_rich/v2_noisy. Lower is better for Alignment, MMD², and Spearman ρ; more-negative is better for Uniformity; near-zero is better for SSL-Mem.

**`cos_pairwise.png`** — Cosine similarity measures the angle between two steering vectors in activation space, normalised for magnitude: 1.0 = identical direction, 0 = orthogonal, −1 = opposite. Each cell is cos(v_a[layer], v_b[layer]) for the labelled corpus pair.

**`sp_spearman.png`** — Spearman ρ between BM25 (lexical) and cosine (representation) similarity over sentence pairs at L12; high ρ means the model's representation is driven by surface-token overlap rather than semantic content (overfitting signal).

**`au_alignment_per_layer.png`** — Mean squared L2 distance between L2-normalised (sensitive, anonymous) activation pairs at each layer; lower = the two sides of a pair sit closer together on the unit sphere (Wang & Isola 2020).

**`au_uniformity_per_layer.png`** — log E_{x≠y}[exp(−t·‖f(x)−f(y)‖²)] per layer; more-negative = the activations are spread more uniformly on the sphere (Wang & Isola 2020).

**`mmd_per_layer.png`** — Maximum Mean Discrepancy² (RBF kernel) between our sensitive-side activations and an AI4Privacy gold sample at each layer; lower = our distribution is closer to real-world PII-bearing text.

**`ssl_per_layer.png`** — Alignment(train 80%) − Alignment(holdout 20%) per layer; positive values indicate the vector fits training pairs tighter than holdout pairs, a template-memorisation signal.

## `names_rework/` — multi-pronoun anonymisation

**`cos_pronoun_vs_multipronoun.png`** — Cosine similarity measures the angle between two vectors in activation space, normalised for magnitude: 1.0 = identical direction, 0 = orthogonal, −1 = opposite. Plot shows cos(v_singular_they, v_multi_pronoun) at each layer; high values mean the two vectors still encode the same direction even after the anonymisation-scheme change.

**`sp_spearman.png`** — Spearman ρ(BM25, cosine) comparison between the two names corpora at L12; lower = less surface-form coupling.

**`ood_drop_rate.png`** — OOD drop rate = mean per-prompt fraction of target-type PII entities suppressed in the steered continuation vs the vanilla continuation; 1.0 = all target entities eliminated, 0 = no effect, negative = steering increased leakage.

## `layer_sweep/` — structural PII layer sweep

**`drop_rate_by_layer.png`** — OOD target-entity suppression rate as a function of the decoder layer at which the steering hook is applied; peaks indicate where the target PII concept is most controllable. Red dashed line = automated peak (raw); dotted line = the uniform-config headline layer (L12).

## `vector_quality_check/` — per-PII-type config head-to-head

**`headline_vs_uniform.png`** — Five headline diagnostic metrics at each PII type's own per-PII-type-config steering layer (navy) against the uniform-L12 configuration (grey). Interpretation per metric matches `vector_quality_check/summary_L12.png`.

**`ood_drop_vs_uniform.png`** — OOD drop rate (fraction of target entities suppressed, 1.0 = full suppression) compared between uniform-L12 (grey) and per-PII-type config layers (navy: names L12, addresses L03, phones L14); bar-height delta = effect of the per-PII-type-config layer choice.

## `sae/` — SAE disentanglement (RQ4)

**`sae_top_feature_deltas.png`** — Top-5 SAE feature deltas per (pii_type, layer) cell, where δ = mean activation on sensitive − mean activation on anonymous; larger δ = the feature fires more strongly on PII-bearing text than on its anonymised counterpart, marking it as a candidate "privacy" feature.

**`sae_feature_overlap.png`** — Binary presence heatmap of the top-10 SAE features across all six (pii_type × layer) cells; columns with only one marked row = PII-type-specific features, columns marked in ≥2 cells = features shared across conditions (near-zero overlap here means privacy decomposes into per-PII-type sub-features rather than a single "is-PII" feature).

**`sae_monosemanticity_counts.png`** — Stacked bar count of top-10 SAE features classified {monosemantic / polysemantic / noise} per cell, based on whether the feature's top-3 max-activating contexts belong to the same concept family; monosemanticity is the RQ4 interpretability claim.

**`sae_umap_L00.png` / `sae_umap_L03.png` / `sae_umap_L08.png` / `sae_umap_L12.png`** — UMAP (cosine metric, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at the given layer. **Projection is corpus-independent** — the SAE is a fixed pretrained artifact, so the grey atlas depends only on the model weights. **Coloured overlay is corpus-dependent**: top-20 features per PII type from v1_rich pronoun probes (names=blue●, addresses=green■, phones=red▲). L00 = shallowest SAE layer; L03 = Hook #1 in the per-PII-type hybrid config (dense-CAA for addresses); L08 = mid-stack; L12 = Hook #2 (SAE-assisted phones/names). PII-type separation increases monotonically with depth — a topological "deeper = more disentangled" signature. For the per-PII-type config-aligned overlay at L03/L12, see `hybrid_umap_L03.png` and `hybrid_umap_L12.png`.

**`embed_tokens_umap_L12.png`** — UMAP (cosine, n_neighbors=30) of Llama-3.2-1B's 128,256 × 2,048 `embed_tokens.weight` matrix (the pre-transformer input space, no SAE). **Projection is corpus-independent** (fixed pretrained embedding matrix). **Coloured overlay** is v1_rich-derived: tokens appearing in the max-activating 5-token contexts of the top-20 SAE features per PII type at L12 (names=blue●, addresses=green■, phones=red▲, gold★=shared). Pre-SAE clustering is weak — most PII-triggering tokens sit in the central blob, confirming that the per-PII feature geometry seen in the SAE UMAPs is a learned transform of the transformer stack, not an embedding-level artifact.

**`hybrid_umap_L03.png` / `hybrid_umap_L12.png`** — Same UMAP projection as `sae_umap_L{03,12}.png` (corpus-independent) but with a **recipe-aligned overlay** matching `src/pipelines/hybrid_steer.py` (CLI: `hybrid-steer`). L03 shows the addresses top-20 features computed on the per-PII-type config corpus (v0_minimal / pronoun — Hook #1). L12 shows names from v1_multipronoun / multi_pronoun and phones from v0_minimal / pronoun (Hook #2). Diff against `sae_umap_L{03,12}.png` to see how much the overlay shifts once we stop probing on v1_rich and use each PII type's deployed training corpus instead.

## `tone/` — tone steering + composability (RQ3)

**`tone_shift.png`** — Mean shift in LLM-judge score (1–5 Likert, steered − vanilla) per (tone_dim, direction); the "high" direction should be positive and "low" direction negative for a working tone vector. Shift magnitude ≥ 0.5 ≈ perceptibly different writing style.

**`composability_matrix.png`** — Cosine between each tone vector and each privacy vector at L12; near-0 = geometrically orthogonal (safe to compose), near-1 = near-parallel (compositional steering will cause interference between the two signals).

## Root `figs/` — M2 EDA + initial visualisations

**`pii_length_hist.png`** — Sentence-length histogram per PII type / split — distributional sanity check for the generated corpus.

**`presidio_leaks.png`** — Count of Presidio-detected PII entities per corpus cell; used to verify the synthetic corpus does not leak real PII (555-prefix phones, fictional names, fictional addresses).

**`vectors_pca.png`** — PCA projection of the sensitive-side activation centroids to 2D; nearby points in 2D = similar representations in the full 2048-d residual space.

**`vectors_tsne.png`** — Same as `vectors_pca.png` but via t-SNE — non-linear, preserves local neighbourhoods rather than global variance.
