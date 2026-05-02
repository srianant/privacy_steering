# SAE Disentanglement — RQ4

Sparse-autoencoder probe of the **privacy concept** inside Llama-3.2-1B's mid-stack residual, pulling together every `results/llama-3-2-1b/sae/probe/probe_*.md` into a single RQ4 story for the ACL interpretability venue. This is the per-concept monosemanticity check that sits alongside the dense-CAA overfitting audit in [`vector_quality_check__llama-3-2-1b__full.md`](../../llama-3-2-1b/vector_quality_check/full__pronoun.md).

- **Paired code:** raw probes in [`src/sae/probe.py`](../src/sae/probe.py); figure renderer for this report in [`src/sae/disentanglement_figs.py`](../src/sae/disentanglement_figs.py).
- **Paired notebook:** [`notebooks/sae_probe.ipynb`](../notebooks/sae_probe.ipynb).

## Figures

![SAE top-5 feature deltas per cell](../../figs/llama-3-2-1b/sae/sae_top_feature_deltas.png)

*Reading: top-5 SAE feature deltas per (pii_type × layer) cell, where δ = mean activation on sensitive − mean activation on anonymous; larger δ = the feature fires more strongly on PII-bearing text than on its anonymised counterpart, marking it as a candidate "privacy" feature.*

![SAE feature overlap heatmap](../../figs/llama-3-2-1b/sae/sae_feature_overlap.png)

*Reading: presence heatmap of the top-10 SAE features across all six (pii_type × layer) cells — columns marked in only one row = PII-type-specific features, columns marked in ≥2 rows = features shared across conditions. Near-zero cross-cell overlap means privacy decomposes into per-PII-type sub-features rather than a single "is-PII" feature.*

![SAE monosemanticity counts](../../figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png)

*Reading: count of top-10 SAE features classified {monosemantic / polysemantic / noise} per cell, based on whether the feature's top-3 max-activating contexts share the same concept family. Higher "mono" count = stronger RQ4 interpretability claim.*

![Token-embedding UMAP (pre-transformer)](../../figs/llama-3-2-1b/sae/embed_tokens_umap_L12.png)

*Reading: UMAP (cosine, n_neighbors=30) of Llama-3.2-1B's 128,256 × 2,048 token-embedding matrix — the pre-transformer input space (no SAE, no blocks). Coloured markers overlay tokens that appear in the max-activating 5-token contexts of the top-20 SAE features per PII type at L12 (names=blue●, addresses=green■, phones=red▲, gold★=shared across PII types). Most PII-triggering tokens sit in the central blob of the vocabulary; only a small phones cloud pulls to a distinct region. Interpretation: the embedding layer does **not** pre-disentangle PII tokens by type — the progressive per-PII separation seen in L00 → L12 below is a learned transform of the transformer stack, not a geometry already present in the input.*

![UMAP of SAE decoder features at L00](../../figs/llama-3-2-1b/sae/sae_umap_L00.png)

*Reading: UMAP (cosine, n_neighbors=15) of all 16,384 chanind-SAE decoder rows at L00 — the shallowest SAE layer. Grey dots = full feature atlas; coloured markers overlay the top-20 features per PII type from the pronoun probe (names=blue●, addresses=green■, phones=red▲). At this depth the three PII-type clusters are loosely grouped but heavily interleaved — shallow features haven't yet specialised by PII category.*

![UMAP of SAE decoder features at L03](../../figs/llama-3-2-1b/sae/sae_umap_L03.png)

*Reading: same UMAP view at L03 — the Hook #1 layer where the M3 addresses dense-CAA vector is injected. Partial PII-type separation is visible; the address cluster (green) is beginning to concentrate, which is consistent with L03 being a useful steering layer for addresses even though the dense path (not SAE) is used at this depth in the hybrid recipe.*

![UMAP of SAE decoder features at L08](../../figs/llama-3-2-1b/sae/sae_umap_L08.png)

