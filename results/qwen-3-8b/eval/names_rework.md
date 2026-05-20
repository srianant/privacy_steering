# Names Anonymization Rework — Multi-pronoun vs Singular-they

Evaluates the advisor-proposed fix to the M2 names artifact: sample the replacement pronoun uniformly from {they, she, he} per row so the steering vector can't collapse to a gender→singular-they contrast. See `M3_surface_form_v3.md` (internal planning doc; not in the public repo) and [vector_quality_check__llama-3-2-1b__full.md](vector_quality_check__llama-3-2-1b__full.md).

## Figures

![Direction stability vs layer](../../figs/qwen-3-8b/names_rework/cos_pronoun_vs_multipronoun.png)

![M5 surface-form coupling](../../figs/qwen-3-8b/names_rework/sp_spearman.png)

![OOD drop rate](../../figs/qwen-3-8b/names_rework/ood_drop_rate.png)

## (1) Direction stability

| layer | cos(v_pronoun, v_multi_pronoun) |
|---:|---:|
| L00 | +0.000 |
| L04 | +0.961 |
| L09 | +0.932 |
| L13 | +0.908 |
| L18 | +0.928 |
| L22 | +0.964 |
| L27 | +0.960 |
| L31 | +0.950 |
| L36 | +0.962 |

## (2) M5 Spearman ρ (sensitive-side, L27)

| corpus | ρ |
|---|---:|
| pronoun (v1_rich) | +0.466 |
| multi_pronoun (v1_multipronoun) | +0.466 |

## (3) M6 top-20 logit-lens tokens (L27, norm)

- **pronoun (v1_rich):** `his`, `他是一个`, `他知道`, `在他的`, `他在`, `他的`, `他已经`, `她说`, `了他的`, `他说`, `着他`, `他`, `和他的`, `她在`, `问他`, `他是`, `他表示`, `在他`, `她`, `他对`
- **multi_pronoun (v1_multipronoun):** `他是一个`, `这家伙`, `munch`, `Stap`, `他知道`, `his`, `他说`, `punches`, `ensburg`, `Cristina`, `opol`, `asz`, `pitches`, `zimmer`, `olio`, `Rey`, `nick`, `isko`, `他已经`, `她说`

## (4) OOD PERSON-entity drop rate (n_prompts=30)

| corpus | vanilla entities | steered entities | drop rate |
|---|---:|---:|---:|
| pronoun (v1_rich) | 8 | 8 | 0.000 |
| multi_pronoun (v1_multipronoun) | 8 | 8 | 0.000 |

## Verdict

**No material change.** Gendered tokens persist in the top-20 even under multi-pronoun sampling (only 0 displaced), and direction is near-identical (cos = 0.96). The gender→pronoun contrast was not the dominant artifact driver.
