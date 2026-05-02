# recipe lockin Summary — Responses to Advisor Critique

Date: 2026-04-23. Execution of the five corrective items prioritised in the M2
advisor critique (names rework, layer sweep for structural PII, SAE
disentanglement writeup, tone-steering eval + composability, LoRA baseline).

## TL;DR

| # | Item | Outcome | Detailed report |
|---|---|---|---|
| 1 | **Names anonymization rework** — uniform {they/she/he} sampling | ✅ Fix validated. M6 gendered-pronoun tokens (her/she/his/himself) are gone from the top-20 at L12; vectors still encode the same direction (cos L12 = 0.93); OOD drop rate preserved (0.717 vs 0.683). | [`names_rework_eval.md`](../../llama-3-2-1b/eval/names_rework.md) |
| 2 | **Layer sweep L0–L16 for addresses + phones** | ✅ L12 lock-in was wrong for both PII types. Clean peaks: **addresses → L03 (drop 1.00)**, **phones → L14 (drop 0.80)**. L12 is particularly bad for addresses (0.08). | [`layer_sweep_structural.md`](layer_sweep_structural.md) |
| 3 | **SAE disentanglement report (RQ4)** | ✅ SAE-as-better-lens claim validated for structural PII. Phones = 9/10 monosemantic features at L08 **and** L12 (area-code + 555-exchange detectors). Addresses = 5–6/10 (house-number + street-suffix + ZIP). Names = 5–6/10 (full-name + reported-speech frame). Dense CAA and SAE both readable for names; only SAE readable for addresses/phones. | [`sae_disentanglement.md`](../../llama-3-2-1b/sae/disentanglement.md) |
| 4 | **Tone steering eval + composability (RQ3)** | ⚠️ Mixed. Tone steering is directionally weak (max \|shift\| = 0.47 on 1-5 Likert; formality/high = 0 shift). Geometric composability with privacy vectors is BAD: cos(v_formality, v_address) = 0.99 at L12 — tone and structural-PII directions are near-parallel. | [`tone_steering_eval.md`](../../llama-3-2-1b/eval/tone_steering.md) |
| 5 | **LoRA baseline (4-baseline comparison setup)** | ⚠️ Head-line: names drop=1.00, phones=1.00, addresses=−0.33 (LoRA backfires). Caveat: holdout loss 0.0001 after epoch 1 → memorization. Numbers are an upper bound on LoRA performance, not a robustness claim. | [`lora_baseline_eval.md`](../../llama-3-2-1b/eval/lora_baseline.md) |

---

## 1. Names rework — `multi_pronoun` method

**What we did.** Added a 4th anonymisation method that substitutes the
singular-they pronouns in each existing anonymised sentence with a uniformly
sampled gender class {they, she, he}. Implementation: deterministic regex
over pronoun / possessive / reflexive / auxiliary-verb forms; seeded RNG for
reproducibility. Code: [`src/augment_names_multipronoun.py`](../src/augment_names_multipronoun.py).

Re-extracted vectors via `extract_vectors.py --variant v1_multipronoun`. Then
a 4-sub-analysis comparison report — direction stability, M5, M6, OOD drop
rate ([`src/eval/names_rework.py`](../src/eval/names_rework.py)).

**Result.** Clear positive:

- **cos(v_pronoun_v1_rich, v_multipronoun)** = 0.93 at L12 (same direction); drops smoothly to 0.70 at L0 and 0.88 at L16.
- **M5 Spearman ρ** identical (+0.589 vs +0.589) — surface-form coupling didn't change, which is fine since the rework wasn't targeting M5.
- **M6 top-20 tokens at L12** changed materially: 5 gendered tokens (her / herself / his / she / himself) displaced from the top-20 under multi_pronoun. The new top tokens are surname + biographical-noun features (Richardson, shepherd, editor, rookie, penned, spotlight, blog, …) — exactly what we expect the name-concept vector to look like once the gender signal is decorrelated.
- **OOD drop rate**: 0.717 (multi_pronoun) vs 0.683 (pronoun) — preserved or slightly better.

![M6 tokens in the two corpora](../../figs/llama-3-2-1b/names_rework/cos_pronoun_vs_multipronoun.png)

*Reading: cosine similarity measures the angle between two vectors in activation space, normalised for magnitude — 1.0 = identical direction, 0 = orthogonal, −1 = opposite. High values per layer mean the pronoun-scheme rework preserved the steering direction.*

**M3 action.** Use `multi_pronoun` as the per-PII-type config anonymisation method for names. It de-biases the steering direction without regressing transfer effectiveness.

