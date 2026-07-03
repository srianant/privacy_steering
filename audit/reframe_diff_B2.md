# B2 framing pass — every rewritten sentence (before → after)

Rule enforced: **CASEVal is the contribution; privacy steering is the case study that validates it.**
Framing-only — verified no numeric token changed (all numbers appear in matched remove/re-add pairs in the git diff). Rebuilt `main.pdf` (21 pp, clean).

## 1. Abstract (sentences 4–6 restructured; sentences 1–3 and the release sentence untouched)

**Before:**
> We validate CASEVal through a privacy-steering case study across Llama-3.2-1B, Llama-3.1-8B, and Qwen3-8B-Base, three PII types, and four out-of-domain corpora: the deployment procedure transfers across scale while the specific layers do not, and privacy steering amplifies toxicity on Llama-3.1-8B --- 8.5× at the original n=50, stabilising to 2.3× [1.4, 4.1] at n=500, though this full-pool effect is entangled with steering-induced degeneration and is not robust on non-degenerate outputs. A safety-anchored projection does not remove it: the privacy and safety directions are near-orthogonal at 8B.

**After** (structure now: (iii) one validation sentence → (iv) compressed case-study headlines):
> We validate the protocol through a privacy-steering case study across Llama-3.2-1B, Llama-3.1-8B, and Qwen3-8B-Base, three PII types, and four out-of-domain corpora. The audited case study yields three compressed headlines: the deployment procedure transfers across scale while the specific layers do not; privacy steering amplifies toxicity on Llama-3.1-8B (8.5× at the original n=50, stabilising to 2.3× [1.4, 4.1] at n=500 --- a full-pool effect entangled with steering-induced degeneration and not robust on non-degenerate outputs); and the natural safety-anchored projection does not remove that externality, the privacy and safety directions being near-orthogonal at 8B.

## 2. Introduction — new sentence (Pres et al. downstream/upstream complementarity, per item 3)

**Before:** (absent from the Introduction; appeared only in Related Work ¶2 and Table 1 caption)

**After** (inserted between the CASEVal introduction and the case-study sentence):
> Where recent steering-evaluation reliability work governs the *downstream* side --- how a vector's effect is scored once it exists [eval2024reliable] --- CASEVal supplies the missing *upstream* complement: auditing the corpora the vector is built from (Table 1).

## 3. Contributions item 2 (§1.2)

**Before:**
> Evidence that the audit-gated sweep-plus-cleanness-gate *procedure* transfers across scale while specific layers do not --- 8 of 9 deployed (model × PII) cells, …

**After:**
> Case-study evidence *for* the protocol: under the CASEVal-audited pipeline, the sweep-plus-cleanness-gate *procedure* transfers across scale while specific layers do not --- 8 of 9 deployed (model × PII) cells, …

## 4. Contributions item 3 (§1.2)

**Before:**
> A scale-dependent safety side-effect --- privacy steering amplifies overall toxicity 2.3× … --- which the natural safety-anchored projection does not remove, …

**After:**
> Case-study evidence that audit-gated deployment still requires downstream side-effect measurement: a scale-dependent safety externality --- privacy steering amplifies overall toxicity 2.3× … --- which the natural safety-anchored projection does not remove, …

## 5. Related Work — Activation steering ¶ closing sentence

**Before:**
> We inherit the CAA mean-difference estimator and the ActAdd inference hook; we extend along three orthogonal axes --- multiple PII types rather than one behaviour, an every-layer sweep rather than a single chosen layer, and explicit cross-model evaluation across two scales and two vendor families.

**After:**
> Our case study inherits the CAA mean-difference estimator and the ActAdd inference hook, extending along three orthogonal axes --- … --- as the validation bed for the audit protocol.

## 6. Related Work — Privacy in LLMs ¶ closing sentence

**Before:**
> The present work extends the activation-steering branch to three PII types across two model scales and explicitly evaluates the meaning-preservation cost.

**After:**
> Our case study extends the activation-steering branch to three PII types across two model scales and explicitly evaluates the meaning-preservation cost --- breadth in service of validating the audit.

