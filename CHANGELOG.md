# Paper changelog

Rounds CC-1 … CC-6 are recorded in `CHANGELOG_advisor_round3.md` and
`CHANGELOG_advisor_round4.md`; this file starts at CC-7.

## CC-8 — Post-compression re-verification + advisor review package (2026-07-25)

**All verification gates pass; one advisor-directive item remains structurally
open (abstract swap — blocked on missing approved text, carried from CC-7).**

1. **Builds** — all three targets clean from scratch: `make preprint` (20 pp,
   0 errors / 0 undefined refs / 0 overfull), `make acl` review mode (20 pp,
   0 errors / 0 undefined refs; only the pre-existing 0.69 pt remnant, under
   the 10 pt gate), and a final-mode compile check (review→final switch on the
   generated file, separate jobname; 20 pp, clean; throwaway artifacts not
   kept under version control). No `acl-final` make target exists — final mode
   is the documented review→final switch; content untouched per CC-7 constraint.
2. **14-headline cross-version check** (preprint PDF ↔ ACL PDF, token-level):
   14/14 present in both, 0 flags (cos 0.994; 8 of 9; 30 of 46; 0 of 46;
   15–17%; 2.3× [1.4, 4.1]; 0.3× [0.2, 0.8]; 8.5×; n=500; 0.655±0.025;
   0.253±0.069; 0.833 [0.654, 0.972]; 17/50 κ≈0; |cos| ≤ 0.03).
3. **Orphaned-ref check incl. all CC-7 moved blocks** — tab:1b_matrix,
   tab:rq-evidence, tab:caseval-ablation, fig:threshold-sensitivity, alg:hook,
   tab:caseval-summary, tab:oodcorpora: each defined once, referenced ≥ 1,
   resolves in the aux; zero `??` in either rendered PDF.
4. **CC-4 anonymization sweep re-run** on the compressed review tree:
   0 identity matches (srianant / Srini / Ananthakrishnan / Vizuara / Dandekar
   / Panat / vizuara.com / gmail) across all `paper/acl/` sources, rendered
   PDF text, PDF metadata (Author empty), and 219 figure binaries. The three
   `github.com` hits are the vendored ACL-template URL (acl.sty, README) and
   the anonymization guard's own pattern in build_acl.py — not identity traces;
   the body-URL guard still fails the build if a github.com URL survives.
5. **Merged-table value verification scripted** at
   `paper/acl/check_caseval_summary.py`: every numeric token in
   `tab:caseval-summary` checked against its verbatim appendix source table or
   committed prose — **15/15 verified, 0 MISMATCH** (exit-code gated; re-run
   after any regeneration).
6. **Advisor review package** at `docs/advisor/review_2026-07/`:
   `main_acl.pdf` (compressed review build), `CHANGES.md` (cut-by-cut savings,
   selected result-centric table design + rationale, abstract status stated
   honestly as NOT swapped + request for text, toxicity-vs-CASEVal balance
   report), `OPEN_ITEMS.md` (blocking decisions, author mechanics, drafted
   items awaiting review).
7. **Decision logs updated** (project_plan/RQ_STATUS.md addendum +
   project_plan/venue_tracking.md — note: the tracked-docs replacement policy
   keeps these under project_plan/, not docs/): advisor 2026-07-25 resolutions
   recorded as they stand — condensed-table alternative **adopted and
   implemented**; lead-with-contribution abstract **approved but NOT applied**
   (no draft text on record; blocked); registration — **accounts confirmed
   all-authors, reviewer registration itself still due Aug 3–5**.

**Suggested commit message** (single commit for the CC-7 + CC-8 batch):
`advisor-r5: ACL compression cuts 6-12 (merged CASEVal summary table, body 12.21→10.77pp), CC-8 re-verification + advisor review package`
— or as two commits:
`acl: CC-7 cuts 6-12 via generator — merged result-centric CASEVal table, Fig2/Alg1/Tables 3-5 to Appendix D; body 12.21→10.77pp (8pp target open, residual 2.77pp)`
then
`docs: CC-8 verification (builds/14-number/anonymization/summary-table checks all clean) + advisor review package docs/advisor/review_2026-07 + 07-25 decision log sync`

## CC-7 — Revised compression pass, advisor-amended cut list (2026-07-25)

Source directives: `project_plan/advisor_feedback_6.txt` (keep condensed
CASEVal core evidence in the main body; toxicity = supporting analysis;
lead-with-contribution abstract approved). All edits are ACL-generator-side
(`paper/acl/build_acl.py`, cuts 6–12); `paper/main.tex` is byte-untouched, so
`make preprint` and the claims manifest are unaffected. Every relocated block
reappears verbatim in generated Appendix D (`app:extended`).

