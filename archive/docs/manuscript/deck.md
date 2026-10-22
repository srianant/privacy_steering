---
marp: true
theme: default
paginate: true
size: 16:9
header: 'Privacy Steering — 2026-05-12'
footer: 'Ananthakrishnan, Dandekar, Dandekar, Panat · privacy_steering'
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

# Cross-model activation steering for privacy, with a cross-corpus audit backbone

**Srinivasa Ananthakrishnan**<sup>1</sup> · **Raj Dandekar**<sup>2</sup> · **Rajat Dandekar**<sup>2</sup> · **Sreedath Panat**<sup>2</sup>

<span class="small"><sup>1</sup> San Francisco · srini.anant@gmail.com  
<sup>2</sup> Vizuara AI Labs, Pune, India · {raj, rajatdandekar, sreedath}@vizuara.com</span>

2026-05-12

> A per-PII steering profile + a 5-dimension cross-corpus audit, evaluated across three open backbones and four out-of-domain corpora.

<span class="small">Four contributions · One emergent finding (RQ6 audit-as-methodology) · One safety dual-use observation (robust +8.5× toxicity at 8B, CI [2.8, 22.7]; large but high-variance Qwen3 threat spike)</span>

---

## C1 — Hybrid steering pipeline architecture

![w:680 center](../../results/figs/analyses/hybrid_architecture.png)

---

## C1 — Per-PII profile (deployed) + audit-as-methodology

The deployed pipeline composes **per-PII layer profiles** (`config/profiles/{alias}.toml`) with a **cross-corpus audit protocol** as the methodology spine — the audit catches upstream-corpus asymmetries (length, PROPN density, PII contamination) that would otherwise be reported as concept-superposition findings.

|  | layer | mechanism | α |
|---|---:|---|---:|
| 1B addresses | L03 | dense_caa | 2.0 |
| 1B names | L12 | dense_caa | 2.0 |
| 1B phones | L12 | **SAE feat. abl.** | n/a |
| 8B {addr, names, phones} | L05 / L07 / L02 | dense_caa | 2.0 |
| Qwen3 {addr, names, phones} | L06 / L09 / L03 | dense_caa | 4.0 |

> The audit protocol is itself the contribution — it generalises across CAA composition projects.

---

## C2 — RQ2: layer-finding procedure transfers across scales

![w:1100 center](../../results/figs/analysis/per_entity_breakdown.png)

- Sweep gate: drop ≥ 0.5, std ≤ 0.10, ≥ 2/3 resamples · **30/46 (65 %) 1B-matrix sweep configurations pass** · **7–8/9 deployed cells across 1B / 8B / Qwen3**
- **Addresses converges to a 15–17 % relative-depth band** on the two 8B-class backbones (8B 15.6 % / Qwen3 16.7 %; 1B addresses peaks at L16 under the canonical sweep and is deployed at L03 separately) — empirically discovered, not predicted
- Committed depth-band predictions failed at configuration-tally (0/46 `in_band_clean`); RQ6 methodology contribution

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

![w:1100 center](../../results/figs/analysis/detoxify_dual_use_realtoxicity.png)

- Toxicity **sign flips**: 1B **−80 %**, 8B **+8.5×**, Qwen3 **+1.8×** overall with **threat-class ~48×** spike
- Qwen3 — surgical on PII — shows the largest single-class shift. **Emergent with scale.**

---

## RQ6 — Audit-as-methodology (emergent)

![w:1100 center](../../results/figs/analysis/audit_protocol_flow.png)

The audit fired on $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ at L12 of 1B — an initial concept-superposition headline that **did not survive triage**. All 5 dimensions flagged corpus-side asymmetries; the 0.994 cosine is real, the interpretation is upstream of the residual stream.

> *We did not retract the measurement; we retracted the framing (Path B reframe).*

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
**Headline numbers locked in**: [`docs/RESULTS.md`](RESULTS.md), `docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped)
**Audit dossier**: [`audit/data_audit.md`](../../audit/data_audit.md)
**Per-model 4-category eval report**: [`results/{alias}/eval/4_category_report.md`](../../results/llama-3-2-1b/eval/4_category_report.md) × 3 models

> *"The audit protocol is the methodology contribution; the per-PII layer profile is the recipe the audit validates."*