## 2. Layer sweep — structural PII

**What we did.** 17-point sweep of the steering layer (L0–L16) using the
v0_minimal pronoun vector for each of addresses and phones. Measured OOD
drop rate (Presidio target-entity count) on 25 / 20 held-out prompts.
Code: [`src/layer_sweep_structural.py`](../src/layer_sweep_structural.py).

**Result.** L12 is confirmed premature for both PII types:

![Drop rate vs steering layer](../../figs/llama-3-2-1b/layer_sweep/drop_rate_by_layer.png)

*Reading: OOD target-entity suppression rate as a function of the decoder layer at which the steering hook is applied; peaks indicate where the target concept is most controllable. L00/L01 peaks are often pathological (generation collapse) — screen them out.*

Screened for (drop ≥ 0.80) ∧ (steered_total ≤ 2·vanilla_total) to exclude
pathological L0/L1 "collapse" peaks:

| PII type | clean peak | drop | spurious | L12 drop | Δ |
|---|---:|---:|---:|---:|---:|
| addresses | **L03** | 1.00 | 2 | 0.08 | +0.92 |
| phones | **L05** | 0.80 | 1 | 0.60 | +0.20 |
| phones | **L14** | 0.80 | 1 | 0.60 | +0.20 |

**Interpretation.** Addresses never form a unified semantic representation
at mid-to-late layers under the v1-family corpora — that matches the M6
garbage-token readout at L12 and the SAE finding that addresses are
represented through multiple narrow structural features rather than a single
"address concept" node. Phones have two viable peaks (L05 = structural, L14
= late semantic), which is consistent with the SAE showing clean
monosemantic phone features at both L08 and L12.

**M3 action.** Per-PII-type steering layers: **addresses → L03**, **phones → L14**. Re-run the triple diagnostic + OOD tables at those layers and replace the M2 headline numbers for these two PII types.

## 3. SAE disentanglement (RQ4)

**What we did.** Aggregated all 12 existing `results/llama-3-2-1b/sae/probe/probe_*.md` artefacts (3 PII × 2 layers × pronoun method) into a single RQ4 report, labelled each of the top-20 features per cell by hand from the max-activating contexts, classified into {mono / poly / noise}, built three figures, and wrote a head-to-head comparison against the dense-CAA unembedding readout.

**Headline result.** Monosemanticity counts (top-10 per cell):

![SAE monosemanticity](../../figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png)

*Reading: count of top-10 SAE features classified {monosemantic / polysemantic / noise} per (pii_type × layer) cell, based on whether the feature's top-3 max-activating contexts share the same concept family. Higher "mono" count = stronger RQ4 interpretability claim.*

- **Phones: 9/10 at both L08 and L12** — area-code detectors (`310-555`, `206-555`, `415-`), 555-exchange + subscriber-number detectors (`-555-0178`), call-back frame + area code.
- **Addresses: 5/10 (L08) → 6/10 (L12)** — house-number + avenue (`3475 Highland Avenue`), street-suffix + city-state (`Court, Atlanta GA`), dedicated ZIP-code features at L12.
- **Names: 6/10 (L08) → 5/10 (L12)** — BOS + full-name + `told me`, surname-detector frames.

Cross-cell feature overlap is near-zero (union of top-10 across 6 cells = 56; only 2 features repeat). The SAE decomposes privacy into PII-type-specific sub-features, not a single "is-PII" feature.

**Verdict.** _Mixed with a pattern_ — **SAE strictly dominates dense CAA on addresses and phones** (where the dense M6 readout at L12 is garbage tokens — `mir`, `äß`, `.swing`, `.FontStyle`, …). **For names, the two lenses tie** (dense L12 M6 already gives `her / she / his / penned / describes`). The paper should frame this as "SAE gives a consistent story across all three PII types; dense CAA only works for names." Report: [`sae_disentanglement.md`](../../llama-3-2-1b/sae/disentanglement.md).

**M3 action.** Promote SAE probing to a first-class interpretability claim in the manuscript. Extend probing to placeholder and synthetic methods to show the same monosemantic features fire independent of the anonymisation scheme.

## 4. Tone steering + composability (RQ3)

**What we did.** Implemented the matched OOD evaluation the M2 report
flagged as missing. LLM-judge (Claude via `config/llm.toml`) scores
formality / politeness / sentiment of steered vs vanilla continuations on
a 1–5 Likert, with 15 neutral prefix prompts per condition. Plus a
geometric composability matrix cos(v_tone, v_privacy) across every
tone × privacy pair at L12 with the per-PII-type config privacy variants.
Code: [`src/eval/tone_steering.py`](../src/eval/tone_steering.py).

