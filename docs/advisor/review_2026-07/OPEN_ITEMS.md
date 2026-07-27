# Open items before ARR submission (Aug 3) — status as of 2026-07-25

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
