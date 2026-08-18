# Response to the review of 2026-08 — JUDGe build

Point-by-point against your letter's sections 1-11. Line numbers are
`paper/judge/main_judge.tex` unless stated. Build verified 2026-08-18.

---

## A. Needs your decision before submission

Most urgent first. Deadline **2026-08-29**, 11:59 pm AoE.

| # | Decision | Why it is blocking | Default if you say nothing |
|---|---|---|---|
| 1 | **Layer label in the preprint and ACL build.** The JUDGe build now says the cosine is `cos(v_addr@L03, v_formality@L12)`. `paper/main.tex:296` still says "at L12", and `paper/acl/` inherits from it. | The two builds now describe the same figure differently. The JUDGe wording is the correct one; the preprint's cited source line never supported "at L12". | JUDGe ships correct, preprint stays inconsistent. |
| 2 | **Three em dashes remain inside `fig2_audit.pdf`** (banner and verdict box). | Fixing them edits `paper/figures/fig2_audit.tex`, which also feeds `paper/main.tex` and the **frozen** ACL build. | They ship. Body prose is otherwise em-dash free. |
| 3 | **Two sentences flagged on re-reading**, neither introduced by the sweep: the abstract's "audit that tests ... **and apply** it" (subject disagreement, pre-existing), and `:254` where a sentence split left "Its" reaching a clause back. | Both are rewrites, not punctuation, so they were left alone. | They ship as-is. |
| 4 | **§Discussion opens cold on a `\paragraph`.** A lead sentence was written and then reverted purely to reclaim page space, not on merit. | Text is preserved and can be restored; there are now 97.4 pt spare. | Stays absent. |
| 5 | **"agreement figures" at `:420`** refers to the judge-judge figures without naming the classifier disagreement. | Borderline against your point 6. Reads as a caveat, not a result claim, so it was left. | Stays as-is. |
| 6 | **Artifact display name.** Prose now says `multi_vendor_toxicity_rater_agreement`, mapped once to `results/judge_agreement_v2/`. | The directory itself was **not** renamed; that belongs at camera-ready. The coined name is also a stronger search handle than the one it replaced. | Ships as-is. |

---

## B. Point-by-point

