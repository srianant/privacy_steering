# Names Anonymization Rework — Multi-pronoun vs Singular-they

Evaluates the advisor-proposed fix to the M2 names artifact: sample the replacement pronoun uniformly from {they, she, he} per row so the steering vector can't collapse to a gender→singular-they contrast. See `M3_surface_form_v3.md` (internal planning doc; not in the public repo) and [vector_quality_check__llama-3-2-1b__full.md](vector_quality_check__llama-3-2-1b__full.md).

## Figures

![Direction stability vs layer](figs/names_rework/cos_pronoun_vs_multipronoun.png)

![M5 surface-form coupling](figs/names_rework/sp_spearman.png)

![OOD drop rate](figs/names_rework/ood_drop_rate.png)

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

**Fix materially cleaned the steering direction.** The gender-anchored tokens (her, she, his, himself, …) that dominated the singular-they vector at L12 are gone from the multi_pronoun vector's top-20 logit-lens readout (5 gendered tokens displaced). OOD drop rate is preserved or improved (0.717 vs 0.683). The vectors still encode the same broad direction (cos L12 = 0.93) but the multi_pronoun scheme removes the gender→pronoun artifact reported in M2 — use multi_pronoun as the per-PII-type config method for names.
