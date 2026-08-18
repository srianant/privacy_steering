# Open items before ARR submission (Aug 3) — status as of 2026-07-25

> **SUPERSEDED 2026-07-30 (CC-9) by your letter of 2026-07-26.** ARR is
> dropped — its multiple-submission policy does not permit a parallel
> refereed-workshop submission — and **JUDGe 2026 ("Can We Trust the Judge?",
> NeurIPS 2026 workshop, deadline Aug 29, 6 pp excluding references,
> double-blind) is the sole submission target.** The ACL build is frozen for a
> possible later ARR cycle — `paper/acl/` stays in place as the copy of
> record (git tag `acl-freeze-2026-07-25` marks the freeze point); `make acl`
> still builds and the review PDF is unchanged. The list below is kept as the record of where the ARR path stood;
> per-item disposition is at the bottom. Live tracker:
> `project_plan/venue_tracking.md`.

## Blocking — need your input

1. **Page budget: main body 10.77 pp vs the 8-page limit (residual 2.77 pp).**
   Your amended cut list is fully applied and yielded 1.44 pp. The remaining
   bulk sits in: §2 Related Work (~1.8 pp incl. the Figure 1 + positioning-table
   float page), §3 Methodology (~2.6 pp), §4 Findings (~3.5 pp), and the large
   floats — Figure 1 pipeline + Table 1 positioning (~1 pp jointly), Figure 3
   audit flowchart (~0.45 pp). Closing the residual requires cuts of that
   class; we have not improvised any and await your direction on which to take.
2. **Abstract text.** Lead-with-contribution opening approved in your letter,
   but no draft text exists on record — please send yours or approve our
   drafting one for your review.
3. **Toxicity-table condensation.** Proposal to merge the two §4.3 tables into
   one (values verbatim, ≈ 0.11 pp saved; details in CHANGES.md) — approve/decline.
4. **Venue / dual-submission check** (carried from your 07-22 letter): your
   verification that ARR's policy permits a parallel non-archival NeurIPS
   workshop submission. The workshop list is now out (73 venues as of 07-25;
   closest fits: JUDGe — Reliable Evaluation for LMs; Who Verifies the
   Agents?; deadlines ~Aug 29).

## Blocking — author-side mechanics (no advisor input needed)

5. **Anonymous code mirror**: create the anonymous.4open.science mirror and
   substitute the real slug for the `XXXX` placeholder in the build
   (TODO marked in `paper/acl/build_acl.py`).
6. **ARR reviewer registration**: all four authors, Aug 3–5 window
   (desk-reject risk; accounts exist per your letter — registration itself
   still to be completed).

## Drafted, awaiting your review

7. **Responsible NLP checklist** (`paper/acl/responsible_nlp_checklist.md`) —
   drafted in full; three substantive items flagged AUTHOR-DECISION:
   (a) missing bib entries — RealToxicityPrompts, Detoxify (+ uncited
       Presidio/spaCy/politeness/Yelp; AI4Privacy used in code, absent from
       manuscript);
   (b) license/terms paragraph for TAB / RealToxicityPrompts / Detoxify /
       AI4Privacy;
   (c) AI-writing-assistance disclosure.
   (Two further optional flags: package-version table; aggregate compute
   estimate.)

## Resolved this round (for your records)

- Condensed CASEVal summary table in main body — done (result-centric design).
- Figure 2, Algorithm 1, full Tables 3–5 → appendix, verbatim — done.
- Discussion/protocol compression — done to the extent of the approved list.
- Post-compression verification — clean (builds, cross-version numbers,
  anonymization, references; details in CHANGES.md).

---

## Disposition after the 2026-07-26 venue decision (recorded 2026-07-30, CC-9)

**Closed as moot** — the reason for each, for the record:

| # | Item | Closed because |
|---|---|---|
| 1 | 8-page ARR compression residual (main body 10.77 pp vs 8.0) | No ARR submission. The JUDGe target is a 6-page single-column **rewrite** from extracted source material, not a further compression of the ACL build, so the 2.77 pp residual does not carry over. The ACL build is frozen at 10.77 pp. |
| 3 | Toxicity-table condensation (2 tables → 1, ≈ 0.11 pp) | A float-balance optimisation on a now-frozen build. Superseded by the JUDGe float budget, whose page areas are measured in `paper/judge/README.md`. |
| 4 | Venue / dual-submission policy check | **This item produced the decision.** Your check returned that ARR forbids the parallel refereed-workshop submission; ARR was therefore dropped and JUDGe became the sole target. |
| 6 | ARR reviewer registration, all four authors, Aug 3–5 | No ARR submission, so the registration window and its desk-reject risk no longer apply. JUDGe submits via OpenReview (opens Aug 1); co-author accounts already exist. |

**Closed 2026-08-18 (CC-22), all three:**

| # | Item | Status |
|---|---|---|
| 2 | Abstract text (lead-with-contribution) | **CLOSED 2026-08-18.** JUDGe abstract written and revised (CC-15); advisor letter 2026-08 §1 confirms "the lead-with-contribution opening is working well". Scope caveat added per the same letter. |
| 5 | Anonymous code mirror + slug substitution | **CLOSED 2026-08-18 — superseded, not delivered.** Author decision 2026-08-13: no mirror. The repository stays private through review because the artifact names cited in the paper would make a searchable public copy defeat double-blind. Recorded as the checklist's only `\answerNo` (`paper/judge/checklist.tex:72-73`). No slug placeholder exists to substitute. |
| 7 | Responsible NLP checklist | **CLOSED 2026-08-18.** Retargeted to the NeurIPS checklist and completed: 16 of 16 items answered (12 Yes, 1 No, 3 NA), zero `\answerTODO`, wired in at `paper/judge/main_judge.tex:554`, renders from p10. The three AUTHOR-DECISION items are resolved — (a) no bib entries were missing, (b) licence coverage extended to the three backbones and scikit-learn with verified sources (CC-21), (c) LLM-usage answered Yes per the Q5 ruling. |

**New and blocking:** the 6-page rewrite itself. `paper/judge/main_judge.tex` is
a scaffold — every section is a `\todo{}` placeholder. Source material was
extracted **verbatim** to `paper/judge/source/` (7 files; inventory in
`paper/judge/source/README.md`); no manuscript prose was written and no numeric
or claim was changed.
