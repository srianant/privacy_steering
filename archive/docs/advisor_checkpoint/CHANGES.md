# Advisor checkpoint — what changed and where

Restructured paper: `restructured_paper.pdf` (19 pp; new order Intro → Related Work →
Methodology → Findings → Discussion → Limitations → Conclusion → Code Availability →
References → Appendices). Standalone Fig 1/2 renders alongside.

Section/figure numbers below refer to the restructured PDF. Workstream tags `[F5] [F6]
[RC] [F9]` are as given in the revision instructions; the `[F1]–[F4]/[RA]/[RB]` mapping
to the original advisor letter is **the one open item to confirm** (see OPEN_QUESTIONS).

| Feedback / workstream | What changed | Where |
|---|---|---|
| **Reframe around the audit** (WS1) | Audit protocol promoted to the centrepiece and named **CASEVal**; privacy steering demoted to a case study; title + abstract rewritten. | Title; Abstract; §3.1; Fig 2 |
| **Slim intro / collapse RQs** (WS2) | 6 RQs → 3 (RQ-A audit / RQ-B transfer / RQ-C side-effects); 4 contributions → 3; non-claims moved to Limitations. | §1.1–1.2; Table 2 |
| **Schematic figures** (WS3) | New end-to-end pipeline schematic (Fig 1) and 5-dimension audit flowchart (Fig 2), vector TikZ, takeaway-first captions. | Fig 1, Fig 2 |
| **Scale + statistics** (WS4) | Safety eval scaled n=50→**n=500/model**; contextual cell n=8→n≥100; bootstrap CIs + paired Wilcoxon + Cliff's δ + multiplicity correction throughout. | §4.3; Table 3; §3.3 |
| **Mechanisms + cheap experiments** `[F5]` (WS5) | Added §5 "Why these patterns emerge"; ran the safety-anchored projection (Eq. 2) — **ineffective**, directions near-orthogonal at 8B; SAE-redundancy curve; **replaced every "non-orthogonality mechanism" assertion with measured cosines.** | §5; §4.3; Fig 8; §3.1 |
| **Figure overhaul** `[F6]` (WS6) | Shared `pubstyle` (locked colours, ≥9 pt, vector PDF); all 8 data figures rebuilt; **5-figure main-text budget** (Figs 1–5), rest to appendix; every caption takeaway-first. | Figs 1–11 |
| **Baseline-paper positioning** `[RC]` (WS7) | Positioning table (only this work checks audit+safety+weight-free); downstream-vs-upstream eval-reliability paragraph; PrivacyScalpel comparison (breadth-vs-depth, **no head-to-head**). | §2; Tables 1–2 of §2 |
| **Structure + final pass** `[F9]` (WS8) | Full restructure (above); register cleanup (repo paths/datestamps/jargon removed); 3-row RQ summary; `check_numbers.py` + `claims_manifest.json` (numeric-claim CI gate, **passing**); `reproduce.py --scope figures` regenerates every figure (6.6 s) with a manifest. | Whole paper; `scripts/`, `results/claims_manifest.json` |

## Headline numbers as they now stand (n=500, sourced + checker-verified)
- 8B overall toxicity **2.3× [1.4, 4.1]** (full pool); 1B **0.3× [0.2, 0.8]**; Qwen3 null.
- Both are **entangled with steering-induced degeneration** (89–93 % of 8B steered outputs are repetition loops); on the non-degenerate subset neither CI excludes 1.0.
- Safety-anchored projection (Eq. 2) does **not** remove the effect — cos(v_priv, v_safety) ≈ 0 at 8B.
- Audit case study: cos = 0.994 dissolves into corpus asymmetries (3 of 5 dimensions fire).
- Transfer: procedure transfers (30/46 1B sweep cells; **8 of 9** deployed cells); addresses 15–17 % band is 8B-class only.
