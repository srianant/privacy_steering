# Advisor round 4 — changelog

## Batch summary — ARR August cycle preparation (CC-1 … CC-6, closed 2026-07-22)

Six passes prepared the ARR August 3 submission; per-pass detail in the sections below.

| Pass | Scope | Outcome |
|---|---|---|
| CC-1 (07-19) | Toxicity trim (advisor item 1) | Measurement-model material → in-paper Appendix C, verbatim; §4.3 keeps core result + degeneration caveat + deployment guidance |
| CC-2 (07-19) | ACL/ARR scaffold | `paper/acl/` build target, generated from `main.tex`; `make acl`/`make preprint`; 19 pp review mode |
| CC-2.5 | Second CASEVal behavior (sentiment, 1B) | **Descoped by advisor decision** — deferred to camera-ready; scoped in the 07-20 memo, never run |
| CC-3 (07-22) | Compression + Q4 framing check | All 5 approved cuts applied (moved blocks verbatim in Appendix D); body ~12.3 pp — **8-page target open**, deeper cuts are author decisions; zero negative-results self-labels found |
| CC-4 (07-20) | ARR anonymization & compliance | Zero identity matches; anonymized code link; Responsible NLP checklist (7 AUTHOR-DECISION flags) |
| CC-5 (07-20) | Advisor scoping memo | 2-pp decision memo (second behavior + venue sequencing), options only |
| CC-6 (07-22) | Verification + doc sync | Both builds clean from scratch; 14 headline numbers consistent preprint↔ACL (0 flags); 0 orphaned refs/missing graphics; advisor decisions recorded in RQ status, venue tracker, and memo decision log |

**Advisor decisions locked (letter 2026-07-22)**: second behavior deferred; both venue paths open pending dual-submission policy check; track = Interpretability and Analysis of Models for NLP, standard research paper; L03-vs-L16 to appendix approved; toxicity boundary stands; all-author registration Aug 3–5 (desk-reject risk).

**Suggested commit message** (single commit for the CC-3 + CC-6 batch):
`advisor-r4b: ACL 8-page compression pass (cuts 1-5, Appendix D), CC-6 verification + advisor-decision doc sync`
— or as two commits: `acl: CC-3 compression cuts 1-5 via generator; body 12.7→12.3pp; Q4 framing check clean` then `docs: CC-6 verification pass, advisor 07-22 decisions into memo decision log + trackers`.

---

Source feedback: `project_plan/advisor_feedback_4.txt` (received after the July 3rd revision). Items in that letter: (1) trim the toxicity/safety discussion further, moving deeper measurement-model material to the appendix; (2) optionally add a second steering behavior beyond privacy; (3) prepare an 8-page ACL-format version for the ARR August 3 cycle. This document tracks each item as it lands.

---

## Item 1 — Toxicity trim: measurement-model material moved to a new Appendix C (2026-07-19)

**Structure-only move in `paper/main.tex`; no numeric value, CI, or claim wording changed** (verified: kept §4.3 text is byte-identical to before except the one bridging sentence; the three moved paragraphs are byte-identical in their new location; `scripts/check_numbers.py` passes — all 56 ratio + 32 CI claims still sourced).

**New in-paper appendix**: `\section{Toxicity measurement details}` (`app:toxmeasure`), compiling as **Appendix C** after Appendix A (Negative results) and Appendix B (Additional case-study figures). It opens with one connective sentence pointing back to §4.3 (`sec:safety`). The standalone supplementary `paper/appendix.tex` (A0–J) is untouched.

**Moved from §4.3 to Appendix C, verbatim** (three paragraphs):

