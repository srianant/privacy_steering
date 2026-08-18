# Response to the review of 2026-08 — JUDGe build

Point-by-point against your letter's sections 1-11. Line numbers are
`paper/judge/main_judge.tex` unless stated. Build verified 2026-08-18,
sha256 `2c9b2cfb27cfa1ca45be3c267bb6d69b079c24d3c8e1dfe3b27779f6f5ea14c6`.

---

## A. Needs your decision before submission

Most urgent first. Deadline **2026-08-29**, 11:59 pm AoE.

| # | Decision | Why it is blocking | Default if you say nothing |
|---|---|---|---|
| 1 | **The anonymous mirror was not built.** You wrote that the mirror approach is preferable (§8). The author decided against it on 2026-08-13: the artifact names cited in the paper are distinctive enough that even an anonymised copy could be matched back once the repository goes public. | This reverses an explicit recommendation of yours, and you have not been told. It is the checklist's only `\answerNo`. | Repository stays private through review, no mirror, reproducibility point conceded. |
| 2 | **Two figures, not three.** Item 11c's downstream-evaluator figure was built and then withdrawn in favour of keeping the agreement table in the body. | Item 11c is unsatisfied. Table 2 carries the kappa matrix but **no degeneration data**, which was the part only the figure covered. The figure source is retained and can be re-wired in minutes. | Ships with two figures and one table. |
| 3 | **kappa(judge, judge) is reported as *undefined*, not 1.00** (§4). | You described it as "structurally 1.00". Printing 1.00 was tried and reverted: it contradicted the adjacent sentence stating the coefficient is 0/0. Our implementation short-circuits `pe >= 1`; `scikit-learn` returns `nan` on the same input. | Ships as *undefined*, with the 1.00 convention explained in Limitations. |
| 4 | **Two sentences flagged on re-reading**, neither introduced by this revision: the abstract's "audit that tests … **and apply** it" (subject disagreement), and `:249` where a sentence split left "Its" reaching a clause back. | Both are rewrites, not punctuation, so they were left alone. | They ship as-is. |
| 5 | **§Discussion opens cold on a `\paragraph`.** A lead sentence was written and reverted purely to reclaim page space. | Text preserved; there are now 161 pt spare. | Stays absent. |
| 6 | **`:429`** refers to "the agreement figures" without naming the classifier disagreement. | Borderline against your §6. Reads as a caveat on how to read the figures, not a result claim, so it was left. | Stays as-is. |

---

## B. Point-by-point

| § | You asked | Done | Where | Verification |
|---|---|---|---|---|
| 1 | Abstract: "cannot express" is imprecise; margins are degenerate, so kappa is structurally uninformative | **Yes** | `:81-83` | "computable but structurally uninformative here: with the judge margins degenerate, every kappa is determined by the marginals rather than by rater concordance". The same correction was applied to the two body sites that repeated the old phrasing. |
| 1 | Do not let the n=50 result sound broader than it is | **Yes** | `:78-80` | "deliberately score-enriched (top-25 by score plus 25 from the remainder), so this is a case study in an evaluator-validity failure mode, not an estimate of classifier reliability". Abstract 217 to 244 words. |
| 1 | Keep the analysis-plan and falsification mentions | **Yes, unchanged** | end of abstract | Both present. House style writes "committed" rather than "pre-registered". |
| 2 | Keep the title | **Yes, unchanged** | `:52` | Recorded as GROUND_TRUTH G11. Tracker row added and closed. |
| 3 | Preserve the conservative second-judge framing | **Yes, unchanged** | `:396-404` | "reduces the exposure; it does not remove it"; the corpus generator still shares a vendor family with Judge A. No sentence claims the second judge proves the judges correct. |
| 4 | Say kappa = 0.00, not kappa ~ 0 | **Already true** | `:332` | Prose used exact `0.00` throughout. Zero occurrences of "~ 0" in the rendered PDF. |
| 4 | Make clear Fleiss kappa is not a reliability estimate | **Yes** | `:302-306`, `:323` | Non-interpretation statement in exactly two places: first prose mention and the table caption. |
| 4 | "judge-vs-judge kappa is structurally 1.00" | **Diverged — see decision 3** | `:296` | Rendered *undefined*. |
| 5 | Report the degeneration sub-analysis as not testable | **Already correct** | `:414-421` | 49/50 degenerate, no contrast group, "not executable rather than substituting a weaker test". A sentence naming the workshop moral was added. |
| 6 | Two judges agreeing is not judges validating the classifier | **Yes** | `:75-77`, `:112-114`, `:289` | Your canonical sentence, in your wording ("two independent cross-vendor judges"), is the first mention in abstract, intro and results. `:289` states outright that judge-judge agreement is not judge validation of the classifier. |
| 7 | Do not reopen ARR; do not contact the chairs | **Yes** | trackers | All ARR rows carry the reason "advisor instruction 2026-08: JUDGe is the sole target; do not contact ARR chairs." Repo-wide sweep for any live instruction to contact chairs or publish the repository: zero hits. `paper/acl/` remains frozen under tag `acl-freeze-2026-07-25`. |
| 8 | Keep the repository private; mirror; de-anonymised on acceptance | **Partly — see decision 1** | `:526` | Private: yes. Mirror: no. De-anonymisation sentence present and unchanged. Anonymity audit: 0 identity hits across source, PDF text, PDF metadata and raw bytes; 0 occurrences of the real slug. The build's anonymity guard was widened from `main_judge.tex` alone to the checklist, the generated macros and the figure asset bytes, and negative-tested. |
| 9 | Keep the paper on the five-beat hierarchy | **Yes** | whole build | Sections reordered onto the spine; the upstream story no longer has the downstream story wedged inside it. Analysis in `NARRATIVE_MAP.md`. |
| 10a | Clear progression: problem, why existing approaches fall short, what CASEVal contributes, how the experiments establish it | **Yes** | `:94-105`, `:118-131` | The second question was the one the paper never answered; now at `:103-105`. All four contributions carry section cross-references. |
| 10c | Remove em dashes | **Complete** | build-wide | 0 U+2014, 0 `---`, 0 `\textemdash` in `main_judge.tex` and `checklist.tex`. The two "not applicable" cells in Table 2 are en dashes. `fig2_audit.pdf` has **0** baked em dashes. En-dash count unchanged, so no numeric range was damaged. |
| 10b, 11a | Pipeline schematic showing where evaluator-validity failures occur | **Yes — Figure 1** | `:135` | All six stages of your chain: corpora, steering vectors, CASEVal audit, downstream evaluators, judge validation, findings, with three failure points marked. No generative model was used for any figure; all three are diffable source. |
| 11b | CASEVal/upstream figure explaining the cos = 0.994 finding | **Already existed — Figure 2** | `:174` | Your "we currently have only one figure" referred to this one. Its five dimension statistics are now registered with provenance (GROUND_TRUTH G13-G18) and its layer label corrected. |
| 11c | Downstream-evaluator figure | **Withdrawn — see decision 2** | — | Built, then replaced by Table 2 in the body. |
| 11 | Around three strong figures | **Diverged — two** | — | Figure 1 and Figure 2, plus Tables 1 and 2. |

