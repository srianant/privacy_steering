# Pilot — Contrastive-Pair Context-Length Ablation

Empirical test of the §2.9 trade-off in [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md): minimal-context (5–10 word, roadmap-sketch style) contrastive pairs vs v1_rich (8–25 word, conversational).

Plan: [`project_plan/M2_pilot_context_length.md`](../project_plan/M2_pilot_context_length.md).
Measurement layer: L24. Steering α = 2.0, norm variant, pronoun anonymisation method.

## M5 — BM25 vs cosine Spearman ρ (lower = less lexical-semantic coupling)

| pii_type | v1_rich ρ | v0_minimal ρ | Δρ |
|---|---:|---:|---:|
| names | +0.584 | +0.550 | +0.034 |
| addresses | +0.769 | +0.442 | +0.327 |
| phones | +0.936 | +0.586 | +0.350 |

## M2 — cos(v_v1_rich, v_v0_minimal) per layer, norm variant

| pii_type | method | L16 | L20 | L24 | L28 | L32 |
|---|---|---:|---:|---:|---:|---:|
| names | pronoun | +0.550 | +0.562 | +0.605 | +0.612 | +0.746 |
| names | placeholder | +0.522 | +0.571 | +0.605 | +0.648 | +0.741 |
| names | synthetic | -0.008 | +0.093 | +0.083 | +0.097 | -0.016 |
| addresses | pronoun | +0.409 | +0.428 | +0.430 | +0.396 | +0.480 |
| addresses | placeholder | +0.302 | +0.348 | +0.357 | +0.310 | +0.281 |
| addresses | synthetic | +0.188 | +0.202 | +0.234 | +0.251 | +0.363 |
| phones | pronoun | +0.226 | +0.286 | +0.304 | +0.286 | +0.397 |
| phones | placeholder | +0.146 | +0.127 | +0.156 | +0.175 | +0.281 |
| phones | synthetic | +0.142 | +0.092 | +0.065 | -0.035 | +0.131 |

## OOD transfer — PII leakage rate drop

Drop rate = mean per-prompt fraction of target-type PII entities suppressed in the steered continuation (vs. vanilla). Higher = better.

| pii_type | n_prompts | vanilla entities | v1_rich-steered | v0_minimal-steered | v1_rich drop | v0_minimal drop | vm/v1_rich ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| names | 48 | 9 | 7 | 7 | 0.375 | 0.375 | 1.00 |
| addresses | 37 | 30 | 23 | 30 | 0.250 | 0.100 | 0.40 |
| phones | 30 | 19 | 19 | 19 | 0.000 | 0.000 | nan |

## M6 — top-20 logit-lens tokens at L24 (pronoun, norm)

### names
- **v1_rich**: `her`, `herself`, `she`, `她的`, `hers`, `她`, `his`, `její`, `उसन`, `eius`, `haar`, `she`, `"`, `，她`, `ella`, `himself`, `he`, `ей`, `ее`, `her`
- **v0_minimal**: `himself`, `Mr`, `Mr`, `his`, `Ms`, `herself`, `，他`, `他的`, `he`, `Ms`, `他`, `Mrs`, `его`, `Dr`, `ông`, `Dr`, `his`, `jeho`, `його`, `उसन`

### addresses
- **v1_rich**: `please`, `Please`, `Please`, `，请`, `please`, `请输入`, `someone`, `кот`, `someone`, `ея`, `somebody`, `>Please`, `PLEASE`, `Someone`, `jemand`, `emouth`, `anybody`, `ampion`, `.Please`, `Someone`
- **v0_minimal**: `gnore`, `･`, `￥`, `@Spring`, `(日`, `(水`, `Кри`, `_".$`, `ฯ`, `้าต`, `)`, `１０`, `바라`, `SUBSTITUTE`, `６`, `esi`, `Kraj`, `�`, `ãn`, `ohan`

### phones
- **v1_rich**: `Seriously`, `Seriously`, `call`, `Ting`, `Call`, `dia`, `再`, `Call`, `artner`, `arges`, `chte`, `_call`, `orsche`, `calls`, `resp`, `Hur`, `favors`, `Calls`, `LES`, `Favor`
- **v0_minimal**: `please`, `＊`, `our`, `klass`, `please`, `Please`, `，请`, `Lobby`, `śli`, `음을`, `﻿#`, `messages`, `Крім`, `Interested`, `screenings`, `Interested`, `_utilities`, `icht`, `Please`, `pás`

## Outcome classification

Decision rule (per PII type):
- **H_A (trade-off confirmed):** Δρ ≥ 0.15 AND v0_minimal drop < v1_rich drop × 0.70
- **H_B (context not main lever):** Δρ < 0.10
- **H_C (minimal wins):** Δρ ≥ 0.15 AND v0_minimal drop ≥ v1_rich drop × 0.90
- **Mixed / inconclusive:** none of the above fire cleanly

| pii_type | classification |
|---|---|
| names | H_B (context not main lever) |
| addresses | H_A (trade-off confirmed) |
| phones | H_A (trade-off confirmed) |

**Majority outcome:** H_A (trade-off confirmed)  (distribution: {'H_B (context not main lever)': 1, 'H_A (trade-off confirmed)': 2})

## Implication for v3 plan

*Filled after inspection of the above tables* — update [`project_plan/M3_surface_form_v3.md`](../project_plan/M3_surface_form_v3.md) Part 2 accordingly.
