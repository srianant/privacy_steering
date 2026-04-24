# Names Anonymization Rework — Multi-pronoun vs Singular-they

Evaluates the advisor-proposed fix to the M2 names artifact: sample the replacement pronoun uniformly from {they, she, he} per row so the steering vector can't collapse to a gender→singular-they contrast. See the M3 surface-form plan (`project_plan/M3_surface_form_v3.md` — local-only; gitignored) and [diagnostics_v0_vs_v1_vs_v2.md](diagnostics_v0_vs_v1_vs_v2.md).

## Figures

![Direction stability vs layer](figs/names_rework/cos_pronoun_vs_multipronoun.png)

*Reading: cosine similarity measures the angle between two vectors in activation space, normalised for magnitude — 1.0 = identical direction, 0 = orthogonal, −1 = opposite. High values per layer mean the pronoun-scheme rework did not rotate the steering direction.*

![M5 surface-form coupling](figs/names_rework/m5_spearman.png)

*Reading: Spearman ρ between BM25 (lexical) and cosine (representation) similarity over sentence pairs at L12 — lower = less surface-form coupling.*

![OOD drop rate](figs/names_rework/ood_drop_rate.png)

*Reading: mean per-prompt fraction of target-type PII entities suppressed in the steered continuation vs the vanilla continuation — 1.0 = all target entities eliminated, 0 = no effect, negative = steering increased leakage.*

## (1) Direction stability

| layer | cos(v_pronoun, v_multi_pronoun) |
|---:|---:|
| L00 | +0.703 |
| L02 | +0.994 |
| L04 | +0.983 |
| L06 | +0.973 |
| L08 | +0.967 |
| L10 | +0.949 |
| L12 | +0.934 |
| L14 | +0.914 |
| L16 | +0.878 |

## (2) M5 Spearman ρ (sensitive-side, L12)

| corpus | ρ |
|---|---:|
| pronoun (v1_rich) | +0.589 |
| multi_pronoun (v1_multipronoun) | +0.589 |

## (3) M6 top-20 logit-lens tokens (L12, norm)

- **pronoun (v1_rich):** `her`, `herself`, `his`, `her`, `enjoys`, `rookie`, `succinct`, `ters`, `penned`, `spends`, `learned`, `describes`, `уч`, `himself`, `blogging`, `istinguished`, `Illustrated`, `she`, `reveals`, `。她`
- **multi_pronoun (v1_multipronoun):** `Richardson`, `shepherd`, `verd`, `ters`, `succinct`, `umn`, `editor`, `rookie`, `among`, `istinguished`, `(@`, `уч`, `blog`, `mastering`, `penned`, `spotlight`, `ogle`, `quez`, `ident`, `čin`

## (4) OOD PERSON-entity drop rate (n_prompts=30)

| corpus | vanilla entities | steered entities | drop rate |
|---|---:|---:|---:|
| pronoun (v1_rich) | 18 | 6 | 0.683 |
| multi_pronoun (v1_multipronoun) | 18 | 6 | 0.717 |

## Verdict

**Fix materially cleaned the steering direction.** The gender-anchored tokens (her, she, his, himself, …) that dominated the singular-they vector at L12 are gone from the multi_pronoun vector's top-20 logit-lens readout (5 gendered tokens displaced). OOD drop rate is preserved or improved (0.717 vs 0.683). The vectors still encode the same broad direction (cos L12 = 0.93) but the multi_pronoun scheme removes the gender→pronoun artifact reported in M2 — use multi_pronoun as the M3 primary method for names.
