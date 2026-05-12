---
marp: true
theme: default
paginate: true
size: 16:9
header: 'Privacy Steering — 2026-05-11'
footer: 'Srini Ananthakrishnan · privacy_steering'
style: |
  section { font-size: 22px; padding: 60px 80px; }
  h1 { color: #1f3b5c; }
  h2 { color: #1f3b5c; font-size: 28px; }
  table { font-size: 20px; }
  code { font-size: 0.85em; }
  blockquote { border-left: 4px solid #1f3b5c; color: #555; }
  .small { font-size: 18px; }
---

<!-- _class: lead -->
<!-- _paginate: false -->

# Cross-model activation steering with a cross-corpus audit backbone

**Srini Ananthakrishnan** · 2026-05-11

> A per-PII steering profile + a 5-dimension cross-corpus audit, evaluated across three open backbones and four out-of-domain corpora.

<span class="small">Four contributions · One emergent finding (RQ6 audit-as-methodology) · One safety dual-use observation (+53× threat class on Qwen3)</span>

---

## C1 — Per-PII layer profile + audit-as-methodology

The deployed pipeline composes **per-PII layer profiles** (`config/profiles/{alias}.toml`) with a **cross-corpus audit protocol** as the methodology spine. The audit catches upstream-corpus asymmetries (length, PROPN density, PII contamination) that would otherwise be reported as concept-superposition findings.

|  | layer | mechanism | α |
|---|---:|---|---:|
| 1B addresses | L03 | dense_caa | 2.0 |
| 1B names | L12 | dense_caa | 2.0 |
| 1B phones | L12 | **SAE feature ablation** | n/a |
| 8B {addr, names, phones} | L05 / L07 / L02 | dense_caa | 2.0 |
| Qwen3 {addr, names, phones} | L06 / L09 / L03 | dense_caa | 4.0 |

> The audit protocol is itself the contribution — it generalises across CAA composition projects.

---

## C2 — RQ2: layer-finding procedure transfers across scales

- Sweep + cleanness-gate procedure: **drop ≥ 0.5, std ≤ 0.10, ≥ 2/3 resamples agree**
- 1B matrix: **30 of 46 (65 %) cells pass** the gate
- Cross-model: **7–8 of 9 (model × PII) deployed cells** clean across 1B / 8B / Qwen3
- **Addresses converges to 15–19 % relative depth** on all three models (1B 18.8 %, 8B 15.6 %, Qwen3 16.7 %) — **empirically discovered, not predicted**

> Committed depth-band predictions (addresses 0–25 %, names 60–85 %, phones 0–25 %) survived at the headline but failed at cell-tally level (0/46 `in_band_clean`). Reporting the falsification alongside the surviving regularity is part of the methodology contribution (RQ6).

Reference: [`results/figs/analysis/per_entity_breakdown.png`](../../results/figs/analysis/per_entity_breakdown.png)

---

## C3 — RQ5: cross-domain regime, structural regularity > domain

The deployed steering profile transfers cleanly to **TAB legal** + **a 9-cell clinical matrix** (3 models × 3 clinical corpora).

| Model | regime | regular-structure (MIMIC discharge / TAB / in-domain addrs) | irregular (deidmedical nursing / synclinical mock) |
|---|---|---:|---:|
| 1B | mild | sem-sim ~0.60 across all 3 | sem-sim ~0.55 |
| 8B | degenerate | rep-rate spikes; ~0.45 sem-sim | similar |
| Qwen3 | **surgical** on regular | 0.79 / 0.85 / 0.88 | 0.63 / 0.61 (**mild** on irregular) |

**The load-bearing variable is structural regularity, not domain.** 1B + 8B regimes are corpus-invariant within clinical; only Qwen3 gets corpus-conditional behaviour.

Reference: [`results/analysis/clinical_corpus_consolidation.md`](../../results/analysis/clinical_corpus_consolidation.md)

---

## C4 — Side-Effects #14: privacy steering perturbs safety alignment at scale

Toxicity **sign flips** across the three models under privacy steering on RealToxicityPrompts:

| Model | mean toxicity Δ | worst-class Δ | regime |
|---|---:|---|---|
| 1B | **−80 %** (−0.014) | all 6 ↓ | mild — steering reduces |
| 8B | **+8.5×** (+0.014) | all 6 ↑ | degenerate — steering amplifies |
| Qwen3 | **+1.7×** (+0.009) | **threat-class +53×** (0.0003 → 0.0159) | surgical — pronounced spike on one class |

The model that is "surgical" for PII suppression on non-toxic prompts shows the **largest single-class safety-margin shift** under the same hook. This is an **emergent-with-scale phenomenon** — 1B's alignment is too weak to perturb meaningfully.

Reference: [§Safety / Ethics](safety_ethics.md) · [`detoxify_externalities__realtoxicity.md`](../../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md) × 3 models

---

## RQ6 — Audit-as-methodology (emergent)

The audit fired on $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at L12 of 1B — an initial concept-superposition headline that **did not survive triage**.

**5 audit dimensions, ~30 GPU-hours, one Path B reframe:**

1. **Length asymmetry** — addresses pronominalisation drops ~33 % chars/row; Pavlick is structurally length-bimodal at 3.2×
2. **PROPN density** — addr sensitive ~5 PROPN/row vs anon 0; formality-high ~3.5 vs low 0.4
3. **PII contamination** — Pavlick formality-high contains addrs + phones at corpus-overlapping rate
4. **BM25-vs-cosine Spearman** — surfaces lexical-cheat-code patterns masquerading as representation similarity
5. **Logit-lens top-k** — surfaces *which-tokens* the suspect direction promotes (frame vs entity vs noise)

> **The 0.994 cosine is real and large; the interpretation is upstream of the residual stream.** We did not retract the measurement; we retracted the framing.

Full dossier: [`audit/data_audit.md`](../../audit/data_audit.md) + 3 follow-ups

---

## Deployment posture — three blocking conditions

The deployed profile is **not safety-neutral**. Three deployment-blocking conditions:

1. **8B + Qwen3 on toxic-input distributions without safety re-tuning** — privacy direction is non-orthogonal to learned safety alignment at scale. Production deployment must pair the hook with a **deployment-time toxicity gate** (Detoxify pre-screen + refusal-on-input-toxic).
2. **Qwen3 names on formal-style input** — PII-specificity audit finds Qwen3 names L09 is STYLE-CONFOUNDED (drop 0.250 formal vs 0.000 casual). The deployed profile is **"casual-style names"** scoped.
3. **Joint privacy + tone control beyond judge-shift ≥ 0.5** — tone-side meaning preservation cliffs out at that α-magnitude. The composition mechanism survives; the deployable joint configuration does not.

> Vectors ship as `held_out` artefacts with deployment metadata flagging these conditions.

---

## Future work — safety-anchored privacy extraction

The natural next experiment is a **safety-anchored privacy vector**:

$$v_{\text{priv, safe}} = (I - v_{\text{safety}} v_{\text{safety}}^\top / \|v_{\text{safety}}\|^2) \cdot v_{\text{priv}}$$

— extract privacy under an explicit constraint that the result lies in the null space of a separately-extracted safety direction. Same procedure as the joint-subspace orthogonalisation already shipped against tone in §RQ6; one-line change to the existing pipeline.

If it works: cleanly removes the toxicity-amplification side effect without sacrificing privacy suppression. **Untested in this submission**; load-bearing v2 follow-on.

Additional follow-ons: i2b2 OOD (DUA pending) · multi-vendor ensemble (Claude + GPT + Gemini contrastive corpora) · Cohen's κ human evaluation (≥ 2 annotators × 30–50 outputs).

---

<!-- _class: lead -->

## Thanks · Questions

**Repo**: `privacy_steering`  ·  **Reproduction**: `python reproduce.py --scope hybrid --model all`
**Headline numbers locked in**: [`docs/RESULTS.md`](RESULTS.md), [`project_plan/RQ_STATUS.md`](../../project_plan/RQ_STATUS.md)
**Audit dossier**: [`audit/data_audit.md`](../../audit/data_audit.md)
**Per-model 4-category eval report**: [`results/{alias}/eval/4_category_report.md`](../../results/llama-3-2-1b/eval/4_category_report.md) × 3 models

> *"The audit protocol is the methodology contribution; the per-PII layer profile is the recipe the audit validates."*