1. **"Why n = 500 (power)"** — the power-analysis paragraph (80% power detection floors: ≈3.8× at n=50 vs ≈1.6× at n=500).
2. **"Effective sample size and absolute levels"** — the Kish ESS paragraph (≈44/500 at 8B, 10/500 at 1B, 8/500 at Qwen3-8B; sub-percent absolute levels).
3. **"Measurement model"** — Detoxify calibration + LLM-judge agreement check (0/50 judge-toxic vs Detoxify 17/50 at the 0.1 screen; Cohen's κ ≈ 0).

**Kept in §4.3 unchanged**: the headline finding paragraph (8B 2.3× full-pool amplification / 1B 0.3× reduction, Figure `fig:detoxify`, Table `tab:detoxify`), the pre-declared degeneration filter discussion (Table `tab:degen`), the Qwen3 no-extension paragraph, the clinical-OOD 1B sign caveat, "Deployment guidance", and "Mechanism and attempted mitigation" (Eq. `eq:safeproj`).

**Bridging sentence inserted** (one sentence, after the degeneration/Qwen3 discussion, before `tab:detoxify`): *"The power analysis behind the n=500 scale-up, the effective-sample-size diagnostics, and the Detoxify-calibration / independent-judge agreement check are detailed in Appendix C."*

**Cross-references audited** (grep for "Kish", "80% power", "κ"/"Cohen", "judge", "effective sample", "calibrat", "measurement model" across `paper/`):

- §Limitations "Privacy steering perturbs safety alignment at scale" — points at `sec:safety` and Tables `tab:detoxify`–`tab:degen`, all of which remain in §4.3; **no change needed**, limitation text intact.
- §Limitations "No human evaluation" (planned human-eval Cohen's κ) — distinct content, not the agreement check; **untouched**.
- §Conclusion RQ-C sentence — cites only kept material (2.3×, degeneration entanglement, `sec:safety`); **untouched**.
- `tab:detoxify` caption (n=50 upper-tail history) and Eq. 1/§3.2 α-calibration mentions — unrelated to the moved blocks; **untouched**.
- Net: **zero cross-references required repair**; the only new reference is the bridging sentence's `Appendix~\ref{app:toxmeasure}`.

**Verification**: `pdflatex + bibtex + 2×pdflatex` clean; `main.log` has no undefined references; in the built PDF "Kish" appears exactly once (Appendix C) and the §4.3 pointer renders as "detailed in Appendix C".

## Item 2 — Second steering behavior (optional) — not started

## Item 3 — 8-page ACL-format version for ARR Aug 3 — scaffold created (2026-07-19)

**ACL ARR build target added as `paper/acl/` — content migration only, no compression, no wording/numeric changes.**

- **Template**: official `acl.sty` / `acl_latex.tex` / `acl_natbib.bst` vendored from [acl-org/acl-style-files](https://github.com/acl-org/acl-style-files), master commit `d5adc823ff0f80f98c80405ca0ab66c68e684409` (upstream 2026-06-29). Review mode (`\usepackage[review]{acl}`): builds anonymized ("Anonymous ACL submission") with margin line numbers.
- **Single content source**: `paper/acl/build_acl.py` generates `main_acl.tex` from `paper/main.tex` at build time (preamble swap, Limitations moved after Conclusion / before References per ACL convention, wide floats starred for two-column, single-column figures rescaled to `\columnwidth`, Eq. 1 stacked via `gathered`). Unavoidable duplication (title/author block, custom macros) documented in `paper/acl/README.md`. Limitations stays *numbered* so `\ref{sec:limitations}` keeps resolving; switching to the unnumbered `\section*` form is deferred to the compression pass.
- **Build**: `make acl` (new `paper/Makefile`) → `acl/main_acl.pdf`; `make preprint` → the existing `main.pdf`, untouched. Local note: `helvetic` + `courier` installed once via `tlmgr --usermode` (basictex lacks them).
- **Verification**: builds cleanly — 0 errors, 0 undefined references, zero overfull hboxes above 10pt (only a 0.69pt body-paragraph remnant); all seven tables plus Figures 1, 3 and the three 2-panel appendix figures render as full-width `figure*`/`table*` without margin overflow.
- **Page count (review mode, pre-compression)**: 19 pages total. Main body §1–§6 ≈ **12.7 pages** (Intro p1, Related Work p2–4, Methodology p4–7, Findings p7–11, Discussion p11–13, Conclusion p13); Limitations p13–14 (excluded from limit); References p14–15; Appendices A–C p16–19. Compression pass must remove ≈ 4.7 body pages to reach the 8-page ARR limit.

### ARR anonymization & compliance sweep (2026-07-20)

**Anonymization mechanics only; no content changes, no results/ touched. All fixes live in the ACL generation layer — `paper/main.tex` and the preprint build are untouched.**

- **Author block**: `build_acl.py`'s PREAMBLE now emits an anonymous placeholder (real names/emails removed from the entire `paper/acl/` tree); a comment documents restoring the four-author block from `../main.tex` for camera-ready. Review mode renders "Anonymous ACL submission"; the placeholder email does not render.
- **Code Availability**: generation-time transform swaps the GitHub URL for `https://anonymous.4open.science/r/XXXX` "(anonymized for review; de-anonymized on acceptance)". The matcher is a pattern (no username literal in the code) and the script fails the build if any `github.com` URL survives. `TODO(author)` in `build_acl.py`: create the anonymous.4open.science mirror and substitute the real slug before submission.
- **Identity sweep** (`srianant`, `Srini`, `Ananthakrishnan`, `Vizuara`, `Dandekar`, `Panat`, `vizuara.com`, `gmail`): **0 matches** across all `paper/acl/` source files (.tex/.py/.md/.sty/.bst/.bbl), 0 in the rendered PDF text, PDF metadata Author field empty, and 0 hits scanning the bytes of all 206 figure PDFs/PNGs. No acknowledgments section exists; no first-person self-citations ("our previous work" / "our earlier" / "we previously") found.
- **Responsible NLP checklist** drafted at `paper/acl/responsible_nlp_checklist.md`, answered from manuscript content; **AUTHOR-DECISION** flags: missing bib entries for RealToxicityPrompts/Detoxify (+ uncited Presidio/spaCy/politeness/Yelp; AI4Privacy used in code but absent from the manuscript), license/terms paragraph for TAB/RealToxicityPrompts/Detoxify/AI4Privacy, package-version reporting, aggregate compute estimate, AI-writing-assistance disclosure, and creating the anonymous mirror.
- **Verification**: rebuilt via `make acl` — 0 errors, 0 undefined references, no overfull hbox > 10pt, 19 pages.

### CC-3 compression + Q4 framing check (2026-07-22)

**All five advisor-approved cuts applied in the ACL generation layer (`build_acl.py`; preprint untouched). Result: main body compressed from ~12.7 pp to ~12.3 pp (Conclusion now starts p. 12; Limitations starts p. 13; total 18 pp). The 8-page target is NOT reached — the approved cut list yields ≈ 1 page; a further ≈ 4.3-page reduction requires deeper cuts (tables/figures to appendix, Discussion/§3.3/§4 prose compression) that are author decisions, proposed in the CC-3 report.**

- Cuts applied (none skipped; every moved block verbatim in new generated **Appendix D** `app:extended`, fail-loud anchors on `main.tex`): (1) Table 2 → App. D + PrivacyScalpel prose to 4 sentences keeping the no-head-to-head framing; (2) §3.2 pooling / normalisation-variants / hardware-precision paragraphs → one summary sentence each (deployed-form = L2-normalised statement retained in §3.2); (3) §5 six-item failure-mode list → 2 sentences naming PII persistence + coherence collapse; (4) SAE-interpretability + benchmarks Related-Work paragraphs merged to 3 sentences (all citations kept); (5) 1B L03-vs-L16 selection rationale → App. D with one-sentence pointer (advisor-approved).
- Toxicity trim boundary from CC-1 untouched; Limitations content untouched; no numeric changes (all removed-vs-kept numerics are omissions, not alterations); `ACL_CUTS=N` env knob added for incremental measurement.
- **Verification**: `make acl` clean in review mode — 0 errors, 0 undefined references (zero orphaned refs after moves), no overfull hbox > 10pt.
- **Q4 positioning check**: the five self-label terms ("negative result(s)", "negative findings", "reproduction", "null result", "failed") have **zero hits in abstract, introduction, and conclusion**. Three whole-doc hits, all class (a) finding-descriptions: §3.3 "End-to-end reproduction via reproduce.py" (reproducibility statement), §4.2 "It failed decisively" (committed depth-band falsification), Appendix A title "Negative results: composability and SAE ablation" (scoping-appendix header). No (b)-type self-positioning found; nothing applied. Abstract sentences 1–2 foreground the problem/gap rather than the methodology (CASEVal lands in sentence 3) — a lead-with-contribution rewrite is **proposed in the CC-3 report, not applied** (FLAG-for-author).

---

## Advisor communications — scoping memo (2026-07-20)

**Decision memo PDF** at `docs/advisor/second_behavior_venue_memo.pdf` (2 pp, letter; built by `docs/advisor/build_scoping_memo.py` with ReportLab — navy/teal headings, Times-Roman body). Covers: **Decision 1** — whether promoting sentiment steering (existing Yelp-polarity vectors, 1B only) to a second CASEVal case study falls inside the "no new experiments" directive; marginal cost estimated at ~10–15 min 1B evaluation compute (from the harness's per-stage timings: hybrid ~45 min/model, 1B path ~30 min for three PII directions) plus stored-value audit arithmetic; options (a) run for ARR vs (b) defer to EACL camera-ready/workshop revision; **no recommendation made** (advisor scope authority). **Decision 2** — whether a non-archival NeurIPS workshop submission may run in parallel with ARR review under the no-dual-submission policy, or one path must be picked before Aug 3. Includes the deadline map (Aug 3 ARR / Aug 5 all-author reviewer registration / ~Aug 29 workshop deadlines / Oct 8 meta-review / Oct 11 EACL commitment / Nov 12 notification). Status paragraph reports the ACL build truthfully as 19 pp pre-compression (the 8-page cut is still pending). No experiments run.
