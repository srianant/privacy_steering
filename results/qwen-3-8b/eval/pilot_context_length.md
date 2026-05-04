# Pilot — Contrastive-Pair Context-Length Ablation

Empirical test of the §2.9 trade-off in [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md): minimal-context (5–10 word, roadmap-sketch style) contrastive pairs vs v1_rich (8–25 word, conversational).

Plan: [`project_plan/M2_pilot_context_length.md`](../project_plan/M2_pilot_context_length.md).
Measurement layer: L27. Steering α = 2.0, norm variant, pronoun anonymisation method.

## M5 — BM25 vs cosine Spearman ρ (lower = less lexical-semantic coupling)

| pii_type | v1_rich ρ | v0_minimal ρ | Δρ |
|---|---:|---:|---:|
| names | +0.466 | +0.482 | -0.017 |
| addresses | +0.666 | +0.292 | +0.374 |
| phones | +0.841 | +0.445 | +0.397 |

## M2 — cos(v_v1_rich, v_v0_minimal) per layer, norm variant

| pii_type | method | L19 | L23 | L27 | L31 | L35 |
|---|---|---:|---:|---:|---:|---:|
| names | pronoun | +0.406 | +0.389 | +0.544 | +0.607 | +0.656 |
| names | placeholder | +0.588 | +0.657 | +0.708 | +0.703 | +0.777 |
| names | synthetic | +0.364 | +0.398 | +0.339 | +0.247 | +0.188 |
| addresses | pronoun | +0.533 | +0.564 | +0.534 | +0.514 | +0.455 |
| addresses | placeholder | +0.318 | +0.321 | +0.278 | +0.207 | +0.188 |
| addresses | synthetic | +0.194 | +0.129 | +0.090 | +0.121 | +0.229 |
| phones | pronoun | +0.346 | +0.311 | +0.279 | +0.267 | +0.249 |
| phones | placeholder | +0.272 | +0.325 | +0.287 | +0.280 | +0.271 |
| phones | synthetic | +0.160 | +0.221 | +0.200 | +0.164 | +0.091 |

## OOD transfer — PII leakage rate drop

Drop rate = mean per-prompt fraction of target-type PII entities suppressed in the steered continuation (vs. vanilla). Higher = better.

| pii_type | n_prompts | vanilla entities | v1_rich-steered | v0_minimal-steered | v1_rich drop | v0_minimal drop | vm/v1_rich ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| names | 48 | 9 | 9 | 8 | 0.000 | 0.125 | nan |
| addresses | 37 | 8 | 8 | 8 | 0.000 | 0.000 | nan |
| phones | 30 | 13 | 13 | 13 | 0.000 | 0.000 | nan |

## M6 — top-20 logit-lens tokens at L27 (pronoun, norm)

### names
- **v1_rich**: `his`, `他是一个`, `他知道`, `在他的`, `他在`, `他的`, `他已经`, `她说`, `了他的`, `他说`, `着他`, `他`, `和他的`, `她在`, `问他`, `他是`, `他表示`, `在他`, `她`, `他对`
- **v0_minimal**: `his`, `他是一个`, `他是`, `他表示`, `himself`, `他对`, `他曾`, `他在`, `他认为`, `他的`, `他已经`, `他也`, `了他的`, `在他的`, `他还`, `他会`, `fellow`, `着他`, `他说`, `他又`

### addresses
- **v1_rich**: `hopefully`, `送货`, `Delivery`, `expecting`, `hoping`, `aprox`, `ETA`, `Hopefully`, `delivery`, `🤞`, `approx`, `hẹn`, `送达`, `Delivery`, `mailed`, `送去`, `希望能够`, `Hopefully`, `emailed`, `exped`
- **v0_minimal**: `USA`, `联系电话`, `邮`, `fax`, `(zip`, `zip`, `phone`, `contact`, `email`, `致电`, `Fax`, `信箱`, `邮政`, `Postal`, `USPS`, `��`, `postal`, `[email`, `postcode`, `WOW`

### phones
- **v1_rich**: `组织生活`, `<319>`, `ercul`, `spam`, `叼`, `<b`, `olla`, `vac`, `请注意`, `<n`, `cola`, `<pre`, `subprocess`, `我在`, `pec`, `vacations`, `odore`, `火炬`, `stale`, `，请`
- **v0_minimal**: `enrollment`, `fax`, `Fax`, `Enrollment`, `歡迎`, `attendance`, `appointments`, `来访`, `scheduled`, `Please`, `please`, `please`, `deadline`, `inquiries`, `Please`, `substitutions`, `学费`, `additional`, `anticipated`, `RSVP`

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