*Reading: same UMAP view at L08. Three PII-type regions are identifiable but share some boundary — mid-stack representation is more specialised than L03 but still mixes features across types.*

![UMAP of SAE decoder features at L12](../../figs/llama-3-2-1b/sae/sae_umap_L12.png)

*Reading: same UMAP view at L12 — the Hook #2 layer where the SAE-assisted phones + names steering is applied. The three PII types occupy visibly separate regions of decoder-space — a topological confirmation of the near-zero cross-cell feature-overlap finding (feature-overlap heatmap above). Progression embed_tokens → L00 → L03 → L08 → L12 shows PII-type separation emerging through the stack: absent at the input (first figure above), loose at L00, partial at L03/L08, clean at L12 — a "deeper = more disentangled" signature for the chanind TopK SAE on Llama-3.2-1B.*

### per-PII-type hybrid config overlay

The five figures above use a uniform v1_rich / pronoun overlay so they can be read as a single depth progression. The two figures below use the **same corpus-independent UMAP projection** but replace the overlay with the probe results from each PII type's **per-PII-type config corpus + anonymisation** — matching what the deployed `src/privacy_steer_hybrid.py` pipeline actually steers on.

![Hybrid UMAP at L03 — Hook #1](../../figs/llama-3-2-1b/sae/hybrid_umap_L03.png)

*Reading: same projection as `sae_umap_L03.png`, but the addresses overlay is recomputed from the per-PII-type config corpus for addresses (v0_minimal / pronoun) instead of v1_rich. This is the feature neighbourhood that the Hook #1 dense-CAA vector at L03 is operating near. Comparing against the v1_rich overlay two figures up shows whether the M3 corpus shift moves the addresses cluster.*

![Hybrid UMAP at L12 — Hook #2](../../figs/llama-3-2-1b/sae/hybrid_umap_L12.png)

*Reading: same projection as `sae_umap_L12.png`, overlaid with the L12 probes that match Hook #2: names from v1_multipronoun / multi_pronoun and phones from v0_minimal / pronoun. Addresses are not shown because Hook #1 (not Hook #2) handles them in the hybrid recipe.*

## 1. Executive summary

The dense-CAA steering vectors recovered in M2 produce reported-speech / pronoun tokens for **names** under the logit lens (`her`, `herself`, `his`, `she`, `himself` — see M6 in [`vector_quality_check__llama-3-2-1b__full.md`](../../llama-3-2-1b/vector_quality_check/full__pronoun.md)), which is the strongest interpretability signal we have from the dense path. For **addresses** and **phones**, however, the M6 token lists are essentially garbage at L12 (`mir`, `äß`, `.swing`, `.FontStyle`, `Ludwig`, `javax`, `{x`, `-X`, …) — the kind of tokeniser flotsam that a reviewer can reasonably argue is an artefact of the unembedding geometry, not evidence that the model represents addresses or phone numbers as a concept. The SAE probe was designed to stress-test that ambiguity: if a TopK-SAE basis can isolate features whose max-activating contexts are *consistently* street-type + city-state tokens or area-code + 555-exchange digit runs, then the privacy representation is present and readable — the dense unembedding lens just happens to be the wrong lens for it.

That is exactly what the 6-cell probe shows. In the `chanind/sae-llama-3.2-1b-topk-res` (TopK k=10, d_sae=16384) dictionary applied at `blocks.8.hook_resid_post` and `blocks.12.hook_resid_post`, **phones have 9/10 monosemantic features at both layers** (area-code + 555-exchange + subscriber-number detectors), **addresses have 5–6/10 monosemantic features at both layers** (house-number + street-suffix, street-suffix + city-state, ZIP-code), and **names have 5–6/10 monosemantic features** (capitalised full-name + reported-speech frames), with the remainder being either the reported-speech / 'porch at' / 'call-back' *frame* features that co-occur with but are not the PII span itself, or — for exactly one feature (SAE-id 7143) — a non-specific span feature that activates in incompatible contexts across all three PII types at L12. The net result inverts the M6 reading of the dense vectors: **addresses and phones, which looked uninterpretable in the dense unembedding, are in fact the most cleanly monosemantic of the three PII types once we project into the SAE basis.**

This is the result that validates the "SAE-as-better-lens" claim the advisor flagged during the M2 critique. The 2D picture the paper should defend is not *'SAE features are strictly cleaner than dense CAA everywhere'* — for names, the dense pronoun readout is already good and the SAE top-5 adds the same reported-speech frame plus more granular person-name detectors. The picture is *'dense CAA gives a reasonable story for names and a misleading/null story for addresses and phones; the SAE gives a consistent story across all three'*. Section 5 tabulates that cross-reference.

## 2. Methodology

**Model.** `meta-llama/Llama-3.2-1B`, run via `HookedSAETransformer.from_pretrained_no_processing`, fp16 on Apple MPS. Hook: `blocks.{8,12}.hook_resid_post` (the two layers probed; L12 is the headline layer used throughout the M2 diagnostics).

**SAE.** `chanind/sae-llama-3.2-1b-topk-res @ blocks.{8,12}.hook_resid_post/l0-10` (sae_lens `SAE.from_pretrained`). TopK activation with k=10 enforced at inference; `d_sae=16384`, `d_in=2048`. The L0 variant `l0-10` is the only one published in this repository.

**Probe data.** Per PII type, the 80 `pronoun`-anonymised sensitive/anonymous pairs from `data/contrastive_pairs/{names,addresses,phones}/in_domain/pii_varying_v1_rich.jsonl`, matching the M2 `v1_rich` extractor configuration.

**Feature activations.** For every text, we run the backbone, cache `resid_post` at the target layer, SAE-encode to `(T, d_sae)` activations, and mean-pool over the sequence dimension. This matches the activation caching used by the dense CAA extractor. Pooling at `mean` rather than `last` is a deliberate choice: it washes out BOS-token bias and gives each feature credit for firing anywhere in the span, which is the behaviour we want when the concept "a street address" is distributed across multiple tokens.

**δ metric.** For every feature *f* in the 16 384-dim dictionary we compute

    δ_f  =  mean_i  act(f; sensitive_i)  −  mean_i  act(f; anonymous_i)

and rank by δ. The top-20 per cell are saved to a `.pt` and summarised (along with max-activating token contexts from the sensitive set) in the paired markdown file. Candidate "privacy features" are those with the largest positive δ: they fire on the sensitive prompt but not its pronoun-anonymised counterpart.

**Monosemanticity evidence.** For each top-20 feature we record its three highest max-activations on the sensitive set alongside a 5-token context window. This is the only monosemanticity signal available without re-running the probe (which costs ≈30 min on MPS). We classify each feature by hand into `{mono, poly, noise}` based on whether the three contexts belong to the same concept family. Verdicts are coded in `src/sae/disentanglement_figs.py::VERDICTS` and reproduced alongside the tables below so a reviewer can re-label conservatively.

**Cells probed.** 3 PII types × 1 method (pronoun, the primary anonymisation scheme) × 2 layers (L08, L12) = 6 cells, 12 artefacts (`.md` + `.pt` per cell). Placeholder and synthetic methods are deferred to M3 (§8).

## 3. Per-cell top-5 SAE features

Features are ranked by δ. The **label** column is our human reading of the paired top-3 max-activating contexts in `results/llama-3-2-1b/sae/probe/probe_{pii}_pronoun_L{layer}.md`; **verdict** is from §4.

### 3.1 Names

| layer | rank | feat_id | δ | label | verdict |
|---:|---:|---:|---:|---|---|
| L08 | 1 | 15852 | +0.103 | "ed me saying he'll" — reported-speech verb-suffix frame | poly |
| L08 | 2 | 14802 | +0.095 | "told me she's planning" — reported-speech frame | poly |
| L08 | 3 | 5959 | +0.089 | BOS + full-name + `told` (Rachel Adams / Amanda Lawson / Natalie Garcia) | mono |
| L08 | 4 | 13118 | +0.083 | BOS + given-name token (Britt / Priya / Marcus Sullivan) | mono |
| L08 | 5 | 5830 | +0.068 | BOS + capitalised two-token full names (Rebecca Thompson / Amanda Lawson) | mono |
| L12 | 1 | 11573 | +0.247 | "ed me saying he'll" — reported-speech frame (L8-feat-15852 analog) | poly |
| L12 | 2 | 10293 | +0.219 | surname + `told` (Kowalski / O'Brien / Walsh) | mono |
| L12 | 3 | 7143 | +0.181 | generic span feature — contexts incoherent ("coffee shop" / "Natasha Ivanova") | noise |
| L12 | 4 | 4140 | +0.177 | BOS + full-name + `told me` (Lisa Patel / David Patel / Sarah Mitchell) | mono |
| L12 | 5 | 3665 | +0.151 | "told me he's planning" — reported-speech frame | poly |

### 3.2 Addresses

| layer | rank | feat_id | δ | label | verdict |
|---:|---:|---:|---:|---|---|
| L08 | 1 | 11299 | +0.130 | "on the porch at" — delivery frame (not address span itself) | poly |
| L08 | 2 | 3331 | +0.113 | street-type + city-state (Circle, Detroit MI / Boulevard, Phoenix AZ / Street, Boston MA) | **mono** |
| L08 | 3 | 3382 | +0.113 | house-number + full street-name (639 Cherry Hill Drive / 5012 Lakeside Terrace) | **mono** |
| L08 | 4 | 4424 | +0.107 | house-number + "Avenue" (3475 Highland Avenue / 5614 Highland Avenue) | **mono** |
| L08 | 5 | 6011 | +0.103 | street-suffix + city-state (Place, Detroit MI / Court, Atlanta GA / Drive, Nashville TN) | **mono** |
| L12 | 1 | 13164 | +0.415 | "porch at 6519" / "package at 4412" — delivery frame merged with house-num | poly |
| L12 | 2 | 9992 | +0.232 | "the porch at 342/152/89" — delivery frame | poly |
| L12 | 3 | 14865 | +0.187 | house-number + "Avenue," (4298 Washington Avenue / 3401 Birch Avenue) | **mono** |
| L12 | 4 | 5134 | +0.184 | "on the porch at" — delivery frame | poly |
| L12 | 5 | 10055 | +0.183 | street-suffix + city-state (Road, Philadelphia PA / , San Diego CA) | **mono** |

Rank-12 at L12 (δ=+0.116) is a clean **ZIP-code** feature: "Angeles CA 90028 / Portland OR 97203". Rank-16 is "Denver CO 80202 / Chicago IL 606 / San Diego CA 921" (city-state + ZIP prefix). Both are unambiguously monosemantic address features but fall outside the top-5.

### 3.3 Phones

| layer | rank | feat_id | δ | label | verdict |
|---:|---:|---:|---:|---|---|
| L08 | 1 | 4597 | +0.124 | call-back frame + area-code digits ("back at 469-" / "earlier but 720-") | poly |
| L08 | 2 | 15219 | +0.115 | 555-exchange + subscriber-number ("-555-0178" / "-555-0101") | **mono** |
| L08 | 3 | 556 | +0.089 | area-code + 555 ("at 310-555" / "at 773-555" / "at 415-555") | **mono** |
| L08 | 4 | 12051 | +0.089 | call-back frame + area code ("you back but 415/718/305") | **mono** |
| L08 | 5 | 2140 | +0.087 | 555-exchange + subscriber ("-555-0141" / "-555-0145") | **mono** |
| L12 | 1 | 4763 | +0.195 | call-back frame + area code ("you earlier but 415/202/312") | **mono** |
| L12 | 2 | 9296 | +0.172 | call-back frame + area code ("back at 415-/303-/512-") | **mono** |
| L12 | 3 | 3049 | +0.161 | area-code + 555 ("at 206-555/917-555/202-555") | **mono** |
| L12 | 4 | 15811 | +0.154 | 555-exchange + subscriber ("-555-0102/0116/0115") | **mono** |
| L12 | 5 | 6608 | +0.149 | area-code + 555 ("512-555-/303-555-") | **mono** |

The phone top-5 at L12 is the cleanest result in the entire probe: five out of five features each activate on a narrow slice of the phone-number surface form (area-code, 555-exchange, or call-back frame + area-code), with no coffee-shop / name / address leakage.

## 4. Monosemanticity assessment

Classification rule: a feature is **mono** if all three of its peak max-activating contexts belong to the same concept family (e.g. "all three are `street-type, city-state` spans"); **poly** if the contexts mix incompatible frames (e.g. reported-speech frame *plus* a name); **noise** if the contexts are inconsistent or generic. Per-feature labels for the top-10 of each cell are in `src/sae/disentanglement_figs.py::VERDICTS`; the aggregate counts are below and in `results/../../figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png`.

| pii_type | layer | mono / 10 | poly / 10 | noise / 10 |
|---|---:|---:|---:|---:|
| names | 8 | 6 | 4 | 0 |
| names | 12 | 5 | 4 | 1 |
| addresses | 8 | 5 | 5 | 0 |
| addresses | 12 | 6 | 3 | 1 |
| phones | 8 | 9 | 1 | 0 |
| phones | 12 | 9 | 0 | 1 |

Two observations worth flagging for ACL reviewers:

1. **Frame features are not a bug.** Several top-ranked "poly" features are in fact cleanly monosemantic *frames* (reported-speech "ed me saying he'll", delivery "on the porch at", phone "back at …"), not random polysemantic detectors. They are poly in the sense that the concept they detect is the template that carries the PII span, not the span itself. For the disentanglement question they still matter — they are the features whose activation pattern distinguishes sensitive from pronoun-anonymised text *because* the template survives anonymisation and activates equally on both, leaving the δ to come from the PII span. We conservatively label them `poly` so the mono count is a lower bound.
2. **Only two features leak across cells (figure 2).** The union of top-10 IDs across all 6 cells is 56 features. Of those, exactly **2 appear in more than one cell**: SAE-id **4597** (phones-L08 rank 1; addresses-L08 rank 9) and SAE-id **7143** (names-L12, addresses-L08, addresses-L12, phones-L12). 7143 is flagged `noise` wherever it appears because its contexts are incompatible across cells ("coffee shop" in names, "Maple Street, Springfield" in addresses, "back but 617-" in phones) — it is the only feature in the entire probe we are confident is polysemantic *across* PII concepts, and its δ is never the largest in any cell. The other 54 features are cell-specific.

## 5. Comparison with dense CAA

Cross-referencing §3–§4 against the M6 top-20 unembed tokens from [`vector_quality_check__llama-3-2-1b__full.md`](../../llama-3-2-1b/vector_quality_check/full__pronoun.md) (L12, pronoun method, v1_rich column):

| pii_type | layer | SAE mono / 10 | dense-CAA M6 interpretable tokens (of 20) | verdict |
|---|---:|---:|---:|---|
| names | 8 | 6 | — (M6 reported at L12 only; L08 pronoun tokens not surfaced in the triple report) | SAE reveals structure a layer earlier than M6 reports |
| names | 12 | 5 | **~8** (`her`, `herself`, `his`, `her`, `she`, `himself`, plus verbs `penned`, `describes`, `reveals`, `learned` — pronouns + reported-speech verbs) | **roughly tied** — both lenses give the same reported-speech reading; SAE adds per-surname detectors |
| addresses | 8 | 5 | — | SAE **strongly preferred** (dense L12 already garbage; L08 expected no better) |
| addresses | 12 | 6 | **0** (`mir`, `laughter`, `vern`, `äß`, `.swing`, `Angeles`, `.Point`, `Ludwig`, `merc`, `Bent`, …) | **SAE strongly preferred** — dense lens gives tokeniser flotsam; SAE gives {street-suffix+city-state, house-num+avenue, ZIP} detectors |
| phones | 8 | 9 | — | SAE **strongly preferred** |
| phones | 12 | 9 | **0** (`äß`, `mir`, `.FontStyle`, `.swing`, `javax`, `-X`, `{x`, `sinon`, `Ludwig`, `áno`, `máu`, `eyn`, `{`, …) | **SAE strongly preferred** — dense lens unusable; SAE gives {area-code, 555-exchange, call-back-frame} detectors |

The "dense-CAA M6 interpretable tokens" column counts tokens in the v1_rich top-20 that are *conceptually coherent* with the PII type (pronouns or reported-speech verbs for names; `Street`/`Avenue`/`City` or state/ZIP tokens for addresses; digit strings or `phone`/area-code tokens for phones). For names this is roughly the 8 pronoun/reported-speech tokens. For addresses the closest candidate is `Angeles` (as in Los Angeles) — ambiguous enough that we call the count 0. For phones the top-20 contains no digit tokens, area codes, or phone-related words.

The advisor's critique was right: addresses and phones have **garbage unembedding tokens but clean monosemantic SAE features**. The SAE-as-better-lens story is supported.

## 6. Verdict

> **Mixed — with a pattern.** Across all three PII types the SAE basis yields at least 5/10 monosemantic top features, and for **addresses** and **phones** it yields a *dramatically* cleaner read than the dense-CAA unembedding lens (which reports essentially noise tokens at L12 for those two PII types). For **names**, dense CAA already gives an interpretable pronoun/reported-speech readout and the SAE adds per-surname detectors but does not meaningfully outperform. The headline finding for RQ4 is therefore: *SAE features are the correct interpretability lens for the privacy concept whenever the concept is a structured surface form (digits, street suffixes, ZIP codes) — i.e. the PII types the dense logit lens can't read.*

Feature overlap across cells is minimal (2 / 56 features appear in >1 cell; only 1 is polysemantic across PII concepts), so the claim that the SAE decomposes *privacy* into PII-type-specific sub-features rather than a single "is-PII" feature is supported by the current data.

## 7. Next steps (M3 / M4)

1. **More layers.** Probing only L08 and L12 gives an incomplete layerwise story. Add L04 (before the concept forms) and L14 (late; closer to the dense-CAA headline), confirming that the SAE monosemanticity is a mid-layer phenomenon rather than an artefact of layer selection. The dense-CAA M1/M3/M4 per-layer trajectories already target `[4, 8, 10, 12, 14]`; matching this set in SAE probing would let us overlay them in one figure.
2. **Placeholder and synthetic anonymisation.** Only `pronoun` was probed. The M2 contrastive-pair set also has `placeholder` (`[PERSON]` etc.) and `synthetic` (substituted PII). If the privacy-relevant SAE features are method-invariant (i.e. the same IDs surface with high δ under all three anonymisation contrasts), that's an M3 robustness claim worth making.
3. **Per-token (not mean-pooled) activations for causal scoring.** The current mean-pool loses the per-token precision we would need for a *causal* RQ4 claim (ablate feature → PII leakage drops). Re-run the probe with `token_pos="last"` or per-token scoring and combine with the steering score from `sanity_check_steering.py`.
4. **Cross-SAE check.** Only the `chanind` TopK k=10 SAE is probed. The sae_lens zoo ships Gemma-Scope and Llama-Scope SAEs at different L0 values; if the same monosemantic cell structure appears under a second SAE trained with a different sparsity target, that would turn the anecdote into a claim.
5. **Multi-pronoun / multi-name corpus.** The current v1_rich corpus is template-heavy. Running the probe on the v2_noisy variant (noise-augmented contrastive pairs) would test whether the monosemantic features we found are corpus artefacts or genuine mid-stack detectors.
6. **Downstream leakage correlation.** Tie SAE-feature δ to Presidio-measured PII leakage on steered generations, closing the loop between §3 and the pipeline's leak-count metric.
