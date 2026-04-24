# Privacy Steering — Results Summary

**Status:** 2026-04-24 · M2 complete · M3 Week-1 complete · Hybrid pilot + UMAP atlas landed.

Narrative index for what the project has found so far, with embedded headline figures and links to the detailed reports. Sibling of [docs/architecture.md](architecture.md) (which covers design and decisions). This doc is the storytelling view; the linked reports are authoritative for numbers — if a number in this summary looks stale, trust the detailed report.

---

## TL;DR — five headline findings

1. **The project's biggest single win: addresses at L03 dense-CAA.** Switching from the M2 uniform-L12 configuration to a per-PII-type recipe lifted addresses OOD target-entity suppression from **0.315 → 0.821** (+0.51 absolute). See [§1](#1-the-m3-primary-recipe).
2. **Overfitting audit: no single-corpus winner.** Names' artifact lives in the singular-they pronoun scheme (not context length); addresses and phones improve dramatically when context is shortened. The per-PII recipe uses `v1_multipronoun`, `v0_minimal`, and `v0_minimal` respectively. See [§2](#2-corpus-overfitting-audit).
3. **SAE > dense CAA for structural PII.** Phones have **9/10 monosemantic** features at L08 and L12 (area-code + 555-exchange detectors); addresses 5–6/10. The dense unembedding-lens readout at L12 is garbage tokens for those two types — SAE is the better interpretability lens across all three PII categories. See [§3](#3-sae-disentanglement).
4. **Tone × structural-PII directions are near-parallel at L12** (cos = 0.99 for formality × addresses/phones) — compositional steering cannot happen at a single layer; the deployed path uses multi-layer hooks instead. See [§5](#5-composability).
5. **LoRA is strong but fragile.** Drop rate: names 1.00, phones 1.00, **addresses −0.33** (backfires — the rewrite prompt template biases toward LOCATION continuations). CAA is the lower-variance option; LoRA numbers are an upper bound reflecting 216-pair template memorisation, not robust generalisation. See [§4](#4-baselines--lora-vs-caa).

---

## 1. The M3 primary recipe

The per-PII-type recipe locked on 2026-04-23. This is what `src/privacy_steer_hybrid.py` steers with.

| PII type | corpus | anonymisation | steering layer | Hook | OOD drop | Δ vs M2 L12 |
|---|---|---|---:|:---:|---:|---:|
| names | v1_multipronoun | multi_pronoun | L12 | #2 (dense + SAE) | 0.717 | +0.03 |
| addresses | v0_minimal | pronoun | **L03** | **#1 (dense)** | **0.821** | **+0.51** ← project headline |
| phones | v0_minimal | pronoun | L12 | #2 (dense + SAE) | 0.133 | −0.07 |

**One sentence per PII type (why this recipe, not another):**

- **Names** — the M2 singular-they anonymisation surfaced a gendered-pronoun confound (M6 top tokens at L12: `her, herself, his, she, himself`). `v1_multipronoun` uniformly samples the pronoun class from {they, she, he} per row, which displaces those gendered tokens from the steering direction while preserving it (cos L12 = 0.93 between pronoun and multi_pronoun vectors). Layer choice L12 was unchanged — the pronoun rework fixed the *what* (content of the vector) without moving the *where*.
- **Addresses** — the v0_minimal context-length pilot found minimal-context pairs strictly better than v1_rich for addresses (M5 ρ drops 0.77 → 0.42). A full L0–L16 layer sweep then found L12 was actively *bad* for addresses (drop 0.08) while L03 was the clean peak (drop 1.00 on the sweep, 0.821 on the n=40 confirmation run). This is the project's largest single-step improvement.
- **Phones** — same corpus story as addresses (v0_minimal wins). Layer story is less clean: the sweep found L05 and L14 co-tied at 0.80 on n=20 prompts, but L14 collapsed to 0.13 on the n=30 confirmation set (small-sample artefact). The recipe reverted to L12 as the best robust choice, but phones remains the Week-2 priority for follow-up.

![OOD drop — M2 uniform-L12 vs M3 per-PII-type recipe](../results/figs/m3_primary/ood_drop_m2_vs_m3.png)

Full confirmation numbers: [results/diagnostics_m3_primary.md](../results/diagnostics_m3_primary.md). Week-1 execution log: [results/M3_week1_summary.md](../results/M3_week1_summary.md).

---

## 2. Corpus overfitting audit

**The reviewer concern that drove M2→M3.** Claude-generated v1_rich contrastive pairs showed strong Spearman ρ(BM25, cosine) coupling at L12: 0.59 / 0.77 / 0.93 across names / addresses / phones — textbook surface-form overfitting. We shipped a 6-metric diagnostic suite (M1 alignment/uniformity, M2 cross-vector cosine, M3 MMD vs AI4Privacy, M4 SSL-Mem, M5 BM25↔cosine Spearman, M6 logit-lens top tokens) and ran four corpus variants through it.

| Variant | Per-sentence register | Intervention |
|---|---|---|
| v1_rich | 15–25 words, conversational | M2 baseline |
| v2_noisy | v1_rich + deterministic post-hoc noise (casual_chat / rushed_clinical / ocr_noise / …) | Does post-hoc noise break surface-form coupling? |
| v0_minimal | 5–10 words, neutral | Does context-length shortening do the same cheaper? |
| v1_multipronoun | v1_rich pronoun rows + {they/she/he} uniform sampling | Does de-gendering the pronoun class clean the names vector? |

![Headline diagnostic summary at L12](../results/figs/diagnostics/summary_L12.png)

**Key takeaways:**

- **Noise augmentation (v2_noisy) reduces lexical coupling but doesn't rotate the steering direction** — cos(v_rich, v_noisy) ≥ 0.99 at L12 for all PII types, so v2 is a robustness win without methodology disruption.
- **Context shortening (v0_minimal) is the bigger lever for addresses and phones.** Δρ = −0.35 for addresses, −0.38 for phones. For names, Δρ = −0.063 — context length isn't where the artefact lives.
- **v1_multipronoun fixes the names-specific anonymisation-scheme confound** without regressing M5 or OOD drop rate — Δcos(L12) = 0.93 means same direction, M6 shows gendered pronouns displaced.

Full three-way audit (v0/v1/v2) with per-layer tables: [results/diagnostics_v0_vs_v1_vs_v2.md](../results/diagnostics_v0_vs_v1_vs_v2.md). Context-length pilot: [results/pilot_context_length_ablation.md](../results/pilot_context_length_ablation.md). Names rework: [results/names_rework_eval.md](../results/names_rework_eval.md). Structural-PII layer sweep: [results/layer_sweep_structural.md](../results/layer_sweep_structural.md).

---

## 3. SAE disentanglement

The story here has two components: **feature-level monosemanticity** (which we measured by hand-classifying top-10 max-activating contexts) and **topological structure** (which we read off a UMAP of the pretrained SAE decoder).

### 3.1 Monosemanticity per PII type

Using `chanind/sae-llama-3.2-1b-topk-res` (TopK k=10, d_sae=16384) applied at L08 and L12. Top-10 features per (pii_type × layer) cell were labelled by examining their top-3 max-activating 5-token contexts and classified {monosemantic / polysemantic / noise}.

![SAE monosemanticity counts](../results/figs/sae/sae_monosemanticity_counts.png)

- **Phones: 9/10 monosemantic at both L08 and L12** — area-code detectors (`310-555`, `206-555`, `415-`), 555-exchange + subscriber detectors (`-555-0178`), call-back frame + area code.
- **Addresses: 5–6/10** — house-number + street-suffix (`3475 Highland Avenue`), city-state, ZIP-code features at L12.
- **Names: 5–6/10** — BOS + full-name + `told me`, surname-detector frames.

Cross-cell feature overlap is near-zero (top-10 union across 6 cells = 56 unique features; only 2 repeat across cells). **SAE decomposes privacy into per-PII-type sub-features rather than a single "is-PII" feature.** Full per-cell tables and feature captions: [results/sae_disentanglement.md](../results/sae_disentanglement.md).

### 3.2 UMAP feature atlas

The chanind SAE decoder is a fixed pretrained artifact, so the UMAP *projection itself is corpus-independent*. What changes between figures is the **overlay** — which top-20 feature IDs we highlight, and from which contrastive corpus.

We report the atlas at the two steering hooks in parallel to the architecture: **L03 = Hook #1 (dense-CAA addresses)**, **L12 = Hook #2 (dense + SAE names + phones)**. The fuller embed_tokens → L00 → L03 → L08 → L12 progression is documented in [results/sae_disentanglement.md](../results/sae_disentanglement.md).

**L03 — Hook #1 depth (v1_rich overlay vs M3-recipe overlay):**

![SAE UMAP at L03 — uniform v1_rich overlay](../results/figs/sae/sae_umap_L03.png)

![Hybrid UMAP at L03 — M3-recipe overlay (addresses from v0_minimal / pronoun)](../results/figs/sae/hybrid_umap_L03.png)

*At L03 the SAE atlas is only partially specialised — a green-squares cluster for addresses is forming in one region but still shares territory with other PII types. The M3 overlay (bottom, recipe-aligned) lands in a visibly different region than the v1_rich overlay (top) — concrete evidence that corpus choice matters for which decoder rows the probe surfaces, even at the same layer.*

**L12 — Hook #2 depth (v1_rich overlay vs M3-recipe overlay):**

![SAE UMAP at L12 — uniform v1_rich overlay](../results/figs/sae/sae_umap_L12.png)

![Hybrid UMAP at L12 — M3-recipe overlay (names v1_multipronoun + phones v0_minimal)](../results/figs/sae/hybrid_umap_L12.png)

*At L12 the three PII types occupy visibly separate regions of decoder-space under both overlays — topological confirmation of the near-zero cross-cell feature-overlap finding. The hybrid L12 figure omits addresses on purpose: Hook #1 (not Hook #2) handles addresses in the deployed recipe.*

Full atlas progression (embed_tokens → L00 → L03 → L08 → L12) including the pre-transformer token-embedding baseline: [results/sae_disentanglement.md](../results/sae_disentanglement.md) §Figures.

---

## 4. Baselines — LoRA vs CAA

End-to-end LoRA baseline (rank-16, q_proj + v_proj, 216 train / 24 holdout pairs, 2 epochs). Presidio-based OOD evaluator mirroring the CAA pilot protocol.

| PII type | CAA (M3 primary, n≥30) | LoRA |
|---|---:|---:|
| names | 0.717 | **1.00** |
| addresses | **0.821** | **−0.33** ← backfires |
| phones | 0.133 | **1.00** |

**Reading:** LoRA dominates on names and phones but emits *more* LOCATION entities than the vanilla base on addresses — the rewrite prompt template biases the model toward location-like continuations. LoRA holdout loss reaches **0.0001 after 1 epoch** on the 216-pair corpus, signalling template memorisation. For the manuscript's baselines section, LoRA numbers should be reported with a fragility caveat: upper bound under single-template memorisation, not robust OOD generalisation. CAA produces smaller but more predictable effects.

Full training + eval: [results/lora_baseline_eval.md](../results/lora_baseline_eval.md).

---

## 5. Composability

Two M3 Week-1 results that jointly constrain how privacy × tone composition can deploy.

**Tone signal is weak in the small base model.** Maximum Likert shift across 3 tone dimensions × 2 directions = 0.47 (politeness / high). Formality / high is ~0. The tone vectors are directionally correct for politeness and sentiment but not strong enough to cleanly survive a judge without larger α.

**Tone and privacy directions are not orthogonal.** At L12:

![Composability matrix](../results/figs/tone/composability_matrix.png)

cos(v_formality, v_address) = **0.99**. cos(v_formality, v_phones) = **0.99**. These are near-parallel — at a single steering layer, (privacy + tone) would compete for the same residual-stream axis. **This forces multi-layer composition:** the deployed path uses privacy at L03/L12 and tone at L12, with an explicit pre-tone baseline measured in [results/step0_composability_audit.md](../results/step0_composability_audit.md) to check that layering doesn't re-introduce interference.

Full tone eval + composability: [results/tone_steering_eval.md](../results/tone_steering_eval.md).

---

## 6. The hybrid multi-hook pipeline

How the per-PII recipe is executed in one forward pass:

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

Full architecture diagram + run logs: [results/hybrid_steer_experiment_report.md](../results/hybrid_steer_experiment_report.md). Code: [src/privacy_steer_hybrid.py](../src/privacy_steer_hybrid.py).

---

## 7. Open threads

- **Phones @ L12 remains weak** (OOD drop 0.133). Week-2 priority is to expand the phones OOD prompt set to ≥100 and re-run the layer sweep — the current L12 pick is the least-bad *stable* option, not a strong one.
- **MIMIC-IV-Note DUA pending.** PhysioNet credentialing completed 2026-04-21; data delivery is outside our control. If it arrives before M3 Week 6, clinical OOD evaluation lands as RQ5; if not, synthetic clinical carries RQ5 alone and MIMIC becomes a v2 appendix.
- **v3 ensemble scope downgraded.** The v0_minimal pilot showed context-shortening achieves most of what ensemble + real-text anchoring was designed to provide. v3 remains relevant only for names (the H_B case where context isn't the lever) and is no longer critical path.
- **Tone signal strength.** Larger α sweep needed; possibly re-extract tone vectors on a larger contrastive corpus.
- **Cross-layer composition of tone + privacy.** Multi-layer path sketched but not evaluated end-to-end; Week-2 work.

---

## 8. Research-question mapping

For paper reviewers who think in RQ1–RQ5. Each RQ maps to one or more sections above; the report links repeat the section links for convenience.

| RQ | Question | Covered in | Detailed reports |
|---|---|---|---|
| RQ1 | Can CAA suppress PII in held-out generation? | [§1](#1-the-m3-primary-recipe) · [§2](#2-corpus-overfitting-audit) | [diagnostics_m3_primary](../results/diagnostics_m3_primary.md), [diagnostics_v0_vs_v1_vs_v2](../results/diagnostics_v0_vs_v1_vs_v2.md) |
| RQ2 | What do the steering vectors represent? (geometry, per-method comparison) | [§2](#2-corpus-overfitting-audit) · [§3](#3-sae-disentanglement) | [diagnostics_v0_vs_v1_vs_v2](../results/diagnostics_v0_vs_v1_vs_v2.md), [names_rework_eval](../results/names_rework_eval.md) |
| RQ3 | Composability of privacy × tone steering | [§5](#5-composability) | [tone_steering_eval](../results/tone_steering_eval.md), [step0_composability_audit](../results/step0_composability_audit.md) |
| RQ4 | SAE-level interpretability of the privacy concept | [§3](#3-sae-disentanglement) | [sae_disentanglement](../results/sae_disentanglement.md) |
| RQ5 | OOD transfer (clinical, legal) | not yet — awaiting MIMIC DUA; synthetic clinical scaffolded | (pending) |

---

## 9. Detailed-report index

Grouped by topic, newest first within each group. Report-level summaries already include their own in-figure captions and per-section reading guides.

### Diagnostics & corpus
- [diagnostics_m3_primary.md](../results/diagnostics_m3_primary.md) — M3 primary per-PII recipe, confirmation run
- [diagnostics_v0_vs_v1_vs_v2.md](../results/diagnostics_v0_vs_v1_vs_v2.md) — triple-variant overfitting audit
- [pilot_context_length_ablation.md](../results/pilot_context_length_ablation.md) — v0_minimal pilot verdict
- [eda_report.md](../results/eda_report.md) — corpus EDA

### M3 Week-1 execution
- [M3_week1_summary.md](../results/M3_week1_summary.md) — Week-1 TL;DR + five-item writeup
- [names_rework_eval.md](../results/names_rework_eval.md) — v1_multipronoun vs v1_rich pronoun
- [layer_sweep_structural.md](../results/layer_sweep_structural.md) — L0–L16 sweep for addresses + phones
- [lora_baseline_eval.md](../results/lora_baseline_eval.md) — LoRA head-to-head with CAA
- [tone_steering_eval.md](../results/tone_steering_eval.md) — tone LLM-judge + composability matrix
- [step0_composability_audit.md](../results/step0_composability_audit.md) — pre-tone composability baseline

### Interpretability
- [sae_disentanglement.md](../results/sae_disentanglement.md) — RQ4 SAE report + full UMAP atlas progression
- [sanity_check.md](../results/sanity_check.md) — applied-steering sanity generations
- [results/sae_probe/](../results/sae_probe/) — raw per-cell probe markdowns (12 v1_rich cells + 3 M3-hybrid cells)

### End-to-end
- [hybrid_steer_experiment_report.md](../results/hybrid_steer_experiment_report.md) — multi-hook hybrid pilot

### Figure catalog
- [figs/FIGURE_INTERPRETATIONS.md](../results/figs/FIGURE_INTERPRETATIONS.md) — one-liner per PNG

---

## Maintenance note

This is a storytelling doc, not a source of truth for numbers. When a finding changes, update:
1. The authoritative detailed report (it carries the canonical numbers).
2. This summary's narrative and headline numbers, if they materially shift.
3. The TL;DR, if the shift changes a headline claim.

If a number here disagrees with its linked report, trust the linked report and file this as a known drift.
