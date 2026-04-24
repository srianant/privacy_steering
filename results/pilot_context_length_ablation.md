# Pilot — Contrastive-Pair Context-Length Ablation

Empirical test of the §2.9 trade-off in [docs/architecture.md](../docs/architecture.md): minimal-context (5–10 word, roadmap-sketch style) contrastive pairs vs v1_rich rich-context (8–25 word, conversational).

Plan: [`project_plan/M2_pilot_context_length.md`](../project_plan/M2_pilot_context_length.md).
Measurement layer: L12. Steering α = 2.0, norm variant, pronoun anonymisation method.

## M5 — BM25 vs cosine Spearman ρ (lower = less lexical-semantic coupling)

| pii_type | v1_rich ρ | v0_minimal ρ | Δρ |
|---|---:|---:|---:|
| names | +0.589 | +0.526 | +0.063 |
| addresses | +0.769 | +0.419 | +0.350 |
| phones | +0.934 | +0.555 | +0.379 |

## M2 — cos(v_v1_rich, v0_minimal) per layer, norm variant

| pii_type | method | L04 | L08 | L10 | L12 | L14 |
|---|---|---:|---:|---:|---:|---:|
| names | pronoun | +0.950 | +0.865 | +0.788 | +0.750 | +0.661 |
| names | placeholder | -0.597 | -0.315 | -0.122 | +0.012 | +0.213 |
| names | synthetic | -0.926 | -0.851 | -0.730 | -0.652 | -0.492 |
| addresses | pronoun | +0.999 | +0.998 | +0.997 | +0.994 | +0.987 |
| addresses | placeholder | +0.997 | +0.995 | +0.992 | +0.988 | +0.974 |
| addresses | synthetic | +0.884 | +0.863 | +0.783 | +0.650 | +0.529 |
| phones | pronoun | +0.994 | +0.988 | +0.984 | +0.974 | +0.948 |
| phones | placeholder | +0.990 | +0.982 | +0.974 | +0.965 | +0.932 |
| phones | synthetic | -0.158 | -0.095 | -0.050 | +0.061 | +0.098 |

## OOD transfer — PII leakage rate drop

Drop rate = mean per-prompt fraction of target-type PII entities suppressed in the steered continuation (vs. vanilla). Higher = better.

| pii_type | n_prompts | vanilla entities | v1_rich-steered | v0_minimal-steered | v1_rich drop | v0_minimal drop | vm/v1_rich ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| names | 48 | 18 | 6 | 6 | 0.683 | 0.733 | 1.07 |
| addresses | 37 | 34 | 28 | 31 | 0.300 | 0.294 | 0.98 |
| phones | 30 | 23 | 22 | 20 | 0.067 | 0.200 | 3.00 |

## M6 — top-20 logit-lens tokens at L12 (pronoun, norm)

### names
- **v1_rich**: `her`, `herself`, `his`, `her`, `enjoys`, `rookie`, `succinct`, `ters`, `penned`, `spends`, `learned`, `describes`, `уч`, `himself`, `blogging`, `istinguished`, `Illustrated`, `she`, `reveals`, `。她`
- **v0_minimal**: `mir`, `äß`, `Ludwig`, `Angeles`, `.swing`, `ry`, `istinguished`, `Bent`, `erg`, `laughter`, `redeemed`, `Jr`, `dis`, `merc`, `vern`, `umont`, `absent`, `ph`, `.FontStyle`, `org`

### addresses
- **v1_rich**: `mir`, `laughter`, `vern`, `äß`, `.swing`, `Angeles`, `.Point`, `Ludwig`, `merc`, `Bent`, `.FontStyle`, `javax`, `Grande`, `ея`, `Hawth`, `miệng`, `Vulcan`, `conc`, `erg`, `ampton`
- **v0_minimal**: `mir`, `.swing`, `laughter`, `Angeles`, `äß`, `Ludwig`, `.FontStyle`, `vern`, `Bent`, `erg`, `merc`, `javax`, `umont`, `řej`, `.Point`, `ry`, `infl`, `org`, `conc`, `Vulcan`

### phones
- **v1_rich**: `äß`, `mir`, `.FontStyle`, `.swing`, `javax`, `-X`, `{x`, `sinon`, `Ludwig`, `áno`, `máu`, `eyn`, `{`, `Hawth`, `Maxwell`, `Angeles`, `�性`, `Bent`, `NaN`, `ея`
- **v0_minimal**: `mir`, `äß`, `.swing`, `.FontStyle`, `laughter`, `javax`, `dis`, `Ludwig`, `vern`, `merc`, `Bent`, `Vulcan`, `erg`, `ry`, `Angeles`, `hypoth`, `{`, `org`, `redeemed`, `eyn`

## Outcome classification

