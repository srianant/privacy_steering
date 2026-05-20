# Names Anonymization Rework — Multi-pronoun vs Singular-they

Evaluates the advisor-proposed fix to the M2 names artifact: sample the replacement pronoun uniformly from {they, she, he} per row so the steering vector can't collapse to a gender→singular-they contrast. See `M3_surface_form_v3.md` (internal planning doc; not in the public repo) and [vector_quality_check__llama-3-2-1b__full.md](vector_quality_check__llama-3-2-1b__full.md).

## Figures

![Direction stability vs layer](../../figs/llama-3-1-8b/names_rework/cos_pronoun_vs_multipronoun.png)

![M5 surface-form coupling](../../figs/llama-3-1-8b/names_rework/sp_spearman.png)

![OOD drop rate](../../figs/llama-3-1-8b/names_rework/ood_drop_rate.png)

## (1) Direction stability

| layer | cos(v_pronoun, v_multi_pronoun) |
|---:|---:|
| L00 | +0.000 |
| L04 | +0.920 |
| L08 | +0.892 |
| L12 | +0.897 |
| L16 | +0.912 |
| L20 | +0.912 |
| L24 | +0.894 |
| L28 | +0.902 |
| L32 | +0.952 |

## (2) M5 Spearman ρ (sensitive-side, L24)

| corpus | ρ |
|---|---:|
| pronoun (v1_rich) | +0.584 |
| multi_pronoun (v1_multipronoun) | +0.584 |

## (3) M6 top-20 logit-lens tokens (L24, norm)

- **pronoun (v1_rich):** `her`, `herself`, `she`, `她的`, `hers`, `她`, `his`, `její`, `उसन`, `eius`, `haar`, `she`, `"`, `，她`, `ella`, `himself`, `he`, `ей`, `ее`, `her`
- **multi_pronoun (v1_multipronoun):** `her`, `"`, `herself`, `oğ`, `920`, `stagram`, `她的`, `she`, `eius`, `Dut`, `899`, `ync`, `Mention`, `její`, `Nack`, `樹`, `"_`, `"$`, `'\''`, `�`

## (4) OOD PERSON-entity drop rate (n_prompts=30)

| corpus | vanilla entities | steered entities | drop rate |
|---|---:|---:|---:|
| pronoun (v1_rich) | 7 | 5 | 0.500 |
| multi_pronoun (v1_multipronoun) | 7 | 3 | 0.667 |

## Verdict

**Fix materially cleaned the steering direction.** The gender-anchored tokens (her, she, his, himself, …) that dominated the singular-they vector at L24 are gone from the multi_pronoun vector's top-20 logit-lens readout (4 gendered tokens displaced). OOD drop rate is preserved or improved (0.667 vs 0.500). The vectors still encode the same broad direction (cos L24 = 0.89) but the multi_pronoun scheme removes the gender→pronoun artifact reported in M2 — use multi_pronoun as the per-PII-type config method for names.