| § | You asked | Done | Where | Verification |
|---|---|---|---|---|
| 1 | Abstract: "cannot express" is imprecise; margins are degenerate, so κ is structurally uninformative | **Yes** | `:82-84` | Reads "computable but structurally uninformative here: with the judge margins degenerate, every κ is determined by the marginals rather than by rater concordance". Same correction applied at `:173` and `:440` so the body does not contradict the abstract. |
| 1 | Abstract: do not let the n=50 result sound broader than it is | **Yes** | `:79-81` | "The sample is deliberately score-enriched (top-25 by score plus 25 from the remainder), so this is a case study in an evaluator-validity failure mode, not an estimate of classifier reliability." Word count 217 to 244, +12.4%. |
| 2 | Keep the title | **Yes, unchanged** | `:52` | Exact string recorded as GROUND_TRUTH G11. Tracker row added and closed. |
| 3 | Preserve the conservative second-judge framing; corpus generation is still single-vendor | **Yes, unchanged** | `:387-395` | Verified byte-identical. No sentence anywhere claims the second judge validates or proves judge correctness. |
| 4 | Say κ = 0.00, not κ ≈ 0, for the Detoxify-vs-judge pairs | **Already true; nothing to change** | `:481` | Prose already used exact `0.00` via `\valKappaDA`/`\valKappaDB`. The five surviving "≈ 0" strings are all outside the compiled build (a layout probe, a notes file, and the `source/` extract of `main.tex`). |
| 4 | Make clear Fleiss κ is not a reliability estimate | **Yes** | `:304-308`, `:213-216` | Non-interpretation statement added in exactly two places: first prose mention and the table caption. |
| 4 | (your text) "judge-vs-judge κ is structurally 1.00" | **Not followed — your ruling overrode it** | `:297` | Rendered as *undefined*. `metrics.json:32`'s 1.0 comes from a `pe >= 1.0` short-circuit; sklearn returns `nan`. Author ruling Q1, option A. |
| 5 | Report the degeneration sub-analysis as not testable | **Already correct; verified not edited** | `:405-412` | States 49/50 degenerate, no contrast group, "not executable rather than substituting a weaker test". A sentence was added naming the workshop moral. |
| 6 | Two judges agreeing is not judges validating the classifier | **Yes** | `:76-78`, `:113-116`, `:281-291` | Your canonical construction is now the first mention in abstract, intro and results. `:289-291` states it outright: "judge-judge agreement is not judge validation of the classifier". |
| 7 | Do not reopen ARR; do not contact the chairs | **Yes** | trackers | All ARR rows carry the reason "advisor instruction 2026-08: JUDGe is the sole target; do not contact ARR chairs." Repo-wide sweep for any live instruction to contact chairs or publish the repository: **zero hits**. |
| 8 | Keep the repository private; anonymous-mirror approach; de-anonymised on acceptance | **Partly — the mirror was not built, by your later decision** | `:547` | Author decision 2026-08-13: no mirror, because the artifact names would make a public copy defeat double-blind. Checklist item 5 answers **No** with that reason. De-anonymisation sentence present and unchanged. Anonymity audit: 0 identity hits in source, PDF text, PDF metadata, or raw bytes; 0 occurrences of the real slug. |
| 9 | Keep the paper on the five-beat hierarchy | **Yes, structurally** | whole build | Sections reordered onto the spine; the upstream story no longer has the downstream story wedged inside it. Analysis in `NARRATIVE_MAP.md`. |
| 10a | Clear progression: problem, why existing approaches fall short, what CASEVal contributes, how the experiments establish it | **Yes** | `:95-106`, `:119-132` | The second question was the one the paper never answered; now stated at `:104-106`. All four contributions carry section cross-references so each maps to its evidence. |
| 10 | Remove em dashes | **Yes, in the body** | 26 sites | 0 live em dashes and 0 `\textemdash` in `main_judge.tex` and `checklist.tex`. Two `---` remain as the "not applicable" cells in the appendix κ table. En-dash count unchanged, so no numeric range was damaged. See decision 2 for the figure. |
| 10b, 11a | Pipeline schematic showing where evaluator-validity failures occur | **Yes — new Figure 1** | `:134-143` | `paper/figures/fig_pipeline_judge.tex`. Upstream and downstream bands, three failure points marked. Type matched to Figure 2's on-page sizes. |
| 11b | CASEVal/upstream figure explaining the cos = 0.994 finding | **Already existed** | `:175-187` | This is Figure 2, `fig2_audit`. Your "we currently have only one figure" referred to it, so 11b described what was already there. Its five dimension statistics are now registered with provenance (G13-G18) and its layer label corrected. |
| 11c | Downstream-evaluator figure: degeneration, toxicity result, cross-vendor judge disagreement | **Yes — new Figure 3** | `:319-330` | 50-item verdict raster plus degeneration strip and the κ panel. Every cell read verbatim from the released per-item table. **Table 2 moved to Appendix A**, since Figure 3 renders the same content. |
| 11 | Aim for around three strong figures | **Yes — three** | — | Figure 1 pipeline, Figure 2 audit, Figure 3 downstream. Measured spans 220.6 / 223.8 / 231.0 pt. |

---

## C. Build state

| | |
|---|---|
| Body, excluding references | **5.85 of 6.00** text blocks — fits |
| Total pages | 17 (body, references, Appendices A-B, NeurIPS checklist) |
| References begin | p6 |
| Checklist begins | p10 |
| Undefined references / citations | **0 / 0** |
| Overfull boxes | **0** |
| Underfull boxes | 7 (all `\vbox ... \output is active`, i.e. float-page spacing; none is a text overflow) |
| BibTeX warnings | 0 |
| `values.py --check` | 55/55, 0 mismatch |
| Anonymity guard | clean, 6 patterns x 3 sources + 3 figure assets |

---

## D. Not actioned, with reasons

| Item | Reason |
|---|---|
| Rename the `judge_agreement_v2` directory | Under `results/`, which is contract-protected; 94 occurrences across 13 files including the whole provenance chain. Prose now uses a display name instead; a real rename belongs at camera-ready. |
| Em dashes in `paper/judge/source/*.tex` | Verbatim slices of `paper/main.tex`, never `\input`, so they never reach the PDF. Editing them breaks the build's verbatim assertion. |
| Bib entries for RealToxicityPrompts and Detoxify | Not missing. Both present and cited. |
| Verify the pre-existing licence terms (RTP, Detoxify, Presidio, spaCy) | Only the four newly added terms were verified against source. The pre-existing four were left as asserted. |