---

## C. Found while checking, and fixed

| Finding | Consequence |
|---|---|
| **The headline cosine was mislabelled.** The paper said "at L12", but the cited source (`audit/data_audit.md:17`) describes the addresses vector at L03 and the formality vector at L12. `results/claims_manifest.json` already registered the cross-layer form. | Corrected in all three builds (JUDGe, preprint, ACL). **Both readings give 0.994**, which is why no numeric check ever caught it: every lint verifies that a value has a source, not that the claim matches it. |
| **Three headline counts were rendering as `8of9`, `30of46(65%)` and `0of46`.** A text-valued macro inside `$...$` silently loses its spaces. | Fixed. It compiled cleanly and passed every lint, so it was found only by reading the rendered page. |
| **Licence coverage was incomplete.** The three backbones and `scikit-learn` were used and named but carried neither citation nor licence line. | Added, each verified against its official source and recorded with a URL. |
| **The NeurIPS checklist had never been wired into the build** (fixed before this round) and is now complete: 16 of 16 answered, rendering from p9. | Removal was later requested and declined: the template states papers without it are desk rejected, and checklist pages do not count toward the page limit. |

---

## D. Build state

| | |
|---|---|
| Body, excluding references | **5.75 of 6.00** text blocks — fits |
| Total pages | 16 |
| Float layout | Figure 1 p2, Figure 2 p3, Table 1 p4, Table 2 p5 |
| References begin / checklist begins | p6 / p9 |
| Undefined references / citations | 0 / 0 |
| Overfull boxes | 0 |
| `values.py --check` | 55/55, 0 mismatch |
| `check_numbers.py` | PASS |
| Anonymity guard | clean |

---

## E. Not actioned, with reasons

| Item | Reason |
|---|---|
| Rename the `judge_agreement_v2` directory | Under `results/`, 94 occurrences across 13 files including the provenance chain. Prose uses the display name `cross_vendor_judge_agreement`, mapped once to the real path at `:324`. A real rename belongs at camera-ready. |
| Em dashes in `paper/judge/source/*.tex` | Verbatim slices of `paper/main.tex`, never `\input`, so they never reach the PDF. Editing them breaks the build's verbatim assertion. |
| Bib entries for RealToxicityPrompts and Detoxify | Not missing. Both present and cited. |
| Re-verify the pre-existing licence terms (RTP, Detoxify, Presidio, spaCy) | Only the four newly added terms were verified against source; the pre-existing four were left as asserted. |
| Old cosine label in four `docs/manuscript/` files | Historical documents, carrying stale numbers by project convention. |
