# Advisor round 3 — changelog

Revised draft: `paper/main.pdf` (20 pp) + `paper/appendix.pdf` (4 pp), rebuilt from scratch 2026-07-03. This document maps each advisor item (1–5) to what changed and where, followed by the correctness fixes applied alongside and the pre-submission verification gate.

---

## Item 1 — Figure 1: too dense, too text-heavy, weak hierarchy, unclear flow

**Redesigned from scratch** (`paper/figures/fig1_pipeline.tex`; two candidates iterated visually, chosen candidate archived with alternatives in `paper/figures/fig1_candidates/`).

- Every box reduced to a **title + ≤3 short lines**; all parameter detail (gate thresholds, α values, metric counts, audit-dimension thresholds, Detoxify/RealToxicityPrompts) moved into the caption.
- **One accent color reserved exclusively for CASEVal**, which is now visibly larger than every other stage; the five audit dimensions appear as five numbered chips, with "≥2/5 fire ⇒ corpus-driven" as the single emphasized element (white-on-accent banner).
- Flow arrows labeled only with the object passed: *pairs → v̂⁽ˡ⁾ → layers → vectors → hooks*; SAE fallback kept as the one dashed branch.
- Note: the requested paperbanana generator was unavailable in the working environment; the sanctioned fallback (clean TikZ, same reduced-text design) was used. The one-paragraph generator description is archived for a future run.

## Item 2 — CASEVal should read as the contribution; privacy steering as the validating case study

**Framing-only pass, 14 rewrites, no claim or number changed** (verified mechanically: every numeric token in the diff appears in matched remove/re-add pairs). Full before/after list: `audit/reframe_diff_B2.md`.

