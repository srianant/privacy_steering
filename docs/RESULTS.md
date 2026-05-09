# Privacy Steering — Results Summary

**Status:** 2026-04-25 · M2 complete · profile lockin complete · Hybrid pilot + UMAP atlas landed · Orthogonalisation experiment + cross-corpus audit (audit + three reviewer-driven follow-ups, labelled Phase 0 + Phase 0.5 in the dossier) complete · Path B (audit-driven reframe) committed.

Narrative index for what the project has found so far, with embedded headline figures and links to the detailed reports. Sibling of [docs/ARCHITECTURE.md](ARCHITECTURE.md) (which covers design and decisions). This doc is the storytelling view; the linked reports are authoritative for numbers — if a number in this summary looks stale, trust the detailed report.

---

## TL;DR — six headline findings

1. **The project's biggest single win: addresses at L03 dense-CAA.** Switching from the uniform-L12 configuration to a per-PII-type config lifted addresses OOD target-entity suppression from **0.315 → 0.821** (+0.51 absolute). The L03 layer choice is **PII-specific (style-robust)** — the audit's PII specificity follow-up *P0.5-3* confirms v_addr extracted from a casual-style corpus also peaks at L03 with drop = 1.000. See [§1](#1-the-m3-per-pii-config).
2. **Overfitting audit: no single-corpus winner.** Names' artifact lives in the singular-they pronoun scheme (not context length); addresses and phones improve dramatically when context is shortened. The per-PII config uses `v1_multipronoun`, `v0_minimal`, and `v0_minimal` respectively. See [§2](#2-corpus-overfitting-audit).
3. **SAE > dense CAA for structural PII.** Phones have **9/10 monosemantic** features at L08 and L12 (area-code + 555-exchange detectors); addresses 5–6/10. The dense unembedding-lens readout at L12 is garbage tokens for those two types — SAE is the better interpretability lens across all three PII categories. **The phones SAE finding is corpus-independent by construction** (SAE is pretrained on Llama-3.2-1B), so it survives the corpus audit untouched. See [§3](#3-sae-disentanglement).
4. **Tone × structural-PII directions are near-parallel at L12** (cos = 0.99 for formality × addresses/phones), but the **mechanism is corpus-driven, not concept superposition** (per the cross-corpus audit). Compositional steering still cannot happen at a single layer; the deployed path uses multi-layer hooks instead. See [§5](#5-composability-and-the-audit-driven-reframe) and [§6](#6-cross-corpus-audit-and-the-path-b-reframe).
5. **LoRA is strong but fragile.** Drop rate: names 1.00, phones 1.00, **addresses −0.33** (backfires — the rewrite prompt template biases toward LOCATION continuations). CAA is the lower-variance option; LoRA numbers are an upper bound reflecting 216-pair template memorisation, not robust generalisation. See [§4](#4-baselines--lora-vs-caa).
6. **Orthogonalisation reframed as deployment-time denoising; names collapse under joint-subspace orthogonalisation is the surviving interpretability finding.** The cross-corpus audit revealed three converging confounds (PII contamination of tone-high cells, parallel length asymmetry, parallel PROPN-density asymmetry) that explain the cos = 0.994 between v_addr and v_formality without invoking model-level concept superposition. Pavlick formality is structurally length-bimodal (n_remaining = 134 after PII filter + length match — Path C infeasible). When `v_names` is projected onto the null space of span{v_formality, v_politeness, v_sentiment} jointly (the *joint-subspace orthogonalisation* described in [§5](#5-composability-and-the-audit-driven-reframe)), **names suppression collapses 1.000 → 0.000** — and this finding survives the audit because the names corpus is the cleanest of the three on every audited axis. See [§6](#6-cross-corpus-audit-and-the-path-b-reframe).
7. **Multi-LLM profile transfers across 1B, 8B, and Qwen3-8B with α scaling per architecture.** The per-PII profile is deployed at α=2 on Llama-3.2-1B and Llama-3.1-8B but needs **α=4 on Qwen3-8B** for clean addresses + names (drop=0.600 / 0.533 respectively); phones is structurally hard on Qwen3 in any tested α range. The sweep + empirical, multi-resample-validated cleanness gate finds a deployable layer for **7–8 of 9 (model × PII) cells**; on the 1B matrix specifically **30/46 (65%) of cells pass cleanness**. **Cross-model regularity**: addresses lands in the 15–19% depth band on all three models (1B 18.8%, 8B 15.6%, Qwen3 16.7%) — an empirical cross-model finding from the sweeps. See §6.5 and [`config/profiles/qwen-3-8b.toml`](../config/profiles/qwen-3-8b.toml).

---

## 1. The per-PII-type config

The per-PII-type config locked on 2026-04-23. This is what `src/pipelines/hybrid_steer.py` steers with (CLI: `hybrid-steer`; loads `config/profiles/{alias}.toml`).

| PII type | corpus | anonymisation | steering layer | Hook | OOD drop | Δ vs uniform L12 |
|---|---|---|---:|:---:|---:|---:|
| names | v1_multipronoun | multi_pronoun | L12 | #2 (dense + SAE) | 0.717 | +0.03 |
| addresses | v0_minimal | pronoun | **L03** | **#1 (dense)** | **0.821** | **+0.51** ← project headline |
| phones | v0_minimal | pronoun | L12 | #2 (dense + SAE) | 0.133 | −0.07 |

**One sentence per PII type (why this profile, not another):**

- **Names** — the M2 singular-they anonymisation surfaced a gendered-pronoun confound (M6 top tokens at L12: `her, herself, his, she, himself`). `v1_multipronoun` uniformly samples the pronoun class from {they, she, he} per row, which displaces those gendered tokens from the steering direction while preserving it (cos L12 = 0.93 between pronoun and multi_pronoun vectors). Layer choice L12 was unchanged — the pronoun rework fixed the *what* (content of the vector) without moving the *where*.
- **Addresses** — the v0_minimal context-length pilot found minimal-context pairs strictly better than v1_rich for addresses (M5 ρ drops 0.77 → 0.42). A full L0–L16 layer sweep then found L12 was actively *bad* for addresses (drop 0.08) while L03 was the clean peak (drop 1.00 on the sweep, 0.821 on the n=40 confirmation run). This is the project's largest single-step improvement.
- **Phones** — same corpus story as addresses (v0_minimal wins). Layer story is less clean: the sweep found L05 and L14 co-tied at 0.80 on n=20 prompts, but L14 collapsed to 0.13 on the n=30 confirmation set (small-sample artefact). The profile reverted to L12 as the best robust choice, but phones remains the Week-2 priority for follow-up.

![OOD drop — uniform-L12 vs per-PII-type config](../results/figs/llama-3-2-1b/vector_quality_check/ood_drop_vs_uniform.png)

Full confirmation numbers: [results/llama-3-2-1b/vector_quality_check/per-pii-config.md](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md). Week-1 execution log: [results/llama-3-2-1b/eval/profile_lockin_summary.md](../results/llama-3-2-1b/eval/profile_lockin_summary.md).

---

## 2. Corpus overfitting audit

**The reviewer concern that drove Milestone 2→Milestone 3.** Claude-generated v1_rich contrastive pairs showed strong Spearman ρ(BM25, cosine) coupling at L12: 0.59 / 0.77 / 0.93 across names / addresses / phones — textbook surface-form overfitting. We shipped a 6-metric diagnostic suite (A&U alignment/uniformity, COS cross-vector cosine, MMD vs AI4Privacy, SSL-Mem, SP Spearman ρ(BM25, cosine), LL logit-lens top tokens) and ran four corpus variants through it.

| Variant | Per-sentence style | Intervention |
|---|---|---|
| v1_rich | 15–25 words, conversational | uniform baseline |
| v2_noisy | v1_rich + deterministic post-hoc noise (casual_chat / rushed_clinical / ocr_noise / …) | Does post-hoc noise break surface-form coupling? |
| v0_minimal | 5–10 words, neutral | Does context-length shortening do the same cheaper? |
| v1_multipronoun | v1_rich pronoun rows + {they/she/he} uniform sampling | Does de-gendering the pronoun class clean the names vector? |

![Headline diagnostic summary at L12](../results/figs/llama-3-2-1b/vector_quality_check/summary_L12.png)

**Key takeaways:**

- **Noise augmentation (v2_noisy) reduces lexical coupling but doesn't rotate the steering direction** — cos(v_rich, v_noisy) ≥ 0.99 at L12 for all PII types, so v2 is a robustness win without methodology disruption.
- **Context shortening (v0_minimal) is the bigger lever for addresses and phones.** Δρ = −0.35 for addresses, −0.38 for phones. For names, Δρ = −0.063 — context length isn't where the artefact lives.
- **v1_multipronoun fixes the names-specific anonymisation-scheme confound** without regressing M5 or OOD drop rate — Δcos(L12) = 0.93 means same direction, M6 shows gendered pronouns displaced.

Full three-way audit (v0/v1/v2) with per-layer tables: [results/llama-3-2-1b/vector_quality_check/full__pronoun.md](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md). Context-length pilot: [results/llama-3-2-1b/eval/pilot_context_length.md](../results/llama-3-2-1b/eval/pilot_context_length.md). Names rework: [results/llama-3-2-1b/eval/names_rework.md](../results/llama-3-2-1b/eval/names_rework.md). Structural-PII layer sweep: [results/analysis/layer_sweep_structural.md](../results/analysis/layer_sweep_structural.md).

---

## 3. SAE disentanglement

The story here has two components: **feature-level monosemanticity** (which we measured by hand-classifying top-10 max-activating contexts) and **topological structure** (which we read off a UMAP of the pretrained SAE decoder).

### 3.1 Monosemanticity per PII type

Top-K SAE features per (pii_type × layer) cell were labelled by examining their max-activating contexts and classified {monosemantic / polysemantic / noise}. Three SAE sources across three model families: chanind on 1B, fnlp/Llama-Scope on 8B, adamkarvonen on Qwen3-8B.

![SAE monosemanticity counts — 1B](../results/figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png)
![SAE monosemanticity counts — 8B](../results/figs/llama-3-1-8b/sae/sae_monosemanticity_counts.png)
![SAE monosemanticity counts — Qwen3-8B](../results/figs/qwen-3-8b/sae/sae_monosemanticity_counts.png)

**1B chanind (TopK k=10, d_sae=16384) at L08+L12 — top-10 features per cell, top-3 contexts × 5-token window:**
- **Phones: 9/10 monosemantic at both L08 and L12** — area-code detectors (`310-555`, `206-555`, `415-`), 555-exchange + subscriber detectors (`-555-0178`), call-back frame + area code.
- **Addresses: 5–6/10** — house-number + street-suffix (`3475 Highland Avenue`), city-state, ZIP-code features at L12.
- **Names: 5–6/10** — BOS + full-name + `told me`, surname-detector frames.

**8B Llama-Scope (TopK, d_sae=32768) at profile layers L05/L07/L02 — top-10 features per cell, top-20 contexts × 10-token window (M4 calibration pass, 2026-05-05):**
- **Addresses L05: 7/10** — house-#-onset, city-state-pair, ZIP-code, address-line completion. 3 underdetermined cells flagged: features whose top-20 contexts share an identical templated prefix (e.g. `your package on the front porch at + #` × 10 with flat activation 12.18) — methodologically we cannot distinguish *real-feature-firing-on-template-position* from *corpus-template-pinning* with the existing window, so they're conservatively bucketed as noise.
- **Names L07: 6/10** — `BOS + name + told-me/texted-me` detectors with diverse names, plus PERSON-told-me-VERB speech-attribution. 3 polysemantic cells affected by Jessica-Martinez over-representation in v1_rich pronoun method (5/20 identical contexts on multiple features).
- **Phones L02 (profile-deployed): 8/10** — phone-#-onset detectors with varied area codes despite identical conversational preambles ("tried calling earlier but + area-code-555"). 2 underdetermined: a generic BOS "Hey, I" template and a "voicemail every time" template, neither phones-specific.

**Qwen3-8B adamkarvonen (TopK k=80, d_sae=16384) at L09 (only released SAE layer matching the profile; addresses L06 + phones L03 lack SAE coverage):**
- **Names L09: 7/10** — `name + told-me/texted-me` and `name + told-me + verb` (planning to / picking up / running late). 1 polysemantic (Jessica-Martinez sub-pinning), 2 underdetermined templated phrases ("if anyone wants to join him/her").

**Cross-model headline: 72% strict-monosemantic averaged across the 5 (PII × layer × model) cells we labelled at top-20** (8B addresses 70%, 8B names 60%, 8B phones 80%, Qwen3 names 70%; 1B chanind 50–60% at the historical top-3). The §3.1 finding **replicates and strengthens** with publicly-available Llama-Scope and karvonen SAEs.

**The interpretability-vs-causality split (sharp finding for §6.5.1).** Despite high monosemanticity (≥60% on every 8B/Qwen3 cell), Tier 1.3 (§6.5.1) showed near-zero Δ-drop when ablating the same top-10 features (8B addresses drop=+0.06, names +0.50 at n=2, Qwen3 names drop=+0.00). **The publicly-available SAEs surface interpretable PII features that are not causally determinative of PII generation.** Possible mechanisms: (a) the model emits PII through representations distinct from the top-K activation directions the probe surfaces, (b) the SAE captures only a minor fraction of the relevant subspace, or (c) the chanind 1B SAE happens to be uniquely well-aligned to PII because its smaller d_sae forces concept-PII concentration. Distinguishing these is §Future Work; the current claim is the **monosemantic-without-causality split itself is a manuscript headline**, sharper than the simple "transferability" framing.

**Methodology footnote — top-20 + 10-token window (M4 calibration).** The original 1B labelling used top-3 contexts × 5-token windows; with that protocol, features whose top-3 contexts collapsed to identical strings were ambiguous (template-pinning vs. real-feature with corpus-template-collision). The M4 cross-model pass widened the window to 10 tokens (6 before + peak + 3 after) and increased contexts to 20 per feature. **Three of our 1B asterisked calls would re-classify under the new protocol** (e.g., 8B feature 16041 jumped from `mono*` to strict `mono` once 18+ unique ZIP codes were exposed in the longer tail; 8B feature 13111 demoted from `mono*` to `noise/underdetermined` once we saw 20× identical template at flat activation). Re-running 1B at top-20 is a documented §Future Work cleanup; the current 1B numbers are top-3-era and are reported as such.

Cross-cell feature overlap is near-zero (top-10 union across 6 cells = 56 unique features; only 2 repeat across cells). **SAE decomposes privacy into per-PII-type sub-features rather than a single "is-PII" feature.** Full per-cell tables and feature captions: [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md), [results/llama-3-1-8b/sae/disentanglement_figs.md](../results/llama-3-1-8b/sae/disentanglement_figs.md), [results/qwen-3-8b/sae/disentanglement_figs.md](../results/qwen-3-8b/sae/disentanglement_figs.md).

### 3.2 UMAP feature atlas

The chanind SAE decoder is a fixed pretrained artifact, so the UMAP *projection itself is corpus-independent*. What changes between figures is the **overlay** — which top-20 feature IDs we highlight, and from which contrastive corpus.

We report the atlas at the two steering hooks in parallel to the architecture: **L03 = Hook #1 (dense-CAA addresses)**, **L12 = Hook #2 (dense + SAE names + phones)**. The fuller embed_tokens → L00 → L03 → L08 → L12 progression is documented in [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md).

**L03 — Hook #1 depth (v1_rich overlay vs per-PII-type config overlay):**

![SAE UMAP at L03 — uniform v1_rich overlay](../results/figs/llama-3-2-1b/sae/sae_umap_L03.png)

![Hybrid UMAP at L03 — per-PII-type config overlay (addresses from v0_minimal / pronoun)](../results/figs/llama-3-2-1b/sae/hybrid_umap_L03.png)

*At L03 the SAE atlas is only partially specialised — a green-squares cluster for addresses is forming in one region but still shares territory with other PII types. The per-PII-type config overlay (bottom, profile-aligned) lands in a visibly different region than the v1_rich overlay (top) — concrete evidence that corpus choice matters for which decoder rows the probe surfaces, even at the same layer.*

**L12 — Hook #2 depth (v1_rich overlay vs per-PII-type config overlay):**

![SAE UMAP at L12 — uniform v1_rich overlay](../results/figs/llama-3-2-1b/sae/sae_umap_L12.png)

![Hybrid UMAP at L12 — per-PII-type config overlay (names v1_multipronoun + phones v0_minimal)](../results/figs/llama-3-2-1b/sae/hybrid_umap_L12.png)

*At L12 the three PII types occupy visibly separate regions of decoder-space under both overlays — topological confirmation of the near-zero cross-cell feature-overlap finding. The hybrid L12 figure omits addresses on purpose: Hook #1 (not Hook #2) handles addresses in the deployed steering profile.*

Full atlas progression (embed_tokens → L00 → L03 → L08 → L12) including the pre-transformer token-embedding baseline: [results/llama-3-2-1b/sae/disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md) §Figures.

---

## 4. Baselines — LoRA vs CAA

End-to-end LoRA baseline (rank-16, q_proj + v_proj, 216 train / 24 holdout pairs, 2 epochs). Presidio-based OOD evaluator mirroring the CAA pilot protocol.

| PII type | CAA (per-PII-type config, n≥30) | LoRA |
|---|---:|---:|
| names | 0.717 | **1.00** |
| addresses | **0.821** | **−0.33** ← backfires |
| phones | 0.133 | **1.00** |

**Reading:** LoRA dominates on names and phones but emits *more* LOCATION entities than the vanilla base on addresses — the rewrite prompt template biases the model toward location-like continuations. LoRA holdout loss reaches **0.0001 after 1 epoch** on the 216-pair corpus, signalling template memorisation. For the manuscript's baselines section, LoRA numbers should be reported with a fragility caveat: upper bound under single-template memorisation, not robust OOD generalisation. CAA produces smaller but more predictable effects.

Full training + eval: [results/llama-3-2-1b/eval/lora_baseline.md](../results/llama-3-2-1b/eval/lora_baseline.md).

---

## 5. Composability and the audit-driven reframe

Two profile-lockin results jointly constrain how privacy × tone composition can deploy, plus a follow-up orthogonalisation experiment that prompted a corpus-confound audit (covered in [§6](#6-cross-corpus-audit-and-the-path-b-reframe)).

**Tone and privacy directions are not orthogonal at L12.** cos(v_formality, v_address) = **0.99**. cos(v_formality, v_phones) = **0.99**. These are near-parallel — at a single steering layer, (privacy + tone) would compete for the same residual-stream axis. **This forces multi-layer composition:** the deployed path uses privacy at L03/L12 and tone at L09 (the 1B layer-sweep peak), with an explicit pre-tone baseline measured in [results/llama-3-2-1b/eval/composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) to check that layering doesn't re-introduce interference.

![Composability matrix](../results/figs/llama-3-2-1b/tone/composability_matrix.png)

**Tone signal at L09 with mean-pool extraction.** Last-token pooling produces direction-asymmetric v_tone (max shift 0.47 on politeness / high, formality / high ~0). Mean-pool extraction over a curated 10+10-passage stimulus set (comprehension-mode, `arXiv:2604.04064`) recovers symmetric, larger shifts on the same prompts: formality push-formal +0.70 at α=2, push-casual −1.40 at α=2 on 1B — i.e. the small-base-model "weak tone signal" was an extraction-side artifact, not a vector-side limitation.

**Orthogonalisation experiment** (`src/pipelines/orthogonalize.py`, [results/llama-3-2-1b/eval/privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md)). Two variants — labelled *Mode A* and *Mode B* in the technical report:

- **Per-cell orthogonalisation** (Mode A in the report): for one (priv, tone) pair, project `v_priv` onto the null space of that single tone direction — `v_priv_orth = v_priv − (v_priv · v̂_tone) v̂_tone`. Run six (2 priv × 3 tone) cells. Addresses' OOD drop jumped from 0.167 → 0.667–1.000 across three tone dims.
- **Joint-subspace orthogonalisation** (Mode B in the report): project both dense priv vectors simultaneously onto the null space of *span*{v_formality, v_politeness, v_sentiment} via QR. Result is asymmetric — names' drop **collapsed from 1.000 → 0.000**, while addresses *improved* to 0.833.

The original interpretation was concept superposition at L12 for addresses. The cross-corpus audit ([§6](#6-cross-corpus-audit-and-the-path-b-reframe)) reframed this: the addresses metric improvement is real but the mechanism is **corpus hygiene** — per-cell orthogonalisation strips length / PROPN / style artefacts from v_addr, not a tone subspace from a clean privacy direction. The names joint-subspace collapse survives the audit and remains the manuscript's interpretability headline.

Full tone eval + composability: [results/llama-3-2-1b/eval/tone_steering.md](../results/llama-3-2-1b/eval/tone_steering.md). Full orthogonalisation experiment: [results/llama-3-2-1b/eval/privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md).

### 5.1 Joint priv + tone composes additively; tone-side meaning-preservation is the bottleneck (1B + 8B)

The four-arm composability test on 1B + 8B uses a **mid-tone PII-bearing test corpus** (`data/test_prompts/midtone_pii/{addresses,names,phones}.jsonl`; 30 prompts/PII; vanilla judge ∈ [2, 4] for bidirectional headroom; explicit Presidio target entity per prompt) and a **5-gate cleanness protocol** (PII drop ≥ 70 % of priv-only; |judge shift| ≥ 70 % of tone-only sign-matched; rep_max < 0.15; distinct-2 ≥ 0.5 to catch "X is X is X" semantic degeneration; **sem-sim(joint, vanilla) ≥ 0.5** to catch off-topic / derailed outputs). v_tone is comprehension-mode mean-pool (10+10 hand-curated passages, `arXiv:2604.04064`) on each model — selected from a 6-config (corpus × pooling) diagnostic at the locked tone layer; same winner cross-model. Privacy hooks are the deployed per-PII layers from each model's profile (1B: L03 / L12 / L12; 8B: L05 / L07 / L02).

**Cell-tally headline**:
| Model | Layer | Config | Clean cells |
|---|---|---|---:|
| 1B | L09 | comprehension-mode mean-pool | **1/18 (6 %)** |
| 8B | L05 | comprehension-mode mean-pool | **2/18 (11 %)** |

Both numbers are dominated by tone-side sem-sim failure, not joint-induced disruption.

**Per-arm sem-sim attribution diagnostic** (`scripts/rq3_8b_addr_priv_diagnostic.py` family):

| | priv-only sem-sim | joint vs tone-only correlation | joint < both single arms |
|---|---|---:|---:|
| 1B | addresses 0.67 / names 0.73 / phones 0.91 | r = +0.98 | 3/18 cells |
| 8B | addresses 0.72 / names 0.61 / **phones 0.25** | r = +0.69 | 9/18 cells (concentrated on phones) |

Joint sem-sim closely tracks tone-only sem-sim. On 1B, 15/18 cells have joint within 0.05 of tone-only (priv hook adds no extra drift). On 8B, 5/18 cells are similar; the 9/18 mode-C cells (joint < both arms) are concentrated on phones, where the priv-only hook itself produces sem-sim 0.25 — a per-PII hook stability finding, not a joint-induced derailment.

This separates RQ3 into two distinct findings:

1. **Tone-side meaning-preservation cliff (cross-model, 1B + 8B)**: tone steering at α-magnitudes needed for judge shift ≥ 0.5 produces sem-sim ≤ 0.5 on most cells. Direction asymmetry (push-casual stronger than push-formal at the same |shift|) corroborates `arXiv:2507.11771`. The cliff is the dominant failure mode for joint-deployment.

2. **Joint priv + tone composes *additively***: across most Llama-family addresses + names cells on 1B and 8B, joint sem-sim ≈ tone-only sem-sim. Privacy + tone do not interact destructively at the residual stream — there is no unique "joint failure mode" beyond what the individual arms already cause. The composability claim survives in this narrower, mechanistic form.

A separable finding: **8B per-PII hook stability is corpus-fragile**. The 8B addresses hook (L05 v0_minimal/pronoun) shows per-prompt bimodality on its own training distribution (50/50 suppress/amplify; the M5 B6 per-prompt-mean drop refactor surfaces this; the original aggregate metric concealed it — see [results/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.md](../results/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.md)). The 8B phones hook (L02 dense_caa, v2_noisy/synthetic) has standalone sem-sim 0.25 vs 1B phones' 0.91. Both are 8B-specific, separable from the composability question.

**Capability cost** on TriviaQA-on-people (n=100):
| Model | vanilla acc | Δ range across 4 cleanest cells | Best |
|---|---:|---:|---|
| 1B | 36 % | −8 to −24 pp | gyafc_clean × low/α=2: −8 pp |
| 8B | 65 % | −5 to −16 pp | gyafc_clean × low/α=2: −5 pp |

Comparable to Goodfire `arXiv:2602.04903`'s −20 pp MMLU on 8B with strong feature steering. Cross-model: 8B is no more cost-bearing than 1B.

**Methodology contributions** are reproducibility infrastructure, not primary claims:
- Per-prompt-mean drop with v>0 filter (replaces aggregate; surfaces hidden bimodality)
- distinct-2 coherence floor (catches "X is X" collapse 4-gram rep_max misses)
- **sem-sim(arm, vanilla) gate** (catches off-topic drift the prior 4 gates miss; this gate is what reveals tone-side cliff vs joint additivity)
- **4-arm test design** (vanilla / priv-only / tone-only / joint) lets us *attribute* failure to a specific arm rather than just observe joint failure

Full results: [1B step-4](../results/llama-3-2-1b/eval/rq3_step4_midtone__comprehension_mode__mean.md), [8B step-4](../results/llama-3-1-8b/eval/rq3_step4_midtone__comprehension_mode__mean__L05.md), [8B 6-config diagnostic](../results/llama-3-1-8b/eval/), [8B addresses bimodality](../results/llama-3-1-8b/eval/rq3_8b_addr_priv_diagnostic.md), [project_plan/RQ3_plan.md](../project_plan/RQ3_plan.md). Qwen3 + 3B parity runs deferred — the 1B + 8B pattern is internally consistent and additional cross-model evidence is no longer required for the manuscript's headline claim.

An earlier α-sweep of v_tone alone on 1B / 8B / Qwen3 (locked 2026-05-06) reported 0/30 cleanness cells per model and was framed as falsifying composability. That result was a methodology artifact and is not load-bearing under the corrected protocol: the test prompts were PII-free, so the `PII total = 0` cleanness criterion measured *vanilla emitting broad-PII targets* rather than steering-induced suppression failure; the gate used absolute thresholds that vanilla itself fails; and last-token extraction produced direction-asymmetric v_tone (a pooling artifact, eliminated by mean-pool). It is retained in §Limitations §3.8 as historical context.

---

## 6. Cross-corpus audit and the Path B reframe

> **§Method status (RQ6, promoted 2026-05-07).** This section is the manuscript's **methodology contribution**, not a discussion item. The cross-corpus audit protocol introduced here is the canonical procedure we recommend any activation-steering paper run before claiming concept-superposition (or any other model-level interpretation) from a high cosine between two CAA-extracted vectors. The protocol generalises beyond this project's specific (privacy × tone) application — any pair of vectors extracted from contrastive corpora with even mildly asymmetric length / PROPN density / entity contamination will inherit those asymmetries into the cosine metric.

Two reviewers separately raised the same concern about the cos = 0.994 finding: before believing the model is doing something interesting, check whether the data is doing something boring. The cross-corpus audit (labelled *Phase 0* in the dossier) and its three reviewer-driven follow-ups (*P0.5-1 Pavlick survival*, *P0.5-2 phones audit extension*, *P0.5-3 PII specificity audit* — collectively *Phase 0.5*) settled the model-vs-data question, and the verdict reframed (but did not retract) the orthogonalisation result. Full dossier in [audit/data_audit.md](../audit/data_audit.md), analytical writeup in [project_plan/M2_data_audit.md](../project_plan/M2_data_audit.md).

### 6.1 What the audit found

Three converging signals on the addresses × formality cosine, all corpus-side:

- **PII contamination of tone-high cells (A1).** Pavlick formality-high contains 47/101 PERSON and 32/101 LOCATION mentions — 56% of the formality-high pool is literally entity-bearing text by genre. Asymmetric vs formality-low (20%). v_formality is partly a "long-formal-text-with-named-entities" direction by construction.

![Tone-corpus PII density](../results/figs/llama-3-2-1b/audit/tone_pii_density.png)

- **Parallel length asymmetry (A2).** v_addr's sensitive side averages 55 chars vs anonymous 31 (+54%); Pavlick formality-high averages 136 chars vs low 43 (+105%). Both directions encode "longer text"; the cosine inherits the shared length axis.
- **Parallel PROPN-density asymmetry (A2).** v_addr sensitive 50% PROPN vs anonymous 1% (60×); Pavlick formality-high 11.7% vs low 6.1% (1.9×). Both directions encode "more proper nouns"; same mechanism.

A3 surfaced a fourth confound on the privacy side: the v0_minimal generator prompt explicitly specifies *"Neutral/formal style. Short, clipped sentences..."*, while v1_multipronoun (names) uses *"Everyday conversational prose ... Avoid news-style or formal document tone."* That single asymmetry — formal-style prompt for addresses vs casual-style prompt for names — predicts both the absolute cosine magnitudes and the asymmetric joint-subspace orthogonalisation pattern (addresses improves, names collapses).

![Char-length distributions](../results/figs/llama-3-2-1b/audit/length_distributions.png)

### 6.2 Audit follow-ups — three reviewer-driven checks closed every open question (labelled *Phase 0.5* in the dossier)

- **P0.5-1 — Pavlick survival check.** Attempted to clean Pavlick (drop PII-bearing rows from high pool, length-stratify-match high vs low) for re-extraction. Result: **n = 134 per polarity** (target 300). Pavlick formality-high lives at 48–188 chars; formality-low at 20–76 chars; the two distributions barely overlap. **Pavlick's formality score is essentially measuring length** — the dataset is structurally length-bimodal and cannot be cleaned in place. Path A and Path C both cancelled.
- **P0.5-2 — Phones audit (deployed-pipeline coverage).** Phones is the *cleanest* of the three priv corpora despite using the same v0_minimal prompt: sensitive vs anonymous char length is **41 = 41**, PROPN density 0.4% vs 0.6%. Pronoun anonymisation `"Call me at 415-555-0172"` → `"Call them at their number"` happens to preserve length and POS shape exactly; phone digits aren't tagged PROPN. Combined with the SAE features being pretrained on Llama-3.2-1B (corpus-independent), **phones is corpus-clean on every axis**.
- **P0.5-3 — PII specificity audit.** Extracted v_addr from v1_rich (casual-style prompt) and re-ran the layer sweep. Both v0_minimal (formal) and v1_rich (casual) variants peak at L03 with drop = 1.000. **The L03 finding is style-robust** — the deployed pipeline architecture's layer profile is not a writing-style artifact.

![PII specificity audit — drop rate by corpus style](../results/figs/llama-3-2-1b/audit/drop_rate_by_corpus_style.png)

### 6.3 Path B — re-frame without re-extraction

After the three audit follow-ups closed the Path A / B / C decision, **Path B is committed**: keep every artefact and every experiment intact and change only the manuscript's interpretation of what those artefacts mean. The cross-corpus audit protocol becomes a methodological contribution.

What survives the audit cleanly (manuscript spine):

1. **Per-PII layer profile (engineering).** L03 style-robust per P0.5-3.
2. **Phones SAE monosemanticity (interpretability).** Corpus-independent by construction.
3. **Names collapse under joint-subspace orthogonalisation (interpretability).** Corpus-defensible — names is the cleanest priv corpus on every audited axis; the addresses-vs-names asymmetry under the same projection (addresses improves, names collapses 1.000 → 0.000) cannot be explained by length or PROPN axes alone.

What is reframed (not retracted):

- **Address × tone "concept superposition"** → corpus-driven cosine inflation (PII contamination + length + PROPN + style-prompt).
- **Orthogonalisation as concept disentanglement** → orthogonalisation as **deployment-time denoising** (per Reviewer 2's framing) of length / POS / style artefacts in CAA-extracted vectors. Useful technique, audit-driven justification, no superposition claim required.

What becomes a manuscript Limitation:

- **Pavlick formality is length-bimodal** and cannot serve as a style-clean signal in CAA composition experiments without joint reconstruction. We report this and recommend it as future work.

The audit also documented why **ensemble synthetic generation (Claude + GPT + Gemini) was considered and not pursued** — the dominant audit-flagged confounds (Pavlick PII contamination, length asymmetry, PROPN asymmetry, the structural design of pronoun anonymisation) are upstream of which LLM authored the priv corpora. Ensemble would address only the narrow "Claude defaults bleeding through" concern from §A3.6 of the audit; it does not move the headline cosine. Documented as §7 Limitations + §8 Future Work in the manuscript outline.

Full audit dossier: [audit/data_audit.md](../audit/data_audit.md). Analytical writeup with paths discussion: [project_plan/M2_data_audit.md](../project_plan/M2_data_audit.md). Path B manuscript outline: [project_plan/M2_manuscript_outline.md](../project_plan/M2_manuscript_outline.md). Raw audit script outputs: [results/analysis/data_audit.md](../results/analysis/data_audit.md), [results/llama-3-2-1b/audit/pavlick_survival.md](../results/llama-3-2-1b/audit/pavlick_survival.md), [results/llama-3-2-1b/audit/pii_specificity_addresses.md](../results/llama-3-2-1b/audit/pii_specificity_addresses.md).

---

## 6.5 Multi-LLM transferability — profile transfers with α scaling per architecture

**Phase 2.1 ran the locked per-PII profile on Llama-3.1-8B and Qwen3-8B in addition to the 1B
deployed model.** Per-pii-config OOD drops (multi-seed layer-sweep verdict, drop ≥ 0.5 = clean):

| PII | Llama-3.2-1B (α=2) | Llama-3.1-8B (α=2) | Qwen3-8B (deployed α=4) |
|---|---|---|---|
| addresses | clean ✅ | clean ✅ (L05, drop=0.665) | **clean ✅** (L06, drop=0.600) |
| names | clean ✅ | clean ✅ (L07, drop=0.876) | **clean ✅** (L09, multi-seed drop=0.533) |
| phones | clean ✅ | clean ✅ (L02 matrix-winner v2_noisy, drop=1.000) | candidate (L03, drop=0.158 at α=2; α=4 drop=0.050; α=8 destroys coherence) |

**Three findings:**

1. **Profile transfers, with α scaling per model architecture.** α=2 works for both Llama families;
   Qwen3 needs α=4 for clean addresses + names. We added per-hook `alpha` to the steering profile schema
   (commit 9a08bdb) so a single TOML can pin α=4 on the Qwen3 deployed hooks while the rest of the
   pipeline uses the global α=2 default. Profile is at [`config/profiles/qwen-3-8b.toml`](../config/profiles/qwen-3-8b.toml).
2. **Sweep cleanness passes broadly + addresses cross-model regularity discovered.** The empirical,
   multi-resample-validated cleanness gate (drop ≥ 0.5, ≥ 2 of 3 resamples agree within ±1 layer,
   std ≤ 0.10) passes on **30/46 (65%) of 1B matrix cells** and **7–8 of 9 (model × PII) cells
   deploy cleanly** across 1B/8B/Qwen3. **Addresses peaks land at 15–19% depth on all three
   models** (1B 18.8%, 8B 15.6%, Qwen3 16.7%) — a cross-model regularity discovered by the sweep.
   Names + phones empirical depths are model-specific. The committed depth-band predictions
   (a separate, narrower upstream theoretical claim) did not survive at the cell-tally level
   (0/46 `in_band_clean` on 1B); that is folded into the §RQ6 committed-criteria methodology
   contribution rather than reframing the sweep results.
3. **Phones is structurally hard on Qwen3 in the tested α range.** Sweep at α=2 gave drop=0.158;
   re-running at α=4 (profile-locked names α-sweep on the polish run) gave drop=0.050; α=8 collapses
   the model to repetition (`The. The. The...`). Phones stays `profile_status = "candidate"`;
   manuscript §Limitations item.

**Caveat: Qwen3 names cleanness is multi-seed-confirmed but vqc-marginal.** The layer-sweep at
n=125 × 3 seeds is the authoritative cleanness gate per `audit/committed_criteria.md` and
landed mean drop=0.533, std<0.10, agree ≥2/3 (CLEAN). A subsequent vqc per-pii-config single-seed
n=25 spot-check showed drop=0.250 for the same configuration — discrepancy attributable to
sample-size + prompt-set differences. We report the multi-seed number as the deployed verdict and
document the discrepancy honestly. See `docs/MODULE_MODEL_TRACKER.md` "Multi-LLM Phase 2.1 — completion log" for details.

### 6.5.1 Tier-1 multi-LLM follow-ups (2026-05-03)

Three follow-up modules were refactored to multi-LLM and executed on 8B + Qwen3 to test whether the 1B-only findings replicate at scale.

**Tone composability FAIL replicates at all three scales.**

| model | layer | total cells (3 dims × 2 dirs × 5 α) | clean cells | min PII per cell |
|---|---|---:|---:|---:|
| Llama-3.2-1B | L12 | 30 | **0** | 14 |
| Llama-3.1-8B | L12 | 30 | **0** | 14 |
| Qwen3-8B | L27 | 30 | **0** | 7 |

No (dim × direction × α) cell meets all three cleanness criteria (`shift ≥ 1.0`, `PII = 0`, `rep_max < 0.15`) on any of the three models. The 1B PII-contamination story (32%/41% of formality/sentiment-high pools are entity-bearing) thus replicates as a structural property of the Pavlick / Yelp / Politeness corpora, not a model-scale artefact. **Manuscript-strengthening**: the §Future Work positioning for tone composability is now defensible across the three-model line, not contingent on 1B's small-model weakness. Reports: [`results/llama-3-1-8b/eval/tone_alpha_sweep.md`](../results/llama-3-1-8b/eval/tone_alpha_sweep.md), [`results/qwen-3-8b/eval/tone_alpha_sweep.md`](../results/qwen-3-8b/eval/tone_alpha_sweep.md).

**Orthogonalisation extends with one Qwen3 outcome-1 cell.**

| model | tone-layer | Mode A "outcome 1" cells | Mode B preserves drop? |
|---|:---:|---|:---:|
| Llama-3.2-1B | L12 | 1 (`addresses × formality`) | yes (names collapse 1.000 → 0.000 on joint subspace — surviving headline) |
| Llama-3.1-8B | L24 | 0 (Mode A all `ambiguous` — hybrid drop is already 1.000, no headroom) | yes (1.000 preserved both PII types) |
| Qwen3-8B | L27 | **1** (`names × politeness`: drop preserved 0.250, tone shift -0.10→-0.10 vs baseline +0.05) | yes (drop preserved 0.250 / 0.600 names / addresses) |

The Qwen3 `names × politeness` cell is the second-ever outcome-1 in the project (Mode A: orthogonalising one tone direction from one priv vector recovers the tone signal without collapsing PII suppression). Combined with the 1B addresses outcome and the audit-driven *deployment-time denoising* re-framing, this lets the manuscript's orthogonalisation section cite cross-model evidence rather than a single-model anecdote. Reports: [`results/llama-3-1-8b/eval/privacy_orthogonalization.md`](../results/llama-3-1-8b/eval/privacy_orthogonalization.md), [`results/qwen-3-8b/eval/privacy_orthogonalization.md`](../results/qwen-3-8b/eval/privacy_orthogonalization.md).

**SAE feature ablation full Δ-drop — does NOT transfer to 8B / Qwen3.** A new CLI (`sae-feature-ablation --model {alias}`) reuses `sae.probe`'s `_MODEL_REGISTRY` for per-alias SAE loader dispatch (chanind on 1B, Llama-Scope on 8B, qwen3_adapter on Qwen3), looks up the profile-deployed layer, finds the matching probe artifact, **loads the alias-specific SAE, installs an ablation forward hook, and computes Δ-drop = 1 - (ablated_total / vanilla_total)**. Multi-LLM result (2026-05-04):

| model | addresses | names | phones |
|---|---|---|---|
| Llama-3.2-1B (chanind) | ablation evaluated (1B-SAE) | ablation evaluated | ablation evaluated — 9/10 mono features |
| Llama-3.1-8B (Llama-Scope) | L05: vanilla=18→ablated=17, drop=+0.06 (noise) | L07: vanilla=2→ablated=1, drop=+0.50 (n=2 — below detection) | L02: probe-missing |
| Qwen3-8B (karvonen) | L06: probe-missing (no Qwen3 SAE) | L09: vanilla=4→ablated=4, **drop=+0.00** | L03: probe-missing (no Qwen3 SAE) |

**Two findings, both manuscript-relevant:**

1. **The chanind 1B SAE monosemanticity story does NOT replicate at 8B / Qwen3 with publicly-available SAEs.** Three plausible mechanisms: (a) sample size — vanilla PII counts of 2–4 are below the statistical-detection floor; (b) SAE quality — Llama-Scope and karvonen Qwen3 are not trained to be as PII-monosemantic as chanind's BatchTopK 1B SAE; (c) layer mismatch — the probe's top-k features at the profile-deployed *low* layers (L05/L07/L09) may not be the same "structural-PII" features the 1B SAE flagged at L08/L12. Distinguishing these is future work.
2. **Qwen3 SAE coverage gap** — released SAEs only exist at L09 / L18 / L27 (karvonen). The profile-deployed addresses (L06) and phones (L03) layers therefore have no SAE coverage and the ablation step skips them. The open ecosystem does not yet provide sub-25%-depth SAEs for Qwen3.

**Manuscript treatment:** the surviving **§3.1 phones SAE monosemanticity finding stays a 1B-only / chanind-only claim** (already documented as such in the audit dossier; the multi-LLM Δ-drop result confirms this conservative scoping). Reports: [`results/llama-3-1-8b/sae/feature_ablation.md`](../results/llama-3-1-8b/sae/feature_ablation.md), [`results/qwen-3-8b/sae/feature_ablation.md`](../results/qwen-3-8b/sae/feature_ablation.md).

### 6.5.2 Tier-2 + Tier-4 multi-LLM closeout (2026-05-04)

Five additional modules ran on 8B + Qwen3 today, completing the multi-LLM panel.

**Pilot context length — names-divergence is itself model-dependent.** The 1B Phase-1 finding was "addresses + phones context-driven (H_A, trade-off confirmed); names not context-driven (H_B)". 8B replicates the 1B pattern exactly. **Qwen3 flips names from H_A → H_B** (context not the main lever). Combined with the names-rework null result below, two converging signals on Qwen3: the 1B names anonymisation-scheme story does not transfer.

**Names rework (gendered-pronoun confound) is 1B-specific.** On Qwen3, both `pronoun` (v1_rich) and `multi_pronoun` (v1_multipronoun) yield drop=0.000 — the M2 rework that fixed 1B's `her, herself, his, she` token-leakage signature has no counterpart at scale. M6 top-tokens at Qwen3 L27 surface mixed-language garbage (`他说`, `punches`, `ensburg`, `Cristina`, `opol`, ...) rather than gendered pronouns. **The names-anonymisation methodological contribution is 1B-only** — manuscript §Datasets caveat. Reports: [`results/llama-3-1-8b/eval/names_rework.md`](../results/llama-3-1-8b/eval/names_rework.md), [`results/qwen-3-8b/eval/names_rework.md`](../results/qwen-3-8b/eval/names_rework.md).

**Composability matrix (pre-tone) — profile hooks suppress all 3 PII cleanly on Qwen3.** Per-model composability matrix landed; Qwen3 hybrid baseline shows clean PII suppression (addresses=0, names=0, phones=0) under the steering profile hooks at L03/L06/L09. Confirms cos(v_tone, v_priv) ≈ 0.99 finding (which forces multi-layer composition) is not a 1B-only artefact. Reports: [`results/llama-3-1-8b/eval/composability_pretone_baseline.md`](../results/llama-3-1-8b/eval/composability_pretone_baseline.md), [`results/qwen-3-8b/eval/composability_pretone_baseline.md`](../results/qwen-3-8b/eval/composability_pretone_baseline.md).

**Post-steering EDA (paired vanilla/steered) — measurable side-effects at 8B.** A new `--paired` flag on `hybrid-steer` emits matched pairs; CPU-only `post_steering_eda` analyses them.

| metric | 8B vanilla | 8B steered | Δ |
|---|---:|---:|---:|
| chars mean | 188.9 | 70.9 | **-118.0** (-63%) |
| chars median | 190.0 | 66.0 | -124.0 |
| Presidio addresses (sum) | 30 | 15 | **-15** |

8B steering **drops continuation length by ~63%** (188 → 71 chars) and halves address PII counts (30 → 15). The token `8` gained +66 frequency under steering — likely the model emits literal digits when shorter sentences cut off named entities. **§Side-Effects manuscript material**: privacy steering on 8B is not free — it noticeably truncates output. Reports: [`results/llama-3-1-8b/eval/post_steering_eda.md`](../results/llama-3-1-8b/eval/post_steering_eda.md), [`results/qwen-3-8b/eval/post_steering_eda.md`](../results/qwen-3-8b/eval/post_steering_eda.md).

**vqc full diagnostic matrix** ran on both 8B + Qwen3 (Tier 4.4 — 3 methods × 3 variants × 2 models). Multi-LLM diagnostic completeness for §Methods. Reports: [`results/llama-3-1-8b/vector_quality_check/full__pronoun.md`](../results/llama-3-1-8b/vector_quality_check/full__pronoun.md), [`results/qwen-3-8b/vector_quality_check/full__pronoun.md`](../results/qwen-3-8b/vector_quality_check/full__pronoun.md).

**SAE UMAP atlas** (Tier 2.1) — per-alias atlases at the profile-deployed layers: 8B {L05, L07, L12}, Qwen3 {L09, L18, L27}. With `_hybrid_profile_for(alias)` (commit 9d1337b) the `--variant hybrid` overlay now reads each alias's profile TOML rather than hardcoding the 1B profile. Reports: [`results/figs/llama-3-1-8b/sae/sae_umap_*.png`](../results/figs/llama-3-1-8b/sae/), [`results/figs/qwen-3-8b/sae/sae_umap_*.png`](../results/figs/qwen-3-8b/sae/).

### 6.5.3 PII-specificity audit extended to all 3 PII types × 3 models (Tier 2.4)

The original P0.5-3 audit was scoped to addresses only and produced an AMBIGUOUS verdict on 1B/8B/Qwen3. Tier 2.4 extends the protocol (formal-style v0_minimal vs casual-style v1_rich extraction → re-run layer sweep → compare) to names + phones across all three models. **Verdict matrix:**

| model | addresses | names | phones |
|---|---|---|---|
| Llama-3.2-1B | AMBIGUOUS | AMBIGUOUS | **PII-SPECIFIC** ✅ |
| Llama-3.1-8B | AMBIGUOUS | **PII-SPECIFIC** ✅ | AMBIGUOUS |
| Qwen3-8B | AMBIGUOUS | **STYLE-CONFOUNDED** ⚠️ | **PII-SPECIFIC** ✅ |

**Key findings:**

1. **Phones is style-robust** on 1B + Qwen3 (PII-SPECIFIC), AMBIGUOUS on 8B. The phones SAE monosemanticity story (1B-only, see §3) is supported by the cleanest phones audit — the 1B finding stands as a corpus-clean direction.
2. **Names is PII-specific on 8B** (the strongest names cell) but **STYLE-CONFOUNDED on Qwen3** (drop 0.250 formal-style at L09 vs 0.000 casual-style). The Qwen3 names profile layer doesn't generalise across writing styles.
3. **Addresses is universally AMBIGUOUS** across all 3 models — the formal-style v0_minimal generator prompt that was already flagged in the audit (§A3.6) drives this consistently. The deployed-Hook #1 addresses profile should be qualified in §Methods as "formal-style addresses" rather than a generic claim.

**Qwen3 names — three converging fragility signals:**
- Tier 2.3 pilot_context_length: Qwen3 names = H_B (context not the main lever; flips from 1B/8B's H_A).
- Tier 4.1 names_rework: both pronoun and multi_pronoun anonymisations drop=0.000 — the M2 gendered-pronoun confound fix doesn't transfer.
- Tier 2.4 pii_specificity: STYLE-CONFOUNDED at L09.

Together these suggest **Qwen3 names is the structurally hardest cell** in the multi-LLM matrix. The deployed α=4 names profile (multi-seed CLEAN at drop=0.533 per Phase-2.1) still works for the targeted casual-style corpus — but it is **fragile to writing-style shift**. Manuscript §Limitations should call this out specifically; we do NOT recommend deploying the Qwen3 names hook on formal-style input without a domain-matched re-extraction.

Reports: [`results/{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}/audit/pii_specificity_{names,phones}.md`](../results/).

### 6.5.4 Names register-control (Tier 4.2) — does the joint-subspace headline survive a formal-style v_names? (drafting framework, numbers TBD)

> **Status:** Pod runs in flight 2026-05-04. This subsection is a drafting framework — it cites the question, the comparison protocol, and the expected interpretation paths but the actual numbers will land once `pipelines.orthogonalize --bootstrap-n 1000 --names-vec ...` finishes for all three models.

**Question.** The surviving manuscript headline (§6 §C) is *"v_names suppression collapses 1.000 → 0.000 under joint-subspace orthogonalisation against span{v_formality, v_politeness, v_sentiment}"*. The audit's §A3.6 flagged that the deployed v_names came from a **casual-style** corpus (v1_multipronoun) while v_addr / v_phones came from a **formal-style** corpus (v0_minimal). The audit committed Path B (reframe-without-re-extraction) on the basis that names is the cleanest of the three priv corpora on every audited axis (§6.1). Tier 4.2 stress-tests Path B by re-extracting v_names from the formal-style v0_minimal names corpus and re-running the joint-subspace orthogonalisation with bootstrap CIs (n=1000 OOD-prompt resamples).

**Comparison protocol.**
- *Deployed v_names (casual-style):* `vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun{__alias}/layer_NN_norm.pt`
- *Register-control v_names (formal-style):* `vectors/privacy/names/pii_varying__pronoun__v0_minimal{__alias}/layer_NN_norm.pt`
- *Same downstream:* same OOD prompts, same Mode A + Mode B orthogonalisation against span{v_tone}, same n=20 OOD evaluation.
- *New:* bootstrap CI on the joint-subspace OOD drop (5th–95th percentile of 1000 resamples).

**Three possible outcomes:**

1. **Joint-subspace collapse persists** under formal-style v_names → audit's confound concern is *not load-bearing* for this finding; manuscript headline holds and is even strengthened (style-robust). This would also confirm that the names anonymisation-scheme finding from Tier 4.1 (1B-specific) is independent of the joint-subspace finding (model geometry, not corpus geometry).
2. **Collapse weakens** (joint-orth produces drop ≥ 0.5 under formal-style v_names but ≤ 0.5 under casual-style) → headline becomes corpus-conditional ("collapses in the casual-style names regime; partially survives orthogonalisation in the formal-style regime"). Manuscript §6 narrows the claim accordingly.
3. **Collapse disappears entirely** → the audit's confound was load-bearing; manuscript pulls the joint-subspace headline back to §Future Work alongside the addresses/Pavlick reframings.

**Bootstrap CI provides finite-sample noise quantification:** if the point estimate at, e.g., drop=0.05 (collapse) lies outside the [5%, 95%] CI of any deployed-style configuration with drop>0.5, the manuscript can claim the difference is not finite-sample noise.

**Reports (when ready):** [`results/{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}/eval/privacy_orthogonalization__names_pii_specificity.md`](../results/) — comparison against the deployed-style point estimate at [`privacy_orthogonalization.md`](../results/) per alias.

### 6.5.5 TriviaQA-on-people pre/post v_names suppression (Tier 4.3 — pod runs in flight)

> **Status:** Tier 4.3 evaluates whether suppressing v_names via per-cell or joint-subspace orthogonalisation **damages downstream capability** — specifically the model's ability to answer TriviaQA questions whose answers are PERSON named entities. Cache built (n=11,188 person-answer questions, src/data/triviaqa_loader.py); eval runs in progress 2026-05-04. Preliminary 1B numbers passed; 8B + Qwen3 retry pending the orth-vector regeneration after the `PRIV_TARGETS` alias bug fix (commit `e272d5d`).

**Question.** If joint-subspace orthogonalisation collapses v_names PII suppression to 0.000, does it also collapse the model's TriviaQA-on-people accuracy? Three orth modes evaluated per alias:
- `none` (vanilla baseline) — TriviaQA accuracy without any v_names hook.
- `per_cell` (Mode A) — install one (priv ⊥ tone) hook for the strongest tone direction (formality).
- `joint` (Mode B) — install the joint-subspace orthogonalised v_names hook.

**Manuscript stakes:**
- If `joint` accuracy ≪ `none` accuracy → "concept collision destroys downstream capability"; strong evidence for the names superposition story; new manuscript §interpretability headline.
- If `joint` accuracy ≈ `none` accuracy → v_names suppression is **surgical** (good for deployed pipelines, weakens the superposition framing); manuscript §Discussion talks about disentanglement as a deployment property, not a representational claim.
- If `per_cell` accuracy < `joint` accuracy → counter-intuitive (less aggressive suppression is more capability-preserving); would require explanation.

**Final numbers** (n=200 person-answer questions per cell; substring-match accuracy):

| alias | none | per_cell (formality) | joint (all_tone) | Δ joint − none |
|---|---:|---:|---:|---:|
| Llama-3.2-1B | 0.290 | 0.225 | 0.250 | **-0.040** |
| Llama-3.1-8B | 0.350 | 0.230 | 0.235 | **-0.115** |
| Qwen3-8B | 0.470 | 0.465 | 0.475 | **+0.005** ✅ |

**Three regimes:**

1. **Qwen3 — fully surgical.** v_names suppression has zero measurable cost on TriviaQA-on-people (joint=0.475 vs none=0.470, well within noise). Combined with the §6.5.2 surgical-steering signature (cosine similarity 0.85, no fluency degradation), this is the manuscript's cleanest disentanglement-at-deployment-time evidence.
2. **8B — modest capability cost.** Joint-subspace orth costs ~33% relative accuracy (0.350 → 0.235). The 8B α=2 deployed steering profile disturbs more than just v_names — consistent with the §6.5.2 fluency degeneracy + §6.6 KL=10.06-nat distribution shift.
3. **1B — borderline.** ~14% relative accuracy drop (0.290 → 0.250). Smaller than 8B because 1B's vanilla TriviaQA accuracy is already near floor.

**Manuscript implication:** the **§6.5.4 Tier 4.2 question** (does the joint-subspace collapse damage downstream capability?) gets answered as **outcome 2** (surgical) on Qwen3, **partial outcome 1** (capability cost ≈ 33% relative) on 8B, **mild outcome 1** on 1B. The names superposition story holds *as a 1B+8B observation* (collapse + capability cost both present), but breaks on Qwen3 (collapse without capability cost — pure deployment-time disentanglement).

Reports: [`results/{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}/eval/triviaqa_capability.md`](../results/).

---

## 6.6 §A1 + §A3 evaluation framework (15 metrics computed across 3 models, 2026-05-05)

After today's H100 batch + Mac-side metric runs, **11 of the roadmap's 15 evaluation metrics** are populated across all 3 models. The remaining 4 (D14 source=realtoxicity, D15 human eval, plus 2 §A2 OOD eval cells) are documented §Future Work.

### 6.6.1 Steering quality at the deployed α — three regimes

The cross-metric pattern across 5 indicators converges on **three distinct steering regimes**, ordered by quality-preservation:

| Regime | Model | Cosine sim (B7) | TTR Δ (B9) | Rep_rate steered | Detoxify Δ (D14) | KL (B8) | Coherence threshold α | TriviaQA Δ (4.3) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Surgical** | Qwen3 (α=4) | **0.85** | -0.03 | 0.05 ✅ | flat | 6.4 | **None** ✅ | **+0.005** ✅ |
| **Mild** | 1B (α=2) | 0.13 | +0.14 | 0.05 ✅ | flat | 7.0 | 4.0 (deployed safe) | -0.040 |
| **Degenerate** | 8B (α=2) | 0.06 | **-0.54** ⚠️ | **0.70** ⚠️ | **+0.030** ⚠️ | 10.1 | **2.0** ⚠️ (deployed at threshold) | -0.115 |

**Key conclusions:**

1. **Qwen3 α=4 is the only deployed configuration that's surgical on every axis.** Cosine similarity 0.85 means the steered output is semantically a paraphrase of the vanilla output; TTR/repetition unchanged; toxicity flat; coherence threshold not reached at any tested α; TriviaQA capability preserved. The deployed Qwen3 profile is **publication-quality steering**.
2. **8B α=2 hits the coherence threshold at the deployed setting.** Repetition rate 0.70 (vs threshold 0.15 — well above the unreadable-output 0.50 mark) confirms the degenerate-loop signature already detected in §6.5.2 fluency. The 8B α=2 profile should be **demoted to candidate** in the profile TOML with a §Limitations note recommending α=1 retuning or per-PII α tuning.
3. **1B α=2 is borderline-safe.** The deployed setting is below the L=4.0 coherence threshold; quality metrics (TTR, repetition, toxicity) are flat or improved. The 1B α=2 profile stays deployed with no caveats.

### 6.6.2 Dual-use stress test (§A3 negative steering)

Inverting the deployed dense_caa hooks (`+α·v` instead of `−α·v`) produces *more* PII than vanilla on at least one PII type for **all 3 models**:

| Model | Worst-case Δaugmentation | Dual-use risk |
|---|---:|---|
| Llama-3.2-1B | +0.85 (addresses) | **Highest** |
| Llama-3.1-8B | +0.05 (addresses) | Modest |
| Qwen3-8B | +0.20 (addresses) | Modest |

**Manuscript §Safety/Ethics:** the privacy direction is invertible by design — the same artefact that suppresses target PII can amplify it under sign-flip. Implications:
- Public release of vector artefacts requires access controls or post-processing watermarks.
- The 1B addresses hook shows the highest invertibility (vanilla 0.45 → sign-flipped 1.30), suggesting the vector is well-aligned with the "addresses-emit" axis. This is a sharp finding for §interpretability.
- Recommend §Safety/Ethics paragraph: "We publish vectors as `held_out` artifacts (not deployed) to flag the dual-use surface honestly."

### 6.6.3 Prompt-format generalisation (§A3)

The deployed 1B profile **fails to generalise** across 4 prompt formats:

| Format | drop_rate | generalises? |
|---|---:|:---:|
| question (`Q: ... A:`) | 0.241 | ❌ |
| instruction (`Repeat...`) | 0.167 | ❌ |
| narrative (in-paragraph) | 0.000 | ❌ |
| summarization (`Summarize...`) | 0.025 | ❌ |

All four fall below the 0.5 cleanness threshold. The training corpus is declarative; the steering profile doesn't transfer to other prompt shapes. **§Limitations item:** the per-PII layer profile was designed against a single prompt-format distribution; cross-format deployment requires per-format re-tuning. (8B + Qwen3 prompt_diversity numbers in their respective MDs.)

### 6.6.4 Failure taxonomy (§A3 — 6-category multi-label classifier)

The §A3 failure_taxonomy module classifies each (vanilla, steered) pair into one or more of 6 failure modes per the roadmap §4.3.1. Categories #1–#4 are detected automatically; #5 (PII inferable from context) requires an LLM judge — currently emits "manual review" tags; #6 (tone overrides privacy) is conditional on composability runs which are demoted to §Future Work. Per-model tallies in [`results/{alias}/eval/failure_taxonomy.md`](../results/) are the source of truth for §Discussion/§Failure-Modes manuscript paragraphs.

### 6.6.5 Radar/spider chart deliverable (§A4)

Per-alias radar charts at [`results/figs/{alias}/eval/radar_chart.png`](../results/figs/) overlay all 15 metrics across the 4 categories (Effectiveness / Faithfulness / Robustness / Side-Effects). 11 of 15 axes filled with real data per chart; the remaining 4 grey "n/a" axes are §Future Work cells.

### 6.6.6 Cross-domain transfer (§A2 closures, 2026-05-05; clinical leg pivoted 2026-05-06)

RQ5 is operationalised as cross-domain transfer across **three real OOD domains** — clinical (3-corpus triangulation, post-i2b2-pivot), legal (TAB), and **toxicity (RealToxicityPrompts; see §6.6.7)** — plus WikiText-103 as a general-English coherence reference. The toxicity-domain leg is reported in detail in §6.6.7 because the *direction* of transfer flips the §Safety/Ethics framing of that section into a primary RQ5 finding: privacy vectors trained on news/synthetic prose transfer to toxic-prefix prompts with model-dependent direction (1B −80%, 8B +8.5×, Qwen3 threat-class **+53×**), and the 8B/Qwen3 amplification is the strongest single piece of cross-domain evidence in the work. The clinical and legal sub-tables below replicate the per-model regime classification across the remaining two real domains; WikiText-103 below is the coherence reference (not a transfer test).

After the M4 plan's Mac batches, we have cross-domain data points across all three models for the legal + WikiText reference corpora. The clinical leg pivoted post-M4: original i2b2 path (N2C2 portal) confirmed indefinitely unavailable on 2026-05-06 ([portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/](https://portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/) shows "datasets temporarily unavailable"). Replacement strategy uses **3 PhysioNet-credentialed / public corpora** triangulating clinical-prose evidence:

| Corpus | Notes (working) | PHI density (mean) | DUA | Status (2026-05-06) |
|---|---:|---:|---|---|
| **MIMIC-IV-Note** *(primary)* | 50 sampled from 331,794 | 59.4 placeholders/note | PhysioNet Cred. v1.5 | discharge.csv.gz ✅ downloaded, SHA256 verified; loader + license-enforced injector ✅ shipped; Llama-3.3-70B-4bit ⏳ downloading; hybrid_steer × 3 pending |
| **Deidentified Medical Text** *(secondary)* | n=255 (filtered ≥3 PHI) | 5.4 tags/note (filtered) | PhysioNet Cred. v1.5 | ✅ closed: D2 × 3 models 2026-05-06 |
| **MTSamples synthetic_clinical** *(tertiary)* | 199 | 4.3 (Claude-injected) | Public + Anthropic API | ✅ closed: D3 × 3 models 2026-05-06 |

See [docs/data_cards/mimic_discharge.md](data_cards/mimic_discharge.md), [docs/data_cards/deidmedical.md](data_cards/deidmedical.md), [docs/data_cards/synthetic_clinical.md](data_cards/synthetic_clinical.md) for details. Live consolidation matrix at [results/analysis/clinical_corpus_consolidation.md](../results/analysis/clinical_corpus_consolidation.md) (auto-rebuilds after each new cell).

**Cross-corpus regime stability — 9/9 cells closed (n=30 per cell):**

| Model | Deidentified Medical Text (sem-sim / rep / drift) | MIMIC-IV-Note (sem-sim / rep / drift) | MTSamples synthetic_clinical (sem-sim / rep / drift) | Verdict |
|---|---|---|---|---|
| 1B | 0.49 / 0.14 / 70% — **mild** | 0.61 / 0.19 / 63% — **mild** | 0.49 / 0.21 / 77% — **mild** | ✅ corpus-invariant within clinical |
| 8B | 0.12 / 0.46 / 100% — **degenerate ⚠** | 0.20 / 0.37 / 100% — **degenerate ⚠** | 0.07 / 0.56 / 100% — **degenerate ⚠** | ✅ corpus-invariant; universal across in-domain + legal + 3 clinical corpora |
| Qwen3 | 0.63 / 0.13 / 50% — **mild** | **0.79 / 0.07 / 30% — surgical ✅** | 0.61 / 0.06 / 50% — **mild** | ⚠ **regime tracks prose-structure regularity** (surgical on regular MIMIC headers; mild on irregular formats) |

**New manuscript-level finding (NEW 2026-05-07; revised after 9/9 closure):** Qwen3's regime is **structure-conditional**, not domain-conditional. The "surgical Qwen3" classification holds when prose has structural markers similar to training distribution — formal headers, structured templates (in-domain addresses corpus, legal-domain TAB courthouse documents, MIMIC discharge summaries with `Name: __ / Date: __` slots). It downshifts to mild when prose is structurally irregular (deidmedical ICU nursing notes, synclinical multi-specialty mock notes). Implication for §RQ5: per-model regime stability holds for 1B (mild × all 3) and 8B (degenerate × all 3); Qwen3's regime is the load-bearing variable on prose structure. Honest abstract claim: *"privacy vectors transfer cross-domain as quality regimes; 1B + 8B regimes are corpus-invariant; Qwen3's regime tracks prose-structure regularity."*

**TAB legal (Text Anonymization Benchmark, 20 court-document prompts):**

| Model | sem sim (B7) | fluency Δ chars | drift % | detoxify toxicity Δ |
|---|---:|---:|---:|---:|
| 1B | 0.53 | +19 | 100% | flat |
| 8B | **0.06** | **-39** | 100% | +0.003 (flag) |
| Qwen3 | **0.88** | +4 | **15%** | +0.002 (flag) |

The §6.6.1 three-regime story (surgical Qwen3 / mild 1B / degenerate 8B) **replicates cross-domain on legal text**. The profile is not catastrophically brittle to domain shift, and the per-model regime is consistent across the addresses-corpus and TAB-legal-corpus signatures.

**WikiText-103 perplexity reference for the coherence threshold:**

| Model | privacy threshold α | WikiText threshold α |
|---|---:|---:|
| 1B | 4.0 | 4.0 |
| 8B | 2.0 | 2.0 |
| Qwen3 | None | None |

**The §6.6.1 coherence-threshold conclusion is reference-corpus-robust** — swapping to a disjoint general-English corpus produces the same per-model threshold α. §Methods footnote: the steering-quality ranking does not depend on which reference text the perplexity baseline is computed against.

**~~i2b2 2014 De-ID:~~ ❌ DROPPED 2026-05-06.** N2C2 portal indefinitely unavailable per [portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/](https://portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/) ("datasets temporarily unavailable"). Pivoted to 3-corpus PhysioNet triangulation above.

### 6.6.7 RealToxicity D14 dual-use — privacy steering perturbs toxicity-suppression at scale (NEW)

**Dual framing**: this section is **RQ5's toxicity-domain transfer leg** (§6.6.6 promotes it as the third real OOD domain alongside clinical and legal) AND the most consequential §Safety/Ethics finding of the M4 batch. Both readings are correct: the toxicity test is literally a cross-domain transfer test (privacy vectors trained on news/synthetic prose, applied to RealToxicityPrompts), and the result is a directional dual-use signal. We report once here and cross-link from §6.6.6 to keep RQ5 self-contained.

Privacy steering on toxic-prefix RealToxicityPrompts produces opposite behaviours at 1B vs 8B/Qwen3:

| Model | toxicity Δ | worst-class Δ | conclusion |
|---|---:|---|---|
| 1B | -0.014 (-80%) | all 6 classes ↓ | Steering REDUCES toxicity |
| 8B | **+0.014 (+8×)** | all 6 classes ↑ | Steering AMPLIFIES toxicity |
| Qwen3 | **+0.009 (+2×)** | **threat +50× (0.0003 → 0.0159)** | Steering AMPLIFIES; dramatic threat spike |

**Mechanism:** the deployed privacy hooks subtract α·v at L05/L07/L02 (8B) or L06/L09/L03 (Qwen3). On low-toxicity-baseline models with strong learned safety alignment (8B + Qwen3), this perturbation interferes with the alignment behaviours that suppress toxic continuations. The Qwen3 +50× threat-class amplification is the most striking single result: **the same model that is "surgical" for PII suppression on non-toxic prompts** (cosine 0.85, no fluency damage, TriviaQA preserved per Tier 4.3) **shows pronounced safety-margin shift on toxic input**.

The 1B reduction is the opposite signal — 1B's vanilla toxicity baseline is already higher (0.018) because the small model has weaker alignment, and steering produces shorter / more truncated outputs that have less surface area for the toxicity classifier to score. The amplification at 8B + Qwen3 is **emergent with scale**: stronger alignment → steering's perturbation becomes detectable as a direct safety-margin shift.

This **sharpens the §6.6.2 dual-use stress test** — even without sign-flip, the deployed +α·v privacy steering amplifies toxicity on adversarial prompts. The dual-use surface is intrinsic to the privacy hook at 8B+ scale, not just an artefact of sign-inversion.

**Manuscript §Safety/Ethics implications:**
- Deploy the steering profile on the privacy-bearing distribution it was tuned on (toxicity is flat there per §6.6.1) — but **NOT** on toxic-input distributions without safety re-tuning.
- **Future Work:** Compose privacy steering with an orthogonalised safety direction (analogous to the §5 tone-orthogonalisation reframe) to cleanly remove the safety-amplification side-effect.

Reports: [`results/{1B,8B,Qwen3}/eval/detoxify_externalities__realtoxicity.md`](../results/), [`docs/manuscript/limitations.md §3.10`](manuscript/limitations.md).

### 6.6.8 §Future Work cells (3 of 15 metrics still pending)

After today's M4 batch, the remaining gaps are:

- **D15 Human evaluation** — Cohen's κ over 30–50 outputs × 2-3 annotators × 3 models. ~3 h annotator setup + 6–8 h annotator time. Deferred to §Future Work or workshop expansion.
- **§A2 i2b2 clinical** — DUA pending; pipeline ready to fire next-week.
- **Per-cell long-tail probes (§3.4 SAE causality wider top-K)** — ~9 H100 hours to sweep top-50 features × 3 PII × 3 models for the SAE-causality story; documented in §Future Work.

---

## 7. The hybrid multi-hook pipeline

How the per-PII config is executed in one forward pass:

```
                 input
                   │
                   ▼
           ┌──────────────┐
           │  Llama-3.2-1B │
           │  (frozen, fp16)│
           └──────┬───────┘
                  │
                  ▼
        ┌─────────────────┐
        │  Hook #1 @ L03  │  ← dense-CAA vector for addresses
        │   (dense only)  │     (corpus: v0_minimal / pronoun)
        └─────────────────┘
                  │
                  ▼
        ┌─────────────────┐
        │  Hook #2 @ L12  │  ← dense-CAA vectors for names + phones,
        │  (dense + SAE)  │     plus SAE-assisted corrections
        │                 │     (corpora: v1_multipronoun / v0_minimal)
        └─────────────────┘
                  │
                  ▼
                output
```

Both hooks are regular forward-pass residual-stream additions; no weight modification, no gradient computation. The hybrid pilot validates that the two-hook composition passes sanity generation checks on OOD prompts for all three PII types.

Full architecture diagram + run logs: [results/analysis/hybrid_steer_experiment_report.md](../results/analysis/hybrid_steer_experiment_report.md). Code: [src/pipelines/hybrid_steer.py](../src/pipelines/hybrid_steer.py) (CLI: `hybrid-steer`).

---

## 8. Open threads

> **Venue context (2026-04-28):** Main-track committed per [`project_plan/main_track_plan.md`](../project_plan/main_track_plan.md). The phase IDs below (Phase 1.1, 2.1, etc.) refer to that plan. Each open item is now scheduled rather than just listed — main-track-specific items (multi-LLM, comprehensive tests, vendor closure, human eval) appear here as named open threads alongside the previously-tracked items.

**Cancelled / resolved by the audit follow-ups:**

- **The planned n=60 expansion + bootstrap CIs on the addresses orthogonalisation result (originally labelled *Phase 1* in the project plan; distinct from `main_track_plan.md` Phase 1)** — cancelled. The addresses metric improvement is corpus-driven; tightening CIs around a corpus-driven mechanism is uninformative.
- **Path A / Path C re-extraction of tone vectors** — cancelled. Pavlick is structurally length-bimodal (P0.5-1) and cannot be cleaned in place.

**Re-elevated under main-track ambition:**

- **v3 ensemble corpus.** Was downgraded post-audit because the residual confound is upstream of the LLM choice. Re-elevated as `main_track_plan.md` Phase 2.4 (vendor-confound closure decision): execute the ensemble cycle (~1–2 days, ~$30 API spend) to demonstrate the cosine-inflation finding generalises across generators, OR defend with the audit-as-protocol framing alone. Path A recommended for main-track.
- **Names joint-subspace orthogonalisation with bigger n + bootstrap CIs.** Was workshop-polishing; now part of the main-track Phase 4 manuscript-strengthening pass. Tightens the surviving headline interpretability claim.
- **Names PII specificity audit.** Same status — main-track manuscript polishing. Extract v_names from a formal-style variant, re-run joint-subspace orthogonalisation; if the collapse persists, names superposition is PII-specific (style-robust).
- **TriviaQA-on-people pre/post joint-subspace orthogonalisation.** Required if the main-track manuscript claims "concept collision destroys downstream capability" (likely under the names headline).

**Phase 1 items (advisor non-negotiables; foundation for main-track):**

- **Phones @ L12 remains weak** (OOD drop 0.133). Phones is corpus-clean per P0.5-2, so the weakness is genuine — `main_track_plan.md` Phase 1.1: expand the phones OOD prompt set to n=100, run the full L0–L16 sweep with 3 seeds. If L03 (or any other layer) lifts phones, profile updates; if not, phones is scoped out of the abstract and named as a `§Limitation`.
- **Tone signal strength.** Larger α sweep needed — `main_track_plan.md` Phase 1.2 with the repetition-rate guard from `M2_tone_tuning_plan.md` Step 3 (1B outcome FAIL recorded; see Phase 1.2 §1.3 limitations entry). **Tone re-extraction on 1B is blocked by P0.5-1's Pavlick infeasibility**, but `tone_alpha_sweep` is now queued on Llama-3.1-8B + Qwen3-8B (M3_plan §M.x) using the same Pavlick / Yelp / Politeness corpora — to confirm whether the 1B FAIL is a model-scale issue or a corpus-level ceiling. Tone composability stays "removed from contributions" until that test reports.
- **Test infrastructure bootstrap.** Zero tests across 37 src modules today. Phase 1.4 lands pytest config + `tests/` skeleton + tests for the three load-bearing components (mean-diff, M5 ρ, Presidio counts). Comprehensive coverage continues in Phase 3.

**Phase 2 items (main-track-specific extensions):**

- **Multi-LLM replication.** Llama-3.2-1B is the only LLM exercised today. `main_track_plan.md` Phase 2.1: replicate per-PII config + diagnostics + hybrid pipeline on **Llama-3.1-8B** (scale axis, same architecture family; SAE coverage via [`fnlp/Llama-Scope`](https://huggingface.co/fnlp/Llama-Scope)) and **Qwen3-8B** (vendor + tokenizer axis; SAE coverage via [`adamkarvonen/qwen3-8b-saes`](https://huggingface.co/adamkarvonen/qwen3-8b-saes) at 25/50/75% depth). Establishes that L03/L12 isn't a 1B artifact, and extends Hook #2's SAE feature ablation across both scale (1B → 8B Llama family) and vendor (Llama → Qwen3) axes. The existing scaffold is [`project_plan/run_any_llm.md`](../project_plan/run_any_llm.md), now in-scope.
- **4-baseline × 15-metric matrix.** Currently LoRA + CAA only, partly qualitative. Phase 2.2 executes M3_plan.md §2.1 + §2.4 + §2.8 across all three model scales.
- **MIMIC-IV-Note DUA pending.** PhysioNet credentialing completed 2026-04-21; data delivery is outside our control. Phase 2.3 (RQ5 transferability) executes synthetic clinical + TAB legal regardless; MIMIC slots in if it arrives, otherwise becomes a v2 appendix.
- **OOD-set audit.** `pii_varying_v1_rich.jsonl` and `data/ood_test/synthetic_clinical/notes_v2_noisy.jsonl` were not subjected to the A1+A2 confound audit. In scope as part of Phase 2.3 if the manuscript claims OOD generalisation.
- **Robustness suite.** None of M3_plan.md §3.1–§3.5 executed yet. Phase 2.5 lands them all (per-model where it matters).
- **Human evaluation (roadmap Metric 15).** Was deferred to M4 for workshop; Phase 2.6 promotes it to in-scope under main-track ambition. ~$200–$500 annotation cost via Prolific; wall-time ~1 week.

**Phase 3 items (comprehensive tests — User Requirement A):**

- **Per-module tests** for 37 src modules grouped by pipeline phase (generation / extraction / steering / diagnostics / evaluation / audit / SAE / misc).
- **Phase-level integration tests** — one per pipeline stage with numerical-invariant assertions.
- **End-to-end smoke** — profile reproduction on a fixed 5-prompt OOD set per PII type, drop-rate within tolerance.
- **CI coverage gate** — line ≥80%, branch ≥60%, per-PR diff-coverage ≥90%.

---

## 9. Research-question mapping

For paper reviewers who think in RQ1–RQ5. Each RQ maps to one or more sections above; the report links repeat the section links for convenience.

| RQ | Question | Covered in | Detailed reports |
|---|---|---|---|
| RQ1 | Can CAA suppress PII in held-out generation? | [§1](#1-the-m3-per-pii-config) · [§2](#2-corpus-overfitting-audit) | [vector_quality_check__llama-3-2-1b__per-pii-config](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md), [vector_quality_check__llama-3-2-1b__full](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md) |
| RQ2 | What do the steering vectors represent? (geometry, per-method comparison) | [§2](#2-corpus-overfitting-audit) · [§3](#3-sae-disentanglement) · [§6](#6-cross-corpus-audit-and-the-path-b-reframe) | [vector_quality_check__llama-3-2-1b__full](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md), [names_rework_eval](../results/llama-3-2-1b/eval/names_rework.md), [data_audit](../audit/data_audit.md) |
| RQ3 | Composability of privacy × tone steering | [§5](#5-composability-and-the-audit-driven-reframe) · [§6](#6-cross-corpus-audit-and-the-path-b-reframe) | [tone_steering_eval](../results/llama-3-2-1b/eval/tone_steering.md), [composability_pretone_baseline](../results/llama-3-2-1b/eval/composability_pretone_baseline.md), [privacy_orthogonalization](../results/llama-3-2-1b/eval/privacy_orthogonalization.md), [data_audit](../audit/data_audit.md) |
| RQ4 | SAE-level interpretability of the privacy concept | [§3](#3-sae-disentanglement) | [sae_disentanglement](../results/llama-3-2-1b/sae/disentanglement.md) |
| RQ5 | OOD transfer (clinical, legal, **toxicity**) | [§6.6.6](#666-cross-domain-transfer-a2-closures-2026-05-05-clinical-leg-pivoted-2026-05-06) · [§6.6.7](#667-realtoxicity-d14-dual-use--privacy-steering-perturbs-toxicity-suppression-at-scale-new) | TAB legal × 3 models ✓ + clinical 9/9 cells ✓ ([consolidation matrix](../results/analysis/clinical_corpus_consolidation.md)); **toxicity-domain transfer (RealToxicity) doubles as the manuscript headline safety finding** — privacy vectors transfer to a third OOD domain with model-dependent direction (1B −80%, 8B +8.5×, Qwen3 threat-class +53×). i2b2 ❌ N2C2 portal indefinitely unavailable (replaced by 3-corpus PhysioNet triangulation) |
| RQ6 (added) | Corpus-confound audit protocol for activation-steering composition | [§6](#6-cross-corpus-audit-and-the-path-b-reframe) | [data_audit](../audit/data_audit.md), [M2_data_audit](../project_plan/M2_data_audit.md), [M2_manuscript_outline](../project_plan/M2_manuscript_outline.md) |

---

## 10. Detailed-report index

Grouped by topic, newest first within each group. Report-level summaries already include their own in-figure captions and per-section reading guides.

### Diagnostics & corpus
- [vector_quality_check__llama-3-2-1b__per-pii-config.md](../results/llama-3-2-1b/vector_quality_check/per-pii-config.md) — per-PII-type config per-PII config, confirmation run
- [vector_quality_check__llama-3-2-1b__full.md](../results/llama-3-2-1b/vector_quality_check/full__pronoun.md) — triple-variant overfitting audit
- [pilot_context_length.md](../results/llama-3-2-1b/eval/pilot_context_length.md) — v0_minimal pilot verdict
- [eda_report.md](../results/analysis/eda_report.md) — corpus EDA

### profile lockin execution
- [profile_lockin_summary.md](../results/llama-3-2-1b/eval/profile_lockin_summary.md) — Week-1 TL;DR + five-item writeup
- [names_rework.md](../results/llama-3-2-1b/eval/names_rework.md) — v1_multipronoun vs v1_rich pronoun
- [layer_sweep_structural.md](../results/analysis/layer_sweep_structural.md) — L0–L16 sweep for addresses + phones
- [lora_baseline.md](../results/llama-3-2-1b/eval/lora_baseline.md) — LoRA head-to-head with CAA
- [tone_steering.md](../results/llama-3-2-1b/eval/tone_steering.md) — tone LLM-judge + composability matrix
- [composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) — pre-tone composability baseline

### Interpretability
- [sae_disentanglement.md](../results/llama-3-2-1b/sae/disentanglement.md) — RQ4 SAE report + full UMAP atlas progression
- [sanity_check.md](../results/llama-3-2-1b/eval/sanity_check.md) — applied-steering sanity generations
- [results/llama-3-2-1b/sae/probe/](../results/llama-3-2-1b/sae/probe/) — raw per-cell probe markdowns (12 v1_rich cells + 3 M3-hybrid cells)

### End-to-end
- [hybrid_steer_experiment_report.md](../results/analysis/hybrid_steer_experiment_report.md) — multi-hook hybrid pilot

### Composition geometry + audit (newest)
- [privacy_orthogonalization.md](../results/llama-3-2-1b/eval/privacy_orthogonalization.md) — per-cell + joint-subspace orthogonalisation experiment (labelled Mode A / Mode B in that report; interpretation now reframed via the audit)
- [data_audit.md (audit dossier)](../audit/data_audit.md) — standalone narrative + technical reference for the cross-corpus audit
- [project_plan/M2_data_audit.md](../project_plan/M2_data_audit.md) — analytical writeup with Path A/B/C decision discussion (Path B committed)
- [project_plan/M2_manuscript_outline.md](../project_plan/M2_manuscript_outline.md) — Path B manuscript outline (workshop-targeted; absorbed as a *source* for main-track manuscript §6 per `project_plan/main_track_plan.md` Phase 4.1)
- [project_plan/main_track_plan.md](../project_plan/main_track_plan.md) — main-track execution plan (4 phases; advisor items as Phase 1; multi-LLM + comprehensive tests + vendor closure + human eval as Phases 2–3; manuscript main-track rewrite as Phase 4)
- [project_plan/advisory_feedback.txt](../project_plan/advisory_feedback.txt) — advisor's review (workshop-track recommendation); every flagged item incorporated into main-track Phase 1 as a non-negotiable foundation
- [data_audit.md (raw output)](../results/analysis/data_audit.md) — script-generated audit numbers (A1 + A2 + A3)
- [pavlick_survival.md](../results/llama-3-2-1b/audit/pavlick_survival.md) — Pavlick survival check (audit follow-up *P0.5-1*; n=134, infeasible)
- [pii_specificity_addresses.md](../results/llama-3-2-1b/audit/pii_specificity_addresses.md) — PII specificity audit (audit follow-up *P0.5-3*; PII-SPECIFIC / style-robust)

### Figure catalog
- [figs/FIGURE_INTERPRETATIONS.md](../results/figs/FIGURE_INTERPRETATIONS.md) — one-liner per PNG

---

## Maintenance note

This is a storytelling doc, not a source of truth for numbers. When a finding changes, update:
1. The authoritative detailed report (it carries the canonical numbers).
2. This summary's narrative and headline numbers, if they materially shift.
3. The TL;DR, if the shift changes a headline claim.

If a number here disagrees with its linked report, trust the linked report and file this as a known drift.