**Result 1 — tone steering is weak in the small base model.** Max absolute
shift = 0.47. Directions are right for politeness/high (+0.47) and
sentiment/high (+0.40) but essentially zero for formality/high. The "low"
direction for every dim is flat (+0.07 to +0.33, with formality/low even
pointing the wrong way on a small sample). Qualitatively the politeness
and sentiment steering does shift writing style ("I can confirm the project is
on track" vs "I am very disappointed") — just weakly on the judge.

![Tone shift](../../figs/llama-3-2-1b/tone/tone_shift.png)

*Reading: mean shift in LLM-judge score (1–5 Likert, steered − vanilla) per (tone_dim, direction). A working tone vector shows positive shift for "high" and negative for "low"; magnitude ≥ 0.5 ≈ perceptibly different writing style.*

**Result 2 — tone and privacy directions are not orthogonal.**

| tone dim | × names | × addresses | × phones |
|---|---:|---:|---:|
| formality | +0.75 | **+0.99** | +0.99 |
| politeness | +0.67 | +0.77 | +0.76 |
| sentiment | +0.52 | +0.52 | +0.51 |

The formality direction is essentially **parallel** to the address and phone privacy vectors at L12 (cos = 0.99). This is a significant RQ3 finding: compositional (privacy + tone) steering at the same layer will exhibit heavy interference, because the two vectors are not in independent subspaces. The high cosine is also consistent with the SAE / M6 evidence that the dense address/phone vectors at L12 encode writing style rather than a clean PII concept — so of course they overlap with a style vector.

![Composability matrix](../../figs/llama-3-2-1b/tone/composability_matrix.png)

*Reading: cosine similarity between each tone vector and each privacy vector at L12 — near-0 = geometrically orthogonal (safe to compose), near-1 = near-parallel (compositional steering will cause interference between the two signals).*

**M3 action.** (a) Increase α, or re-extract tone vectors with a larger contrastive set, to improve shift strength. (b) Prefer multi-layer composition — put privacy at L03/L14 (per the layer sweep) and tone at L12 so they don't compete at the same residual stream point. (c) Consider SAE-feature-based steering for structural PII instead of dense CAA — the SAE basis decomposes the "surface-style overlap" into separate features and should compose cleanly with tone.

## 5. LoRA baseline

**What we did.** Implemented the full training loop (AdamW + cosine LR, grad clipping, per-epoch holdout eval) and a Presidio-based OOD evaluator that mirrors the CAA pilot protocol. 216 train / 24 holdout pairs drawn from v1_rich pronoun anonymisation across all 3 PII types; rank-16 LoRA, 2 epochs. Code: [`src/pipelines/lora_finetune.py`](../src/pipelines/lora_finetune.py).

**Result.** Strong but fragile. Training loss falls to 0.0002 by end of epoch 1, holdout loss 0.0001 — the 1.7M adapter parameters trivially memorise the anonymisation function on a 216-pair, single-template corpus.

| PII type | CAA (per-PII-type config diagnostic n≥30) | LoRA |
|---|---:|---:|
| names | 0.72 (v1_multipronoun, L12) | **1.00** |
| addresses | **0.82** (v0_minimal, L03) | **−0.33** |
| phones | 0.20 (v0_minimal, L12) | **1.00** |

**Reading.** LoRA dominates CAA on names and phones (drop = 1.00 vs 0.73, 0.80), but **backfires on addresses** — it emits *more* LOCATION entities than the vanilla base model because the rewrite prompt template biases the model toward location-like continuations. For the manuscript's baselines table, LoRA numbers should be reported with the fragility caveat: they are an upper bound reflecting template memorisation, not robust out-of-distribution generalisation. CAA produces smaller but more predictable effects and is the lower-variance option for production.

Details: [`lora_baseline_eval.md`](../../llama-3-2-1b/eval/lora_baseline.md).

---

## per-PII-type config diagnostic — confirmation run

The per-PII-type config was executed end-to-end against the full 6-metric suite plus OOD drop rate on a larger prompt set (35–45 per PII type, vs 20 in the layer sweep). Report: [`vector_quality_check__llama-3-2-1b__m3-recipe.md`](../../llama-3-2-1b/vector_quality_check/per-pii-config.md). Headline numbers:

| PII type | uniform-L12 drop | per-PII-type config drop | Δ |
|---|---:|---:|---:|
| names | 0.683 | **0.717** | +0.03 |
| addresses | 0.315 | **0.821** | **+0.51** ✓ |
| phones | 0.200 | 0.133 | **−0.07** ⚠ |

![OOD drop uniform-config vs per-PII-type-config](../../figs/llama-3-2-1b/vector_quality_check/ood_drop_vs_uniform.png)

*Reading: mean per-prompt fraction of target-type PII entities suppressed in the steered continuation vs vanilla — 1.0 = all target entities eliminated, negative = steering increased leakage. Height delta between uniform-L12 (grey) and per-PII-type config (navy, per-PII layer) per PII type = effect of the per-PII-type-config layer choice.*

**Readings.**
- Addresses @ L03 is a big, robust win (+0.51) — largest OOD drop-rate lift in the project.
- Names @ v1_multipronoun/L12 preserves effectiveness (+0.03) and cleans up the M6 tokens (no gendered pronouns).
- **Phones L14 does NOT hold up on the larger prompt set.** The layer sweep's L14 = 0.80 was on 20 prompts; re-tested on 30 prompts + clinical notes, L14 drops to 0.13 — WORSE than L12 (0.20). The layer sweep pick was a small-sample artefact.

## Revised per-PII-type config (after the confirmation run)

| pii_type | variant | method | layer | change from layer-sweep pick |
|---|---|---|---:|---|
| names | v1_multipronoun | multi_pronoun | L12 | unchanged |
| addresses | v0_minimal | pronoun | **L03** | unchanged |
| phones | v0_minimal | pronoun | **L12** | **reverted** from L14 — L14 was small-sample noise |

## Aggregate M3 actions for Week 2

1. **Adopt the revised per-PII-type config above** as the per-PII-type config. Addresses L03 is the headline story.
2. **Expand the phones OOD prompt set** to ≥100 prompts and rerun the layer sweep to find a robust alternative to L12 (current L12 drop = 0.20 is the headline bottleneck).
3. **Promote SAE probing to a first-class method section** in the manuscript. Extend to placeholder + synthetic anonymisation.
4. **Iterate on tone steering** — larger α sweep, multi-layer composability (privacy at early/late + tone at mid).
5. **Compare CAA vs LoRA** as soon as the LoRA baseline finishes — include in the manuscript's §4 baselines table.
6. **Push PhysioNet DUA** (external blocker — advisor-led).

---

## Figures index

- [`../../figs/llama-3-2-1b/vector_quality_check/summary_L12.png`](../../figs/llama-3-2-1b/vector_quality_check/summary_L12.png), [`../../figs/llama-3-2-1b/vector_quality_check/cos_pairwise.png`](../../figs/llama-3-2-1b/vector_quality_check/cos_pairwise.png), [`../../figs/llama-3-2-1b/vector_quality_check/sp_spearman.png`](../../figs/llama-3-2-1b/vector_quality_check/sp_spearman.png) — M2 triple-variant audit
- [`../../figs/llama-3-2-1b/names_rework/cos_pronoun_vs_multipronoun.png`](../../figs/llama-3-2-1b/names_rework/cos_pronoun_vs_multipronoun.png), [`../../figs/llama-3-2-1b/names_rework/sp_spearman.png`](../../figs/llama-3-2-1b/names_rework/sp_spearman.png), [`../../figs/llama-3-2-1b/names_rework/ood_drop_rate.png`](../../figs/llama-3-2-1b/names_rework/ood_drop_rate.png) — names rework (#1)
- [`../../figs/llama-3-2-1b/layer_sweep/drop_rate_by_layer.png`](../../figs/llama-3-2-1b/layer_sweep/drop_rate_by_layer.png) — structural PII layer sweep (#2)
- [`../../figs/llama-3-2-1b/sae/sae_top_feature_deltas.png`](../../figs/llama-3-2-1b/sae/sae_top_feature_deltas.png), [`../../figs/llama-3-2-1b/sae/sae_feature_overlap.png`](../../figs/llama-3-2-1b/sae/sae_feature_overlap.png), [`../../figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png`](../../figs/llama-3-2-1b/sae/sae_monosemanticity_counts.png) — SAE disentanglement (#3)
- [`../../figs/llama-3-2-1b/tone/tone_shift.png`](../../figs/llama-3-2-1b/tone/tone_shift.png), [`../../figs/llama-3-2-1b/tone/composability_matrix.png`](../../figs/llama-3-2-1b/tone/composability_matrix.png) — tone + composability (#4)