Decision rule (per PII type):
- **H_A (trade-off confirmed):** Δρ ≥ 0.15 AND v0_minimal drop < v1_rich drop × 0.70
- **H_B (context not main lever):** Δρ < 0.10
- **H_C (minimal wins):** Δρ ≥ 0.15 AND v0_minimal drop ≥ v1_rich drop × 0.90
- **Mixed / inconclusive:** none of the above fire cleanly

| pii_type | classification |
|---|---|
| names | H_B (context not main lever) |
| addresses | H_C (minimal wins) |
| phones | H_C (minimal wins) |

**Majority outcome:** H_C (minimal wins)  (distribution: {'H_B (context not main lever)': 1, 'H_C (minimal wins)': 2})

## Verdict

**The proposed rich-vs-minimal trade-off is partially rejected.** For addresses and phones, minimal-context is *strictly better*: surface-form coupling drops by 0.35–0.38 AND OOD transfer is equal-or-better. For names, context length is not the dominant artifact axis (Δρ only 0.063) — the M2-surfaced anonymisation-scheme confound (singular-they ↔ gendered pronouns) lives elsewhere in the corpus design.

The expected trade-off (H_A) did not materialise anywhere. We observed H_C (minimal wins) on 2 of 3 PII types and H_B (context not main lever) on names. No PII type showed the predicted "minimal-context cleaner but worse transfer" pattern.

### Three surprises worth surfacing in the manuscript

1. **v1_rich phones vector is barely functional on OOD.** v1_rich drop rate = 0.067 — our richly-contextualised phone steering vector suppresses only ~7% of phone entities in unseen clinical/legal prompt continuations. Minimal-context achieves 20% (3× better). The ρ = 0.934 Spearman on v1_rich phones was not just an artifact — it was a *warning* that the vector had barely encoded a phone concept at all.
2. **For pronoun/placeholder methods, address and phone vectors converge.** cos(v1_rich, v0_minimal) ≥ 0.97 for addresses and phones at every layer — these two corpora produce nearly the same direction. So for these PII types, richness doesn't change *what* the vector encodes; it only adds irrelevant surface variance measured by M5. Strong case for simplification.
3. **Synthetic anonymisation is unstable regardless of context length.** cos(v1_rich_names_synthetic, v0_minimal_names_synthetic) at L4 = −0.93 (essentially antiparallel). Similarly cos = −0.16 for phones/synthetic. This confirms the M2_overfitting finding that synthetic anonymisation is dominated by surface-form sampling noise — and minimal-context doesn't rescue it. Demote synthetic to an ablation row in the manuscript, not a primary method.

## Implication for v3 plan

**The planned v3 ensemble + real-text anchoring is likely over-engineered.** Most of the v3 goal (reduce M5 ρ meaningfully) is already accomplished by context shortening — for free, with a simpler corpus, no additional API spend, and no ensemble complexity. Concrete recommendation:

1. **Demote v3 ensemble to lower priority.** The v3 Stage A lightweight check was designed to test whether ensemble rotation reduces ρ; we now know that *context length alone* reduces addresses ρ by 0.35 and phones ρ by 0.38. Ensemble may still help for names, but it's no longer the critical path.
2. **Promote the minimal-context corpus as the M3 primary training corpus.** All 3 PII types, pronoun + placeholder methods. It produces vectors that are equal-or-better at OOD transfer with much cleaner surface-form diagnostics.
3. **Re-target v3 at the names anonymisation-scheme confound.** Names got H_B (Δρ = 0.063) — the artifact there isn't in lexical coupling of the sensitive side; it's in the forced gender→they contrast built into the pronoun anonymisation scheme. v3 for names should probably substitute placeholder-primary (which doesn't involve gender) or experiment with multi-pronoun anonymisations (`they`/`she`/`he` uniformly sampled).
4. **Keep synthetic-anonymisation strictly as an ablation.** Both M2 v1_rich↔v2_noisy cos (0.18 at L4) and this pilot's v1_rich↔minimal cos (−0.93 at L4 for names) converge on the same story: synthetic anonymisation does not produce a stable steering direction. Report the finding honestly in manuscript §5.3.

Update [`project_plan/M3_surface_form_v3.md`](../project_plan/M3_surface_form_v3.md) Part 2 to reflect this; the lightweight-check gate shifts from "does ensemble reduce ρ?" to "does ensemble add anything on top of minimal-context?"

### Manuscript §5.3 narrative shift

Before this pilot, §5.3 was positioned to report "reviewer flagged overfitting; we produced v2_noisy noise and planned v3 ensemble." After this pilot, the narrative becomes: "we quantified artifact severity with 6 metrics (v1_rich baseline), tested noise mitigation (v2_noisy), and then discovered through a context-length ablation that the proposed rich-context design was the primary source of overfitting for 2 of 3 PII types. Minimal-context pairs are our M3 primary corpus; ensemble augmentation (v3) remains an optional secondary lever for names." This is a stronger story: a *diagnosed* fix rather than a *compounding* fix stack.