**Selected merged-table design (author choice, Phase 1): result-centric
(Candidate B)** — one row per headline finding (cos 0.994, 8 of 9, 30 of 46,
0 of 46, 15–17%, κ≈0), single-column float `tab:caseval-summary`, inserted at
the top of §4; full `tab:1b_matrix` / `tab:rq-evidence` /
`tab:caseval-ablation` moved verbatim to Appendix D with cross-refs from the
merged caption ("Full per-cell results in Tables 6–8").

**Final page count (review build, `make acl`): main body 10.77 pp**
(through Code Availability; §7 Limitations starts at p11 col 2, 54% down),
20 pp total with references + appendices. Zero undefined references; zero
overfull hboxes. **The ≤ 8.0 pp acceptance target is NOT met: residual
+2.77 pp. Per the CC-7 instruction, no further cuts were improvised — the
residual is reported for author/advisor decision.**

### Cut-by-cut savings (estimated vs actual, review-mode pp)

| Cut | Content | Est. | Actual | Main body after |
|---|---|---|---|---|
| — | baseline (CC-3 cuts 1–5) | — | — | 12.21 |
| 6 | merged CASEVal summary table; Tables 3–5 → appendix | 0.48 | 0.48 | 11.73 |
| 7 | Fig. 2 threshold sensitivity → appendix (§3.1.1 prose kept) | 0.20 | 0.21 | 11.52 |
| 8 | Algorithm 1 → appendix; one-sentence hook summary in §3.2 | 0.12 | 0.12 | 11.40 |
| 9 | Discussion −~45% (cross-model restatement ¶ removed; §5.1 intro, layer-patterns, dual-use, SAE ¶s condensed; deployment-guidance ¶ kept verbatim) | 0.40 | 0.31 | 11.09 |
| 10 | §3.2/§3.3 corpus+protocol collapse + appendix corpus-stats table (`tab:oodcorpora`) | 0.50 | 0.27 | 10.82 |
| 11 | §4.1–4.2.1 transitional restatements | 0.50 | 0.05 | 10.77 |
| 12 | RQ bullets → prose | 0.30 | <0.05 | 10.77 |
| | **Total** | **2.50** | **1.44** | **10.77** |

Numeric claims, CI brackets, falsified-hypothesis framing, and retraction
language: unchanged everywhere (all merged-table values copied verbatim from
their source tables/prose; `results/`, `vectors/`, `audit/` untouched).

### Balance check (advisor positioning directive)

Main-body float inventory (9 floats): fig:pipeline (F1, p3, full-width),
tab:positioning (T1, p3, full-width), **tab:caseval-summary (T2, p6,
single-column, 231 pt ≈ 0.16 pp)**, fig:audit (F2, p7, full-width),
fig:per-entity (F3, p8), fig:baselines (F4, p8), fig:detoxify (F5, p9,
single-column), tab:degen (T3, p10, full-width, 98 pt ≈ 0.14 pp),
tab:detoxify (T4, p10, full-width, 127 pt ≈ 0.18 pp).

Page share: CASEVal content (§3.1–3.1.1 + §4.1 + merged table) ≈ 1.75 pp
(16.3% of main body) vs toxicity content (§4.3 incl. fig:detoxify + the two
toxicity tables) ≈ 1.38 pp (12.8%) — CASEVal leads overall, satisfying the
"toxicity as supporting analysis" directive at the section level. However,
**the two toxicity tables (0.32 pp) occupy more main-body area than the
merged CASEVal table (0.16 pp) → FLAG-for-author** with this proposal:
condense tab:degen + tab:detoxify into a single table (rows = 3 models;
columns = v̄→s̄, overall ratio [CI] full pool, threat ratio [CI], clean-subset
ratios under both degeneration filters, regime; captions merged, all values
verbatim) — estimated single-table height ≈ 0.21 pp, recovering ≈ 0.11 pp.
Not executed pending author approval.

### Flags

1. **Abstract (step 11) — NOT replaced.**
   `docs/manuscript/drafts/abstract_v2_lead_contribution.md` does not exist,
   and no equivalent approved lead-with-contribution abstract draft was found
   anywhere in the repo or git history (searched `docs/`, `project_plan/`,
   `paper/`, historical `docs/manuscript/abstract.md` predates the CASEVal
   reframe). Per instruction, it was flagged rather than re-drafted; the
   current abstract stands until the author supplies the approved text.
2. **Toxicity-table condensation proposal** (see balance check above).
3. **Residual +2.77 pp to the 8.0 pp target** — STOP per instruction. For
   the author's next decision round: the remaining bulk sits in §2 Related
   Work (~1.8 pp incl. the p3 float page), §3 (~2.6 pp), §4 (~3.5 pp), and
   the two full-page/large floats fig:pipeline + tab:positioning (~1 pp
   jointly) and fig:audit (~0.45 pp).