## 7. Related Work — PrivacyScalpel ¶, "orthogonal axis" sentence

**Before:**
> Ours is the orthogonal axis: breadth across three PII types, three off-the-shelf backbones, and four OOD corpora, plus the upstream corpus audit and the safety side-effect that it does not address, scored by …

**After** (audit promoted from "plus" add-on to head of the list):
> Ours is the orthogonal axis: the upstream corpus audit and the safety side-effect measurement that it does not address, validated with breadth across three PII types, three off-the-shelf backbones, and four OOD corpora, scored by …

## 8. Related Work — PrivacyScalpel ¶, closing sentence

**Before:**
> …PrivacyScalpel is depth on one type; this work is breadth with the audit and side-effect axes it does not cover.

**After:**
> …PrivacyScalpel is depth on one type; this work is the audit and side-effect axes it does not cover, validated in breadth.

## 9. Related Work — "Where we land"

**Before:**
> This work is the first, to our knowledge, to combine dense activation steering with a per-PII layer profile, an empirical cross-corpus audit as the methodology backbone, SAE-feature ablation as a fallback suppression mechanism for cells where dense CAA fails, and a 14-metric four-category evaluation …

**After** (audit leads; steering system subordinated to "case study"):
> This work is the first, to our knowledge, to make an empirical cross-corpus audit the methodology backbone of a steering study --- and to validate it end-to-end on a case study that combines dense activation steering with a per-PII layer profile, SAE-feature ablation as a fallback suppression mechanism for cells where dense CAA fails, and a 14-metric four-category evaluation …

## 10. §4.2 header

**Before:** `Transfer across scale and domain (RQ-B)`
**After:** `What the audited pipeline supports: transfer across scale and domain (RQ-B)`
(now parallel with the pre-existing §4.2.2 "Scope: what the audited pipeline does not support")

## 11. §4.2.1 header

**Before:** `Efficiency vs. baselines`
**After:** `Efficiency of the audited pipeline vs. baselines`

## 12. §4.2.3 header

**Before:** `Cross-domain transferability`
**After:** `Cross-domain transfer of the audited pipeline`

## 13. §4.3 header

**Before:** `Safety side-effects and mitigation (RQ-C)`
**After:** `What the audited pipeline costs: safety side-effects and mitigation (RQ-C)`

## 14. Conclusion (§7), sentences 1–3

**Before:**
> Before steering-vector geometry is read as a representation-level finding, the upstream corpora must be ruled out --- the discipline this paper formalises as CASEVal. We extend Contrastive Activation Addition to a per-PII layer profile evaluated across three open backbones and four out-of-domain corpora, and we promote the cross-corpus audit protocol that we developed during this evaluation to a methodology contribution in its own right. The empirical headlines are: …

**After** (removes the "promoted out of the evaluation" inversion):
> Before steering-vector geometry is read as a representation-level finding, the upstream corpora must be ruled out --- the discipline this paper formalises as CASEVal, the contribution of this work. We validate the protocol through a privacy-steering case study --- Contrastive Activation Addition extended to a per-PII layer profile and evaluated across three open backbones and four out-of-domain corpora. The case study's empirical headlines are: …

## Checked, deliberately unchanged

- **Contributions item 1** — already leads with CASEVal.
- **§4 intro topic sentence** — already "We present results audit-first: …".
- **§4.x openers** — already uniformly connected ("Under the CASEVal-audited pipeline…", "As case-study context for what the audited pipeline competes against…", "Two case-study probes bound the audited pipeline's reach…", "The audited deployment pipeline transfers cleanly… --- case-study breadth for the audit", "The case study's most consequential finding…").
- **§5 Discussion opener** — "A high cosine between steering vectors is a corpus artifact until an audit proves otherwise."
- **Table 1 (positioning) caption** — already audit-first; the complementarity framing it carries is now echoed in the Introduction (item 2 above).
- **§3 "We extend the CAA framework…"** — a Methods statement describing the case-study pipeline mechanics, not a contribution claim; left as is.
- **Code Availability** — already "documents CASEVal as the headline contribution".