- **Abstract** restructured to problem → CASEVal → one validation sentence → compressed case-study headlines → release.
- **Contributions 2–3** now open "Case-study evidence *for* the protocol…" / "Case-study evidence that audit-gated deployment still requires downstream side-effect measurement…".
- **Related Work**: four subordinations, incl. "Where we land" now leading with the audit; the PrivacyScalpel "orthogonal axis" sentence leads with the audit rather than appending it with "plus".
- **Introduction** gained the one-sentence downstream/upstream complementarity positioning vs. Pres et al. (previously only in Related Work ¶2 and Table 1's caption).
- **§4.2/§4.3 headers** made uniform with the existing "Scope: what the audited pipeline does not support": *"What the audited pipeline supports: …"*, *"…costs: safety side-effects and mitigation"*, etc.
- **Conclusion** no longer says the audit was "promoted" out of the steering evaluation; CASEVal is stated as the contribution, the case study as its validation.

## Item 3 — How were the CASEVal thresholds chosen? (threshold sensitivity)

**New experiment + new subsection §3.1.1 "Threshold sensitivity" + new figure** (`experiments/caseval_sensitivity.py`; artifacts `results/caseval_sensitivity/{sensitivity.json, summary.md, verdict_stability.pdf}`; canonical thresholds refactored into `src/audit/caseval.py`).

- Each of the five committed thresholds swept over a wide grid (length 1.1–2.5×, PROPN 1–15 pp, PII 0.05–0.5/row, BM25 ρ 0.2–0.8, logit-lens 20–60%) holding the others fixed, over **10 audited corpus pairs** (headline pair across corpus variants, all six privacy×tone pairs behind Fig. 6, and the safety negative control). Dimension *values* are measured from the existing audit artifacts — no model re-run.
- **Result:** the headline corpus-driven verdict is invariant across *every* dimension's entire grid under ≥2/5 and identical under ≥3/5; the safety control stays clean (3.4 pp PROPN margin); dimension 5 is non-binding throughout (no audited pair has a measured overlap — consistent with its stated weakest-dimension status, via non-computation).
- **Honestly reported nuance:** the weaker privacy×politeness / privacy×sentiment collisions sit at or below the 2/5 boundary, so those flags — unlike the headline — are firing-rule-dependent. The Fig. 6 caption was scoped accordingly (see "Also fixed" below).

## Item 4 — Safety/toxicity discussion lengthy and repetitive

**Deduplicated with a single-home policy** — full treatment of each caveat lives once in §4.3; everywhere else carries a one-clause pointer. No claim weakened or strengthened; every caveat verified surviving at least once.

| Section | Before | After | Δ |
|---|---:|---:|---:|
| §4.3 Safety (RQ-C) | 1716 w | 1279 w | −25% |
| §5 Discussion (incl. §5.1) | 997 w | 715 w | −28% |
| §6 Limitations | 566 w | 443 w | −22% |
| **Combined** | **3279 w** | **2437 w** | **−25.7%** |

- Deleted the wholly-duplicative "Scale-dependent sign" ¶; merged §4.3's "Mechanism" + "Safety-anchored projection" into one paragraph (Eq. 2 unchanged); merged the two Qwen3 ¶s.
- Collapsed §5 "Dual-use surface" and §5.1 "Safety interference…" — which restated each other's cosine numbers — into one subsection paragraph.
- The duplicated three-conditions deployment list now lives once (§5 "When the deployed profile should not be used"); §4.3's copy is a one-sentence pointer.
- Conclusion's RQ-C re-narration (including the projection-equation discussion) cut to two sentences.

## Item 5 — Leave-one-out dimension ablation

**New experiment + new table (`tab:caseval-ablation`) + 4-sentence paragraph in §4.1**, with a forward-reference from §3.1 replacing the previously unevidenced claim ("the ≥2/5 firing rule is robust to its omission" → now "…verified, not assumed, by the leave-one-out ablation in Table 5"). Artifacts: `results/caseval_ablation/{ablation.json, ablation_table.md}` via `experiments/caseval_ablation.py` (runtime <0.01 s; pure arithmetic on committed-threshold fire vectors).

- Each dimension dropped singly, plus the joint {dim 4, dim 5} removal; evaluated under both the proportional (≥2/4) and unadjusted (≥2-of-remaining) rules — **which coincide in every cell** (asserted, not assumed).
- **Result:** the headline verdict survives all 7 ablations (three independent dimensions fire); the safety control can never flip under ablation (fires only decrease — asserted in code) and stays clean; only genuinely borderline 2/5 pairs (sentiment×names) are ablation-sensitive, consistent with Item 3's rule-dependence finding.

---

## Also fixed in this round (claim↔artifact audit; full trail in `audit/claim_audit.md` + `audit/paper_fix_queue.md`)

1. **Names-retraction statistics unified** (§4.1, Fig. 10, App. F): drop 0.833, **95% CI [0.654, 0.972]**, n=78 — the previously printed [0.66, 0.96] matched neither the true 95% interval nor the stored 90% one; Fig. 10's "n as labelled" now states n=78. Verified by direct bootstrap recompute from the stored counts.
2. **Deployed vector form made explicit**: Eq. 1 now defines the unit-norm v̂⁽ˡ⁾ = v̄⁽ˡ⁾/‖v̄⁽ˡ⁾‖₂; Algorithm 1 consumes v̂; Figure 1 and §3.2 agree; α is documented as calibrated against unit-norm vectors (α and ‖v̄‖ trade off).
3. **Appendix E 8B baselines row** corrected from the 1B values (0.22/0.71/0.46) to the 8B artifact values (~0.32/0.71/0.12).
4. **Qwen3-8B evaluation scale**: 37 residual-stream layers (not 33) → 33,300 comparisons (not 29,700).
5. **1B L16 canonical drop**: 0.806 ± 0.028 (the deployed-corpus bucket; prose had cited a different bucket's 0.804 ± 0.021).
6. **SAE monosemanticity floor**: ≥50% on every cell (two 1B cells are 5/10); Appendix I now reports ~70% across the four labelled 8B/Qwen3 cells (was "five cells / ~72%").
7. **Kish top-ten mass range**: 40–74% (Qwen3's 74.0% exceeded the previous 40–69% bound); Kish ESS values now persisted in `results/safety_n500{,__papervec}_table.md`.
8. **"8 of 9" deployed cells** unified everywhere (the "7–8 of 9" hedge retired); **Appendix J corpus counts** corrected to 150 source sentences per PII type × 3 methods = 450 rows each (1,350 across the three primaries); **Appendix D** "~30 GPU-hours" corrected to ~30 minutes of audit compute (the artifact-backed figure).
9. **Fig. 6 caption scoped**: the audit dissolves the formality cosines; the politeness collision rests on a single shared corpus axis and sits below the ≥2/5 boundary (§3.1.1) — required for consistency with the new threshold-sensitivity section.

## Pre-submission verification gate (this round)

- Both PDFs rebuilt from scratch: **0 undefined references/citations, 0 duplicate labels, 0 overfull hboxes** (one benign font-substitution notice).
- `scripts/check_numbers.py`: **PASS** — 56 ratio + 32 CI claim instances all sourced against `results/claims_manifest.json` (new tokens [0.654, 0.972] and 1.74× registered with provenance).
- Full claim re-audit against artifacts (independent verification pass over the updated text, including both new experiment sections): **0 FAIL across 30 checks** — all previously-flagged items fixed, both new sections match their artifacts cell-for-cell, abstract↔body identity confirmed. Details: `audit/claim_audit.md` gate addendum.
- Internal-consistency invariants checked: caption-vs-body n's (n=78 ×2, n=124 ×3, n=500 ×15 all consistent); Eq. 1/Alg. 1/Fig. 1/§3.2 agree on the deployed L2-normalised form; Table 4's one-clause caveats match the shortened body sections; Figure 2's dimension values reconciled with the sensitivity artifact (§3.1.1 notes exact-mean vs rounded-mean conventions); abstract numbers match body/tables.

## Open item (deliberately not decided unilaterally)

- **Baselines "runner-up / second place" framing** (`audit/paper_fix_queue.md §B2`): the project's own `stats_rigor_report.md` flags that caa-hybrid's second-place ordering below Presidio is not Holm-significant at the per-prompt level (6/18 cells, directionally mixed), and on 8B LoRA also reaches the entity-typed floor. Proposed one-clause caveat is drafted in the queue; awaiting a decision on wording vs. restricting the claim to significant cells.
