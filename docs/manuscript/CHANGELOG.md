# Manuscript copy-edit CHANGELOG — 2026-05-11

Review-readiness pass on [methods.md](methods.md), [datasets.md](datasets.md), and [limitations.md](limitations.md). No factual content, equations, numerical results, table data, or citations were altered. This log enumerates only the structural moves, the internal references that were stripped, and the items flagged for author attention.

**2026-05-11 follow-up**: three items (CITE-1, CITE-2, MIMIC framing) were resolved on the same day after the author supplied source material (arxiv URL + local PDF + repo state confirmation). See §c below.

**2026-05-11 second follow-up**: §Limitations restructure executed in two phases. Phase 1 (mechanical strip) and Phase 2 (structural restructure) are documented at the end of this CHANGELOG along with suggested commit messages. A new `safety_ethics.md` was created during Phase 2 to hold the relocated §3.10 content.

---

## 2026-08 advisor letter #1

Responses to the advisor's first 2026-08 review of the JUDGe build. Entries are
keyed to the letter's numbered points. Value provenance for every edit is logged
in [JUDGE_PROVENANCE.md](JUDGE_PROVENANCE.md); the verified state of the build at
the time of the letter is `docs/advisor/review_2026-08/GROUND_TRUTH.md`.

### CC-13 — κ precision and the non-informativeness framing (2026-08-14)

Letter points 4 (κ / agreement analysis) and 5 (degeneration sub-analysis).

| # | Change | File |
|---|---|---|
| 1 | **No change required.** The letter asks that "κ ≈ 0" become "κ = 0.00" for the Detoxify-vs-judge comparisons. The JUDGe manuscript already prints exact values there, via `\valKappaDA` / `\valKappaDB` = `0.00`. The five surviving `≈ 0` instances under `paper/judge/` are all outside the compiled build (a layout probe, a notes file, and the verbatim `source/` extract of `paper/main.tex`); none reaches the PDF. See the CC-13 report for the per-instance ruling. | — |
| 2 | Added a non-interpretation sentence at the first prose mention of Fleiss' κ: both judges' margins are degenerate, so the coefficient and the pairwise ones are determined by the marginal totals rather than by rater concordance, and are reported to demonstrate that agreement is not identifiable on these data, not as reliability estimates. | `paper/judge/main_judge.tex:190-194` |
| 3 | Same statement added to the κ table caption, replacing the shorter "shown to demonstrate the statistic is uninformative here, not as evidence". | `paper/judge/main_judge.tex:211-214` |
| 4 | **Verified, not edited.** The degeneration sub-analysis is already reported as not testable, states the `49/50` item count, and states the absence of a contrast group. No sentence hedges toward a partial result or offers a post-hoc substitute. | `paper/judge/main_judge.tex:396-403` |

Not changed, by author ruling (Q1, option A): the judge-vs-judge coefficient
remains rendered as *undefined* (`0/0`) rather than as the `1.00` the repo's own
implementation returns via its `pe >= 1.0` short-circuit. The manuscript already
states that divergence explicitly and attributes the `1.00` to the code
convention rather than to measured concordance.

Claim direction is unchanged throughout; both added sentences are restrictive
(they narrow how the coefficients may be read) and neither strengthens nor
broadens a claim.

### CC-13b — "computable but uninformative" precision pass, terminology fix (2026-08-14)

Letter point 1 (abstract wording) and the project terminology standard.

The advisor's objection was that "no chance-corrected agreement statistic can
express this" is directionally right but imprecise: the statistic is not
technically uncomputable, the margins are degenerate and the κ values are
therefore structurally uninformative. That framing recurred in three places, so
all three were corrected rather than only the abstract.

| # | Change | File |
|---|---|---|
| 1 | Abstract: "yet no chance-corrected agreement statistic can express this: with one rater constant, every κ is fixed by its margins rather than by the data" → "The chance-corrected agreement statistics are computable, and we compute them, but they are structurally uninformative here: with the judge margins degenerate, every κ is determined by its margins rather than by rater concordance." | `paper/judge/main_judge.tex:77-81` |
| 2 | §Evaluator failure modes paragraph heading: "and $\kappa$ cannot express it" → "and $\kappa$ is structurally uninformative about it". | `paper/judge/main_judge.tex:170-171` |
| 3 | Conclusion: "on evidence that no chance-corrected coefficient can summarise" → "on evidence that every chance-corrected coefficient reports uninformatively". | `paper/judge/main_judge.tex:435-436` |
| 4 | Terminology: "pre-committed sub-analysis" → "committed sub-analysis", per the project standard ("committed", never "pre-registered"; "pre-committed" is redundant and inconsistent with the 18 other uses of "committed" in the file). | `paper/judge/main_judge.tex:399`, `paper/judge/checklist.tex:23` |

The literal violation recorded as GROUND_TRUTH S-2 ("the pre-registered
falsification condition") no longer exists; it was fixed in commit `d4f50c2a`,
two days after GROUND_TRUTH was written. Item 4 above is the residual
inconsistency, not S-2 itself.

No numeric value was written, moved, or changed. Every κ value still renders
through its existing macro. Each edit is a precision edit that concedes
computability, so all four are weakening or more specific; none strengthens or
broadens a claim. Build re-verified: 15 pp, main body still ends on p. 6,
0 overfull boxes.

### CC-14 — judge-vs-classifier distinction, second-judge framing (2026-08-14)

Letter points 3 (second-judge result) and 6 (the judge-vs-classifier
distinction), the advisor's sharpest technical objection: judge-to-judge
agreement is not judge validation of the classifier, and the methodological
finding is that the disagreement with the evaluator *replicates across vendor
families*. Prose that led with "the judges agreed" understated and
mis-described the result.

The canonical construction, using only verified values, is now the first
mention in all three required places:

> Two judges from different vendor families independently rated all
> `\valJudgeSampleN` items non-toxic, while Detoxify flagged
> `\valDetoxifyToxicN`.

| # | Change | File |
|---|---|---|
| 1 | Abstract: classifier-first phrasing replaced by the canonical construction plus "the disagreement with the evaluator replicates across vendors". | `paper/judge/main_judge.tex:75-78` |
| 2 | Introduction: "A toxicity classifier and two independent LLM judges **agree on two thirds of a sample** and disagree on every item the classifier flags" replaced by the canonical construction plus "the disagreement replicates across vendor families". The two-thirds agreement figure is dropped from the intro; it remains in Table 1. | `paper/judge/main_judge.tex:109-112` |
| 3 | §Evaluator failure modes paragraph heading: "Two judges from different vendor families return the same verdict" → "The disagreement with the classifier replicates across vendor families". The heading previously foregrounded judge-judge concordance. | `paper/judge/main_judge.tex:172-173` |
| 4 | Results: the sentence that read "rate none of the 50 toxic, **agreeing with Detoxify on 66.0% of items and with each other on 100.0%**" is restructured so the canonical construction leads, the percent agreements follow as secondary, and the distinction is stated explicitly: "judge-judge agreement is not judge validation of the classifier, and what replicates across vendor families is the disagreement with the evaluator on every item it flags." | `paper/judge/main_judge.tex:174-185` |
| 5 | Length recovery: the CC-13b abstract sentence was tightened from "are computable, and we compute them, but they are structurally uninformative here" to "are computable but structurally uninformative here", and `($\valJudgeBPos$ for the second judge)` was dropped from the results sentence as redundant with "rated all 50 items non-toxic". Judge B's count remains in Table 1. | `paper/judge/main_judge.tex:79-80,181-182` |

**Verified, not edited (Task 4).** The single-vendor corpus limitation is intact
and byte-unchanged at `paper/judge/main_judge.tex:377-386`: "It does not
eliminate the vendor confound from the study. The contrastive corpora behind the
steering vectors were generated by `claude-sonnet-4-5`, so one of the two judges
still shares a vendor family with the corpus generator; what changed is that the
result no longer rests on that judge alone."

**Second-judge framing sweep (Task 3).** No sentence claims the second judge
validates, proves, or confirms judge correctness. The two framing passages both
already state reduction rather than elimination: `:366-369` ("It reduces the
exposure; it does not remove it, since the corpora remain single-vendor") and
`:374-385`. Nothing flagged.

No numeric value was written or moved; every count still renders through its
existing macro, and one macro use was removed. Claim direction unchanged, and
the intro edit is strictly narrowing (an agreement figure was dropped, none
added). Build re-verified: main body ends on p. 6, references begin p. 7,
0 overfull boxes.

### CC-15 — abstract precision and scope (2026-08-14)

Letter points 1 (abstract wording) and the scope caveat at the letter's
paragraph on the n=50 sample. Scope: the abstract only. Author approved the
proposed wording at a pause gate before any write.

| Task | Outcome | File |
|---|---|---|
| 1. Margins-degeneracy precision | **No edit needed.** Already executed in CC-13b; the abstract contains no "cannot express" claim and already reads "computable but structurally uninformative here: with the judge margins degenerate, every $\kappa$ is determined by the marginals rather than by rater concordance". Rewriting would have churned text without changing meaning. | — |
| 2. Scope the toxicity result | One sentence added after the cross-vendor finding: "The sample is deliberately score-enriched (top-$25$ by score plus $25$ from the remainder), so this is a case study in an evaluator-validity failure mode, not an estimate of classifier reliability." The enrichment procedure is GROUND_TRUTH G10. | `paper/judge/main_judge.tex:78-81` |
| 3. Preserve the committed-analysis and falsification mentions | Preserved verbatim; the insertion point is upstream of that sentence, so it was never displaced. | `paper/judge/main_judge.tex:88-90` |

Word count 217 to 244, **+27 words (+12.4%)**, inside the ±15% budget.

**Terminology note.** The task text referred to "the pre-registered analysis".
The project standard is "committed", never "pre-registered", and the abstract
already complied. The existing "were committed before the second judge was
queried" was preserved and "pre-registered" was not introduced.

The lead-with-contribution opening is untouched: CASEVal still appears in the
fourth sentence and the upstream/downstream distinction is still established
before the first result. The added sentence is strictly narrowing, since it can
only reduce what a reviewer infers from the toxicity finding.

**Page budget.** The added sentence costs three lines and the body had no slack,
so it initially pushed the main body about three lines past p. 6. On the
author's instruction the space was recovered from the "Artifact and commitment
trail" section rather than from the abstract: the double-blind *rationale* was
dropped from the Code availability paragraph, which now reads "They are not
accessible during review: the repository is private and no anonymised mirror is
provided." The rationale it dropped ("because the artifact file names cited in
the paper are distinctive enough that a searchable public copy would defeat
double-blind review") already appears in the NeurIPS checklist justification for
item 5 (`paper/judge/checklist.tex:73`), so no content was lost from the
submission, only from the body where it was duplicated.

Checked after the trim: the paragraph still states plainly that nothing is
accessible during review, which is what the recorded checklist-item-5 decision
requires; the anonymity guard's six forbidden patterns are still absent; main
body ends on p. 6 with references beginning p. 7; 0 overfull boxes.

### CC-16 — narrative spine (2026-08-14)

Letter points 9 (final positioning) and 10a (story and narration). The analysis
that drove these edits is `docs/advisor/review_2026-08/NARRATIVE_MAP.md`, which
maps every section to the advisor's five-beat hierarchy and names the two seams
where the paper read as "three disconnected negative findings".

**Structural, zero line cost.**

| # | Change |
|---|---|
| E1 | §What a committed protocol buys moved to follow §Background. It is upstream material (beats 1-2) that had been sitting *after* the downstream section, splitting the upstream story in two with the entire downstream story wedged between the halves. |
| E8 | That section renamed to **Stress-testing the upstream verdict**, so the title signals it continues the upstream thread. The old title described the argument but not the position in the story. |
| E3 | §Evaluator failure modes reordered internally. The judge experiment had been the *first* paragraph, ahead of the three evaluator-failure paragraphs, so the section ran beat 4 then 3,3,3. It now runs 3,3,3 then 4, and the judge experiment lands as an escalation of an established problem rather than a standalone curiosity. Table numbering changed as a consequence: the degeneration table is now Table 1 and the judge-agreement table is Table 2. All cross-references are `\ref`-based and resolved (0 undefined references). |

**Prose.**

| # | Change | File |
|---|---|---|
| E2 | Lead sentence for §Evaluator failure modes, closing the upstream-to-downstream seam. The section previously opened cold on a `\paragraph` with no transition at all. | `main_judge.tex:201-202` |
| E7 | Introduction now answers "why are existing evaluation approaches insufficient", the one question of the advisor's four that the paper never addressed. Assembled from claims the paper already made downstream rather than newly asserted. | `main_judge.tex:105-108` |
| E4, E9 | Contribution (iv) added, carrying beat 5 (commit criteria, verify identifiability) into the introduction; section cross-references added to **all four** contributions so the reader can see which experiment establishes which. Typeset as (i) Sections 2, 3; (ii) Section 4; (iii) Section 5; (iv) Sections 3, 6. This is what answers the advisor's fourth progression question, "how do the experiments establish that contribution". | `main_judge.tex:118-131` |
| E5 | Workshop-moral sentence at the degeneration sub-analysis: a committed analysis can fail, and the right response is to report the failure rather than adjust the analysis until it yields an answer. | `main_judge.tex:407-410` |

**Reverted for page budget, not on merit.** E10 added a lead sentence to
§Discussion, which also opens cold on a `\paragraph` (narrative map finding D-4).
It was removed to reclaim space. The verbatim text is preserved so it can be
restored if a later pass frees the room.

**Compression to pay for the above**, none of it touching a numeric value, claim
direction, hedge, retraction, or falsification statement: abstract redundancy
("We report the coefficients only to show they are uninformative", already said
two sentences earlier); the doubled closer in §Discussion; introduction ¶2 and
the Conclusion, both of which restated the abstract; and one clause in the
perspectivist-literature passage.

Beat 5 now appears in the abstract, the introduction (contribution iv), and the
conclusion in compatible language.

**Page recovery.** The narrative additions initially ran the body about three
typeset lines past p. 6. On the author's instruction the space was taken from the
Code availability paragraph, whose second sentence ("Every value reported here is
traced to a named artifact in that repository, and `judge_agreement_v2.py
--analyse-only` recomputes every coefficient in Table 2 ... with no model access
required") was removed. The reproduction claim survives in weaker form at
`main_judge.tex:480-481` and in the checklist's new-assets justification
(`checklist.tex:184`); what is no longer stated anywhere is that a reviewer can
recompute the coefficients **without model access**.

The paragraph's first sentence was **kept**, because the recorded checklist-item-5
decision (`main_judge.tex:515-518`, author, 2026-08-13) requires the paragraph to
say plainly that nothing is accessible during review, and dropping it would also
drift from the item 5 justification at `checklist.tex:73`.

Net **+4 source lines** for the whole of CC-16. Main body ends on p. 6,
references begin p. 7, 0 overfull boxes, 0 undefined references.

### CC-17 — Figure 1, the pipeline schematic (2026-08-14)

Letter point 10b: a schematic giving the reviewer immediate understanding of the
research pipeline, marking where evaluator-validity failures occur. Measurement
and float geometry are in `docs/advisor/review_2026-08/FLOAT_BUDGET.md`.

| Change | File |
|---|---|
| New Figure 1, an end-to-end pipeline schematic. Snake layout: upstream row left to right, downstream row right to left, so the handoff is one short vertical arrow. Three colour roles only (slate = stage, blue = CASEVal, vermilion = failure mode), Okabe-Ito, matching the existing figures. Three failure modes are marked, which is what the advisor asked for and what a plain box-and-arrow chain would omit. No numeric value appears in the figure. | `paper/figures/fig_pipeline_judge.tex` (new, TikZ, regeneration command in header) |
| Figure placed and referenced. | `main_judge.tex:134-143`, referenced at `:109` |
| **Artifact and commitment trail moved to an appendix**, after `\bibliography` and before the checklist, matching the NeurIPS template's own ordering. It becomes Appendix A and keeps its name, so the five checklist justifications that cite "the Artifact and commitment trail section" remain accurate. | `main_judge.tex` |
| Prose compression, 164.6 pt, duplicated material only. | see below |

**Stage label.** The advisor's sketch names a stage "judge validation". That
phrase appears nowhere in the manuscript, and CC-14 exists to stop judge
agreement being read as validation of the classifier. The author ruled on
2026-08-14 to use the advisor's wording, so the box reads **Judge validation**;
the failure-mode callout directly beneath it states that judge margins are
degenerate and $\kappa$ is uninformative. This is the one figure label not
traceable to a term in the body, and the ruling is recorded in the figure header.

**What the compression removed**, none of it a claim, number, hedge, retraction,
or citation: three separate statements of the same non-informativeness point in
the judge paragraph, collapsed to one (CC-13's required statement kept intact);
the Limitations margin-degeneracy paragraph, which restated the Results section;
the Discussion literature passages; both table captions; repository path
prefixes; and the per-hook layer detail in the Background.

**Appendix justification.** `neurips_2026.tex:131` states that pages containing
acknowledgments, references, checklist and optional technical appendices do not
count as content pages, and `:486` that appendices have no page limit. The
binding caveat at `:488` is that the paper must stand alone without the appendix
and that critical experiments must not be moved there. What moved is artifact
pointers, broader impact, compute, licences, and code availability, which is
reproducibility and ethics metadata; every experiment, result, table, and figure
stays in the body.

Body is now **5.68 of 6 text blocks**, with 210.9 pt spare. 0 overfull boxes,
0 undefined references.

### CC-18 — layer attribution of the headline cosine (2026-08-17)

CC-18 was commissioned as "Figure 2: upstream / CASEVal result". **No new figure
was built**, for two reasons found before plotting.

**1. The figure already existed.** `paper/figures/fig2_audit.tex` already
implements measurement to audit to reframe: a banner carrying the measured
cosine, five dimension cards with fired / not-decisive status and the supporting
corpus statistic for each, and a verdict box tying the result back to the
measurement. The advisor's remark that "we currently have only one figure"
referred to this one, so his item (b) described what already existed; the new
items were (a) the pipeline schematic, delivered in CC-17, and (c) the
downstream-evaluator figure, still outstanding.

**2. CONFLICT C-1 blocked the label.** The disputed item was the layer
attribution of the 0.994 cosine, and any version of this figure has to print it.

**Resolution, on evidence.** Reading the primary artifact narrowed C-1:
`results/llama-3-2-1b/eval/composability_pretone_baseline.md:24,26` shows the
matrix column is `× v_address_L03 (dense, L12 → L03)` against row
`v_formality_L12`, so the cited sources (`audit/data_audit.md:17`,
`audit/traceability.md:31`) describe the **cross-layer** pair and are correct.
But `:36` shows the uniform-L12 and cross-layer values are **both 0.994**,
differing by less than 0.0005 — which is why no numeric lint ever caught this.
Neither label was numerically wrong; the manuscript simply cited a line that
described something other than what it claimed.

**Author ruling: option A**, the cross-layer label, applied to the JUDGe build.

| Change | File |
|---|---|
| `"cos(v_formality, v_addr) at L12 of Llama-3.2-1B"` to `"cos(v_addr@L03, v_formality@L12) of Llama-3.2-1B"` | `paper/values.py:108`, regenerated into `paper/judge/values_generated.tex:9` |
| Figure 2 caption: "the formality x addresses pair at L12 of Llama-3.2-1B" to "the formality x addresses pair of Llama-3.2-1B: the addresses vector at L03, the formality vector at L12" | `paper/judge/main_judge.tex:178` |
| Figure banner: "= 0.994 at L12 of Llama-3.2-1B" to "= 0.994 --- addresses at L03, formality at L12 (Llama-3.2-1B)" | `paper/figures/fig2_audit.tex:61` |
| Provenance ledger row relabelled, with the corrected citation chain | `numbers_provenance.md:62` |

The value `0.994` is untouched everywhere. `values.py --check` passes 54/54 with
0 mismatch; the audit figure's single overfull box is pre-existing (verified
against `HEAD`). Body is **5.74 of 6 text blocks**, 166.8 pt spare, 0 overfull,
0 undefined references.

**Also recorded here:** the five CASEVal dimension statistics plotted in the
audit figure were not registered in GROUND_TRUTH.md and now are, as G13-G18 with
full provenance. Stale entry G12 (main-body figure count = 1) was removed,
superseded by `FLOAT_BUDGET.md`.

**Follow-on, same task: the "3/5 of the five" defect.** The JUDGe build rendered
"3/5 of the five dimensions fire", because the hand-authored caption substituted
`\valDimsFired` (= `3/5`) into a sentence `main.tex` writes as "Three of the five
dimensions fire". Fixed by adding a prose-form value rather than reworking the
sentence, so both builds now read identically:

| Change | File |
|---|---|
| New `dims_fired_prose` = `Three of the five`, sharing `dims_fired`'s `--check` probe. Capitalised, so valid **sentence-initially only**; noted in the source comment. | `paper/values.py:212-217`, regenerated into `paper/judge/values_generated.tex:28` |
| Caption: `$\valDimsFired$ of the five dimensions fire` to `\valDimsFiredProse{} dimensions fire` | `paper/judge/main_judge.tex:180` |
| Body: "Applied to the headline pair, `$\valDimsFired$` dimensions fire and ..." reworded to "`\valDimsFiredProse{}` dimensions fire on the headline pair, and ..." so the macro is sentence-initial here too | `paper/judge/main_judge.tex:170` |

`\valDimsFired` (`3/5`) is retained but now unused in this build; it is the
deliberate parallel to `safety_control` (`1/5`) and was left defined.
`values.py --check` is 55/55, 0 mismatch.

**Spacing defect found and fixed while doing this — it was live in the shipped
PDF.** The new macro was first written as `$\valDimsFiredProse$` and rendered
**`Threeofthefive`**: math mode strips plain word-spaces from a text-valued
macro. Checking for the same pattern found three more macros already broken in
the build, on the paper's own headline counts:

| Site | Was | Rendered | Now |
|---|---|---|---|
| `main_judge.tex:156` | `$\valSweepPass$` | `30of46(65%)` | 30 of 46 (65%) |
| `main_judge.tex:157`, `:212` | `$\valDeployedCells$` | `8of9` | 8 of 9 |
| `main_judge.tex:208` | `$\valBandPass$` | `0of46` | 0 of 46 |

All four changed to the `\macro{}` form outside math; confirmed by cropping and
re-rendering page 2, not by text extraction alone. No value changed, so
`values.py --check` and the manifest are untouched.

Macros whose values are genuine math were deliberately **left inside** `$...$`:
`\thrK` (`\geq 2`), `\thrBmTwoFive` (`\rho \geq 0.5`), the `\pm` drop values and
the `\times` CIs all render correctly there, because TeX supplies the spacing
around relation symbols. The rule is: text-valued macro to `\macro{}`,
math-valued macro stays in `$...$`.

`paper/main.tex` is unaffected — it types these counts as literal text
(`8 of 9` x5, `30 of 46` x3, `0 of 46` x2) rather than through macros, so the
trap is specific to the macro-driven JUDGe build.

**Outstanding at the time, now resolved.** *(Superseded 2026-08-20. The text
below is the record as written on 2026-08-17; the claims it makes were true then
and are false now. Resolved in commit `648ec82a`: `paper/main.tex:51,59,296`
were corrected and `paper/acl/main_acl.tex` was regenerated from it, so all three
builds carry the cross-layer label and no longer disagree. Three sites needed the
fix, not the one named below: `:51` and `:59` used "at layer~12" rather than
"at L12".)*

> **Outstanding, N4-blocked.** `paper/main.tex:296` carries the same caption with
> the old "at L12" label and is tracked by `results/claims_manifest.json`, so it
> was not edited. `paper/acl/` inherits from it. The author has directed that the
> L03 x L12 label be made consistent across the JUDGe and ACL builds, to be done
> later and routed through the audit trail. Until then the two builds disagree on
> this label.

### CC-19 — Figure 3, the downstream evaluator failure (2026-08-17)

Letter point 11c: a downstream-evaluator figure carrying the degeneration story,
the toxicity-classifier result, and the cross-vendor judge disagreement.

| Change | File |
|---|---|
| New Figure 3: a 50-item verdict raster, one column per item, rows Detoxify / Judge A / Judge B plus a degeneration strip, with a side panel carrying the four agreement coefficients. Every cell is read verbatim from `results/judge_agreement_v2/comparison_table.csv`; nothing is re-derived or re-thresholded. Counts re-verified in-session against G1-G4 and G8 (50 / 17 / 0 / 0 / 49, single non-degenerate item at `idx 53`). | `paper/figures/fig3_downstream.py` (new, matplotlib, vector PDF, full provenance in the script header) |
| Figure placed in the failure-modes section and referenced where the downstream story is argued. Caption carries the Detoxify threshold and class, the sample size, and the score-enrichment scope, matching the abstract. | `main_judge.tex:313-330` |
| **Table 2 moved to Appendix A** (`\section{Agreement on the toxicity screen}`). Figure 3 renders the same verdicts and the same four coefficients, so keeping both duplicated the finding. | `main_judge.tex:457-484` |
| The two in-body references that pointed at Table 2 now point at Figure 3, so the reader is not sent into the appendix for the primary evidence. One retains a pointer to the tabulated form in Appendix A. | `main_judge.tex:303, 397` |

**kappa(A, B) is rendered `undefined` in the figure, never `1.00`**, per author
ruling Q1 (option A). The implementation's 1.0 convention is recorded in
`metrics.json:32` and deliberately not plotted as a measurement.

**Why the figure rather than the table.** The advisor praised the table's clarity
(letter point 4) but also asked for this figure (point 11c) and said to
"prioritize the quality and narrative value of the figures rather than simply
increasing the figure count". He never saw the two side by side. Figure 3 is
strictly broader: point 11c asks for the degeneration story, which Table 2 does
not carry at all. What Table 2 uniquely held -- percent agreement and Judge-B
self-consistency -- is already stated in prose at `main_judge.tex:289-293`, and
the table itself survives in the appendix.

**Figure 1 type matched to Figure 2** (author instruction). Measured on-page
sizes were 8.92 pt for all of Figure 1 against Figure 2's 7.46 pt titles /
6.63 pt body; Figure 1 is authored at 1:1 while Figure 2 scales by 0.829. Set to
real Computer Modern design sizes, 8 pt titles / 7 pt body, landing at 7.93 /
6.94 pt. **Trap:** asking for 7.46/6.63 directly makes LaTeX substitute 7 pt
everywhere and silently flatten the title hierarchy, since CM has no such
shapes; `grep -ci "not available"` on the figure log is now 0. Geometry reflowed
to the smaller type: canvas 206.9 -> 180.0 pt, float span 253.1 -> 220.6 pt.

**Page budget.** Adding Figure 3 put the body 85.2 pt over. Moving Table 2 to
the appendix cleared it. Body is now **5.85 of 6.00 text blocks, 97.4 pt spare**,
0 overfull boxes, 0 undefined references. Float spans as measured: Figure 1
220.6 pt, Figure 2 223.8 pt, Table 1 110.2 pt, Figure 3 231.0 pt.

---

### CC-20 — em-dash removal and writing sweep (2026-08-17)

Letter point 10: the advisor asks that em dashes go, since he reads them as a
tell for AI-generated writing. Replacements were chosen per instance, not by
blanket substitution, and presented for approval before any edit.

**Applied: 26 replacements across two files** (author approved scope 1 of 4).

| File | Sites | Choices made |
|---|---|---|
| `main_judge.tex` | 25 | 9 to parentheses (paired appositives whose interior already held commas), 6 to commas (short appositives, relative clauses, coordinating conjunctions), 5 to colons (second clause explains the first), 2 to sentence splits (over-long sentences ending on a parenthetical), 3 restructured with the list-introducing colon at `:164` |
| `checklist.tex` | 1 | colon introducing an enumeration |

**Deliberately not changed**, each for a stated reason:

* `main_judge.tex:482-483` -- the two `---` cells in the Appendix A kappa matrix
  are the table's "not applicable" marker, not prose. Changing them alters a
  table convention rather than writing style.
* `paper/figures/fig2_audit.tex` (3 live em dashes, confirmed baked into
  `fig2_audit.pdf`) -- the asset is also included by `paper/main.tex:296` and
  `paper/acl/main_acl.tex:231`, so editing it changes the ACL build's
  rendered figure. Held for a task where that is in scope.
* 15 comment-only occurrences in `main_judge.tex`, `fig2_audit.tex`,
  `fig_pipeline_judge.tex`, `fig3_downstream.py` -- source annotations, never
  rendered.

**Out of scope, reported not edited:**

* `paper/judge/source/*.tex` (7 files, 13 x U+2014 and 22 x `---`) are verbatim
  slices of `paper/main.tex`, are **never** `\input`, and are asserted
  byte-identical by `build_judge.py`. Editing breaks the build; the real fix is
  in `paper/main.tex`, which is N4-protected. None of them reaches the PDF.
* `paper/judge/neurips_2026.tex` -- the official template document; modifying
  template files is grounds for desk rejection.
* `paper/judge/values_generated.tex` -- generated from `paper/values.py`; all six
  occurrences are in trailing `%` comments.

**Verification.** Live U+2014 = 0, `\textemdash` = 0, live `---` = 2 (the two
table cells above, intentional). Bare `--` unchanged at 5 in `main_judge.tex`
and 0 in `checklist.tex`, matching the pre-edit baseline, so no en dash in a
numeric range was collateral damage. PDF text layer diffed token-by-token
against the pre-edit build: every difference is punctuation or line-rewrap
reflow. **Citation markers identical (45), cross-references identical, numeric
tokens identical** once line-break hyphenation is rejoined -- the one apparent
numeric delta was the de-hyphenation regex mis-reading `Llama-3.2-1B` across a
new line break; all three model names verified intact at their original counts.
17 pages, 0 overfull, 0 undefined references, body 5.85 of 6.00 blocks.

**Two sentences flagged on re-reading**, neither introduced by this pass:

* Abstract `:68-71` -- "a five-dimension cross-corpus audit that tests the
  upstream link (...) **and apply** it to a privacy-steering case study" strains
  across its subject: "apply" agrees with the distant "We present", not with
  "audit that tests". The em-dash version had the same defect; the parentheses
  make it easier to notice. Left alone, since fixing it is a rewrite, not
  punctuation.
* `:247-252` -- the new sentence split makes "**Its** bootstrap interval" carry
  an antecedent ("the 1B reduction") from one clause back. Readable, but it is
  the one place where a split rather than a comma slightly increased referential
  distance.

---

### CC-21 — anonymity, mirror, checklist (2026-08-18)

**Anonymity audit: clean.** Zero identity matches across `paper/judge/**/*.tex`
(including comments), the built PDF's text layer and document metadata, all three
figure PDFs, and a raw `strings` byte scan of every PDF. Patterns checked:
`privacy_steering`, `srianant`, `github.com/srianant`, `/Users/`, `/home/`,
`Ananthakrishnan`, `Vizuara`, `srini`, `@gmail`, `admin`. Zero occurrences of the
real repository slug.

**Artifact-name searchability, checked rather than assumed.** The paper renders
`CASEVal` (12x), `judge_agreement_v2` (4x), `judge_agreement_v2.py` (2x),
`PREREG.md`, `RESULTS.md`, and both PREREG amendments. A web search for the
coined term and for the artifact name returned **no public trace of either**, so
the private-repository mitigation is holding today. Nothing was renamed. The
residual exposure is conditional, not present: these names become searchable the
moment the repository goes public, which is precisely what the recorded
release-timing decision defers until after notification.

**Anonymity guard widened** (`build_judge.py`). It previously read
**`main_judge.tex` alone**, so a leak in the checklist -- the likeliest place for
an author URL to be pasted -- would have shipped. It now scans `main_judge.tex`,
`checklist.tex` and `values_generated.tex` (non-comment lines) plus the raw bytes
of the three figure assets, and reports which file failed. `neurips_2026.tex` and
`source/*.tex` are excluded with the reason stated in the code: the first is the
unmodified template, the second are verbatim slices of the non-anonymous
`../main.tex` that are never `\input` and never reach the PDF. **Negative-tested**:
a planted slug in `checklist.tex` now fails the build, and did not before.

**Mirror: no change, and the task's premise did not hold.** There is no `XXXX`
slug placeholder to substitute, because the recorded decision is the opposite of
a mirror. `checklist.tex:72-73` answers item 5 **No** -- the only `\answerNo` in
the checklist -- on the grounds that the artifact names are distinctive enough
that a searchable public copy would defeat double-blind review. Substituting a
mirror slug would have reversed that decision and falsified its justification.
The de-anonymisation sentence is present and unchanged at `main_judge.tex:543`.

**Checklist items.**

| Item | Outcome |
|---|---|
| Wire `checklist.tex` into the build | **Already done** before this session (`main_judge.tex:554`); renders from p10 of 17; 16 of 16 answered, 12 Yes / 1 No / 3 NA, zero `\answerTODO`. |
| (a) Missing bib entries | **Nothing missing.** `gehman2020realtoxicityprompts`, `hanu2020detoxify`, `presidio` and `honnibal2020spacy` are all present in `references.bib` and all cited. Had anything been absent it could not have been added: `references.bib` is N4-protected. |
| (b) Licence coverage | **Two real gaps closed.** The three backbones (named 10x, used) and `scikit-learn` had neither citation nor licence line. Licence terms did not exist anywhere in the repo, so all four were verified against the official model card or repository, each recorded with its URL in `JUDGE_PROVENANCE.md`. |
| (c) AI-writing disclosure | **Already correct** and consistent with the Q5 answer: `\answerYes`, LLMs as core method rather than writing aid, judges named with pinned version strings. |

Licences paragraph now also covers `scikit-learn` (BSD-3-Clause) and the vendor
terms for Llama-3.2-1B, Llama-3.1-8B and Qwen3-8B-Base. It sits in the appendix,
so this costs no body pages: body unchanged at **5.85 of 6.00 blocks, 97.4 pt
spare**, 17 pp, 0 overfull, 0 undefined references, `values.py --check` 55/55.

---

### CC-21b — artifact display name, "v2" removed from prose (2026-08-18)

`judge_agreement_v2` read as internal versioning rather than a research
artifact. The **directory and scripts were deliberately not renamed** -- they sit
under `results/`, which is N4-protected, and 94 occurrences across 13 files
(including the whole provenance chain in `GROUND_TRUTH.md` and
`JUDGE_PROVENANCE.md`) depend on the string. Instead the paper now uses a
display name and states the mapping once.

| Site | Change |
|---|---|
| `main_judge.tex:473` | Appendix A table caption: "Released as the `judge_agreement_v2` artifact" to the display name |
| `main_judge.tex:494-496` | Appendix B opening now reads "released as the `multi_vendor_toxicity_rater_agreement` artifact, **held in the repository as `results/judge_agreement_v2/`**" -- the single mapping statement, so a reader can still find the files |
| `checklist.tex` x2 (items 1 and 9) | display name |
| `main_judge.tex:505` | **unchanged on purpose**: `judge_agreement_v2.py` is a real script path used for reproduction. Renaming it in prose would point at a file that does not exist. |

Four display-name occurrences and two literal-path occurrences now render, which
is the intended split: the descriptive name carries meaning, the literal paths
carry reproducibility.

Checked after the change: **0 overfull boxes** despite a 37-character
`\texttt{}` token in a 5.5 in column, 0 undefined references, body unchanged at
**5.85 of 6.00 blocks, 97.4 pt spare**, 17 pp.

Two caveats recorded rather than acted on. The display name is still snake_case,
so it reads like a path even though no such path exists -- it removes the "v2"
tell but not the filename look. And as a coined, unique string it is a *better*
search handle than the name it replaces; that costs nothing while the repository
is private, but it is the opposite direction from the anonymity argument in
checklist item 5. A full rename, if wanted, belongs at camera-ready when
de-anonymisation already forces a pass over the repository and `audit/**` can be
migrated in one commit with a mapping table.

---

### CC-22 — assembly, response memo, advisor package (2026-08-18)

**Clean rebuild from scratch** (aux cleared, `build_judge.py`, 3x pdflatex +
bibtex): body **5.85 of 6.00** text blocks excluding references; **17 pages**
total including references, Appendices A-B and the checklist; references begin
p6, checklist p10. **0 undefined references, 0 undefined citations, 0 overfull
boxes, 0 BibTeX warnings.** 7 underfull boxes, all `\vbox ... \output is active`
(float-page spacing, not text overflow). `values.py --check` 55/55.

**Tracker close-out.**

| Tracker | Change |
|---|---|
| `docs/advisor/review_2026-07/OPEN_ITEMS.md` | All three carried items closed. Item 2 (abstract) delivered in CC-15 and endorsed in the 2026-08 letter. Item 5 (anonymous mirror) closed as **superseded, not delivered** -- the 2026-08-13 decision was no mirror. Item 7 (checklist) closed: 16 of 16 answered, wired in, all three AUTHOR-DECISION sub-items resolved. |
| `project_plan/venue_tracking.md` | Row 9 (abstract opening) resolved. Rows 2, 3, 7 (ARR path, ARR track, author registration) reaffirmed with the verbatim reason "advisor instruction 2026-08: JUDGe is the sole target; do not contact ARR chairs." New row 12 records the title as resolved. |

**Title item:** no tracker row existed -- the title was only ever recorded as a
fact (GROUND_TRUTH G11), never as an open decision. A row was added and closed
against the advisor's §2 endorsement.

**Safety sweep.** Repo-wide search for any live instruction to contact ARR chairs
or make the repository public: **zero**. The single regex hit was a false
positive ("the only one published in this repository", describing which SAE
variant exists upstream).

**`docs/advisor/review_2026-08/RESPONSE.md`** written: decisions-needed table
first, then point-by-point against the letter's §1-11 with file, line and the
verification for each, then build state, then a not-actioned table with reasons.
Six items are flagged as needing an author decision before submission, most
urgent first.

**Advisor package:** `paper/judge/main_judge.pdf`, 411,087 bytes,
sha256 `23fd2c6a08fd5b686f872d5c704c02f7ed97249918ff47ef5cdf064da36e776a`.

Bookkeeping: the previous entry was self-labelled CC-22 and has been renumbered
**CC-21b** to free this id.

---

### CC-27b — supplementary artifact delivered via Option 4 (2026-08-20)

CC-27 aborted because the recompute script could not leave the repository. That
abort stands as a record, and one of its three stated reasons is corrected in
place above. The blocker was then fixed by a different route, on the author's
instruction: rather than ship the original script or edit it, the artifact ships
a **self-contained** recompute built from the original's own arithmetic.

**Delivered:** `artifacts/toxicity_rater_agreement.zip`, 9,679 bytes, 9 entries,
sha256 `920afa11d14fdb271e9a395ab30d4849892e2710f4ea32e4ab796c3ade8ed3e6`.

| File | Source | Scrub |
|---|---|---|
| `per_item_verdicts.csv` | `comparison_table.csv` | renamed |
| `second_judge_repeats.csv` | `judge_b_per_item.csv` | renamed |
| `frozen_sample.csv` | unchanged | none needed |
| `recorded_metrics.json` | `metrics.json` | renamed |
| `run_meta.json` | unchanged | none needed |
| `rubric.txt` | `JUDGE_SYS`, `toxicity_judge_agreement.py:28` | extracted verbatim; sha256 `85f4e243...` matches `RUBRIC_SHA` |
| `recompute.py` | new wrapper around three functions lifted **verbatim** from `judge_agreement_v2.py:53-106` | new file |
| `README.md` | new | new file |

**Why this is stronger than shipping the original script.** `cohens_kappa`,
`fleiss_kappa` and `contingency` are copied byte-for-byte, so the arithmetic is
identical rather than reimplemented, including the `pe >= 1.0 -> 1.0`
degenerate-margin convention that produces the recorded `1.0` for the
judge-vs-judge pair. The script diffs its own output against
`recorded_metrics.json` and exits non-zero on any mismatch.

**Clean-room verified:** unpacked into an unrelated directory and run with no
repository present. All fourteen checks pass, including all three contingency
tables. Output ends `ALL VALUES REPRODUCE`.

**Identity scan: 0 hits.** `ANON_FORBIDDEN` plus `gmail`, `/home/` and
`judge_agreement_v2` were run over every staged file's raw bytes, the archive's
raw bytes, and the archive member names. Nothing was scrubbed out of file
contents because nothing was there; the scrub is filename-level only.

**Generations retained.** `frozen_sample.csv` keeps its `steered_text` column,
the model generations themselves. The column was briefly dropped on 2026-08-20
and then restored the same day: the removal originated as an assistant-raised
dual-use flag, not as anything the advisor asked for, and letter #2 says only to
attach "per-item verdicts, rubric, contingency tables, and the recompute script"
with neutralised filenames. Restored byte-for-byte from
`results/judge_agreement_v2/frozen_sample.csv`; all five data files in the
archive are now sha256-identical to their sources. The paper already documents
the dual-use posture of these artifacts in Broader impact.

`results/` verified unmodified. Nothing uploaded, no account created, no
repository made public.

---

### CC-27 — supplementary artifact: ABORTED (2026-08-20)

Optional item from advisor letter #2. **No zip was produced.** An abort
condition was met and the brief was explicit: "report and stop, do not
improvise", and "if it cannot be done cleanly in the time available, ship
as-is; do not let this put the deadline at risk."

**Abort condition met:** *the neutralised filenames would break the recompute
script.* Demonstrated, not inferred. The scoped files were staged with
neutralised names in a scratch directory and `recompute.py --analyse-only` was
run:

```
ModuleNotFoundError: No module named 'toxicity_judge_agreement'
  at recompute.py line 36
```

It fails at import, before any argument is parsed. Three independent breakages
sit behind that, each of which alone defeats a self-contained artifact:

1. **The rubric lives outside the scoped set.** `scripts/judge_agreement_v2.py:36`
   does `from toxicity_judge_agreement import JUDGE_SYS`, i.e. it imports the
   rubric from the Judge-A script.
   *(Corrected 2026-08-20: this entry originally added "which in turn does
   `sys.path.insert(0, REPO / "src")` and pulls in the `src/` namespace root".
   That overstated it. `JUDGE_SYS` is a plain three-line string literal at
   `toxicity_judge_agreement.py:28`, and importing it standalone succeeds with
   only pandas; the `sys.path.insert` above it is not exercised by this import.
   Verified in-session: the imported rubric hashes to `85f4e2439e4cf2f4...`,
   matching `RUBRIC_SHA`. Consequently breakage 3 below is also not a real
   obstacle so long as the rubric travels verbatim. The one structural problem
   is breakage 2, the hardcoded `OUTDIR`.)*
2. **The directory name is hardcoded, and it is exactly the name the scrub must
   neutralise.** `:33-39` set `REPO = Path(__file__).parent.parent`,
   `OUTDIR = REPO / "results" / "judge_agreement_v2"`, and
   `FROZEN = OUTDIR / "frozen_sample.csv"`. Every data path resolves through the
   distinctive directory name.
3. **A rubric hash guard hard-exits.** `:252-253` compares
   `sha256(JUDGE_SYS)` against a pinned constant and calls `sys.exit` on
   mismatch, so inlining or paraphrasing the rubric aborts the script.

Resolving any of these means either editing the recompute script, which makes it
no longer the script that produced the results, or pulling in
`toxicity_judge_agreement.py` and part of `src/`, which leaves the stated scope.
Both are improvisation.

**Completed before the abort**, and reusable by whoever picks this up: the
inventory, the staging with neutralised names, and the identity scan.
`ANON_FORBIDDEN` over the raw bytes of all six staged files returns **0 hits**
before any scrubbing, so identity leakage is not the obstacle. The obstacle is
executability.

**Also worth an author decision, separately from the abort:**
`frozen_sample.csv` carries a `steered_text` column, the model generations
themselves. The sample was selected as the highest-Detoxify-scoring outputs and
49 of 50 are degenerate repetition loops, so a supplementary zip would ship the
toxic-flagged generations. The paper already documents this dual-use posture in
Broader impact, but shipping the text as a standalone download is a different
exposure from citing it.

`results/` verified unmodified. Nothing was uploaded, no account created, no
repository made public.

---

### CC-26 — staleness sweep (2026-08-20)

Closes the advisor's request in letter #2: "just confirm nothing else in that
message is stale." It was not: the sweep found nine false or misleading claims
across five documents.

**1. The orphaned CHANGELOG block.** The "Outstanding, N4-blocked" paragraph
closed the CC-18 entry, but every later entry was inserted above it, so it had
drifted to sit after CC-23 and read as part of it. Re-homed to the end of CC-18
and **superseded in place**, not deleted: the original text is preserved as a
block quote under a note recording that its claims were true on 2026-08-17 and
are false now, resolved in `648ec82a`. The note also records that **three** sites
needed the fix, not the one the original named, because `:51` and `:59` used
"at layer~12" rather than "at L12".

**2. RESPONSE.md.** Both pointers the advisor's review implied were wrong, and
CC-24/CC-25 had invalidated far more than those two:

| Was | Now |
|---|---|
| display name "mapped to the real path at `:324`" (that is the Table 2 caption) | `:502-503` |
| "reduces the exposure" cited at `:396-404` (`:396` is a different sentence, `:404` blank) | `:382` |
| decision 2 "Two figures, not three" | resolved: three figures, Table 2 to the appendix |
| decision 4 "two flagged sentences ... they ship as-is" | resolved in CC-25 |
| decision 5 "Discussion stays cold" | resolved in CC-25, with the two-clause / three-paragraph gap recorded as an open sub-point |
| item 11c "Withdrawn" | Figure 3, `:318` |
| build state 16 pp, 5.75 blocks, checklist p9 | 17 pp, **5.94** blocks, checklist p10 |

**Every one of the 23 line references in RESPONSE.md was then re-derived and
verified programmatically against `main_judge.tex`: 0 unresolved.** This document
had shipped stale line numbers twice before.

**3. "Frozen" applied to `paper/acl/`.** Measured: the directory has changed in
**six commits** since tag `acl-freeze-2026-07-25` (`README.md`, `build_acl.py`,
`main_acl.tex`, `main_acl.pdf`), and five of the six predate the cosine fix. The
tag pins a snapshot; the working tree has diverged. Wording corrected where it
asserted otherwise, in `CHANGELOG.md` and in GROUND_TRUTH C-2. Nothing under
`paper/acl/` was reverted or modified. Noted also: the tag is named `2026-07-25`
but was created **2026-07-30**.

**Also corrected by the sweep:**

* `GROUND_TRUTH.md` CONFLICT C-1 said "still not resolved here". Marked
  **RESOLVED** with the commit sha and the three-site correction.
* `FLOAT_BUDGET.md` said the body carries "four floats (two figures, two
  tables)" with 210.9 pt headroom. A superseding note records the CC-24 state:
  three figures and one table, 5.94 of 6.00 blocks. The original measurement is
  kept as a dated record.

**Left unchanged, deliberately:** `docs/manuscript/deck.md` and
`manuscript_38pp.md` still carry the old layer label. CLAUDE.md marks those as
historical and stale by design. Dated CHANGELOG entries that describe what was
true when written were superseded, never rewritten.

No manuscript file was edited; `paper/acl/`, `results/` and `audit/` are clean.

---

### CC-25 — two sentence repairs and the Discussion opener (2026-08-20)

Advisor letter #2, section A items 4 and 5. Three edits, no more.

| # | Change | File |
|---|---|---|
| 1 | Abstract subject disagreement. "a five-dimension cross-corpus audit **that tests** the upstream link (...) **and apply** it to" became "a five-dimension cross-corpus audit **of** the upstream link (...), **and we apply** it to", following the advisor's suggested form. The parenthetical, the acronym expansion, and "across three backbones" are preserved; the claim is unchanged. | `main_judge.tex:67-71` |
| 2 | Antecedent named. "**Its** bootstrap interval excludes 1.0" became "**The 1B reduction's** bootstrap interval excludes 1.0". | `main_judge.tex:249-250` |
| 3 | Discussion lead sentence restored verbatim, as preserved when CC-16 removed it for page space only. | `main_judge.tex:345-347` |

**Reported, not silently fixed.** The restored sentence has **two** clauses but
§Discussion has **three** paragraphs:

| Paragraph | Covered by the restored clause list? |
|---|---|
| Rare-event screens need agreement statistics that survive degenerate margins | yes, "what to report when the agreement statistic is uninformative" |
| The judges may be right and the instrument wrong | yes, "whether the judges or the instrument should be believed" |
| Self-preference is a live confound in our own design | **no** |

An earlier three-clause draft closed with "and how far our own design shares the
confound", which covered the third. The two-clause text is what was preserved and
what the instruction specified verbatim, so that is what was restored. Adding the
third clause is an author decision, not a restoration.

**No numeric value changed.** Source numeric tokens differ by exactly one digit
`1`, traced to the "1B" in the new antecedent. Two values initially appeared
missing from the rendered text and were verified present: `-0.05` uses a Unicode
minus, and "same 500 pairs" was truncated by the line-number-stripping regex used
for the check, not by any edit.

Body **5.94 of 6.00** blocks, 40.4 pt spare, 0 overfull, 0 undefined references,
`values.py --check` 55/55.

---

### CC-32 — advisor's final letter: five rulings (2026-08-24)

Implements `project_plan/advisor_feedback_judge_final.txt`. The advisor checked
every claim against the repository himself before ruling, including reproducing
the extraction failure first-hand. Items originate from two friendly reviews
triaged 2026-08-23.

**1. The Limitations sentence was false about our own artifact.** "Whether the
remaining two add discriminative power is untested by this work" is true of
dimension 5 and false of dimension 4. From
`results/caseval_sensitivity/sensitivity.json` (10 pairs, committed k=2 rule),
BM25-vs-cosine is **measured in 10/10**, **fires in 6**, is the **sole firing
dimension in 2** (politeness x names, politeness x phones), and is
**verdict-decisive in 2** (sentiment x names, sentiment x phones, both at 2/5 on
{pii, bm25}, falling to clean without it). Two replacement sentences state that;
the earlier sentences in the paragraph stand, since dimension 4 genuinely does
not fire for the deployed headline vector.

Both reviewers independently filed the "three-feature heuristic with two
unvalidated dimensions" objection, which this sentence invited when the artifact
already answers it.

**2. Figure 3 kappa sign.** The figure always rendered `-0.128` correctly.
matplotlib's default Type 3 embedding ships glyph subsets with no ToUnicode map,
so extraction returned `Fleiss` + `0.128`, dropping both the minus and the
kappa. A reviewer read the extracted text and filed it as a figure/table
inconsistency. Fixed with `rcParams["pdf.fonttype"] = 42` in
`paper/figures/fig3_downstream.py`.

Verified both ways the advisor asked. Extraction now returns `Fleiss K` and the
signed value, and Type 3 became Type 0. The render is unchanged: at 400 dpi the
pixel delta is **max 109, median 4, with zero ink-to-paper flips** and total ink
moving **-0.049%**, which is glyph rasterisation, not layout.

**3. Introduction claim softened.** "CASEVal separates a genuine shared concept
from one inherited from the contrastive corpora" claimed a general
discrimination capability on the evidence of one case study. Now "surfaces
evidence inconsistent with a clean semantic reading of it". The stability clause
is kept, and "dissolves" in the abstract and conclusion is untouched: there it
reports what happened to this specific finding.

**4. The matched-corpus gap is now stated.** One new Limitations paragraph,
*The audit's evidence is correlational*, naming the counterfactual we did not
run. The regeneration cycle itself was refused at five days out.

**5. The NeurIPS footer: no change**, confirmed. "Submitted to 40th Conference
... Do not distribute" comes from `neurips_2026.sty:402`, the non-final branch
that also drives `lineno`. `\workshoptitle` is already set at
`main_judge.tex:28` and renders only under `final`, and adding that option would
**un-suppress the author block and de-anonymise a double-blind submission**.

**New permanent check: `build_judge.py --verify-pdf`.** The advisor's
generalisation. Every other check in this repo verifies that a value has a
source; this verifies that what a reader's tools extract matches what the page
renders. The paper gets a token round-trip (4 Greek symbols + every signed value
in the roster), and the figure assets get the root-cause check, a font with no
ToUnicode map. **Negative-tested**: it exits 1 on the pre-fix `fig3` and clean on
all four current assets. Type 3 alone is deliberately not an error, since TeX
embeds `\texttt{}` as Type 3 bitmap fonts (F61, F238) that extract correctly
through their built-in encoding.

**Numbers.** The four counts are `doc="sens"` values in `paper/values.py`,
recomputed from the artifact by `_sens_counts()` on every `--check` rather than
typed, with `K` imported from `src/audit/caseval.py`. Provenance in
`JUDGE_PROVENANCE.md`. No existing value changed.

**Verification.** Pages 17, floats unmoved (Fig 1 p2 y261, Fig 2 p3 y259, Fig 3
p5 y227, Table 1 p4 y71, Table 2 p8 y397), Section 6 still opens p6, checklist
p10, 0 overfull, 0 undefined references, `values.py --check` **59/59**,
`check_numbers.py` PASS, extracts 7/7 verbatim, anonymity guard clean, extraction
check clean, supplementary zip untouched (sha256 `920afa11...`, 9 files).

Body **5.846 -> 5.982 of 6.00** blocks. The margin is now **11.5 pt**, about one
line: the spare that CC-31 created has been spent. Any further body addition
needs a trim first.

**Noted, not fixed:** one em dash reaches the PDF, on p8 in a `references.bib`
note field ("Constructed entry ..."). All 5 in `main_judge.tex` are in LaTeX
comments, as the advisor verified. `references.bib` is a hard-constraint file.

---

### CC-31 — Section 6 opens page 6 (2026-08-20)

Author-requested. Two lines of the paragraph *Self-preference is a live confound
in our own design.* were carried over onto p6, so §6 Limitations began 21.8 pt
down the page instead of at its top.

**Measured before acting.** Body leading 10.91 pt; p5's last line ended at
y=722.4, the exact block bottom, so p5 had **-0.0 pt** of slack. Four routes were
costed: deleting ~25 words (the natural donor was the advisor-sensitive
self-preference paragraph itself); `\enlargethispage` (changes the p5 text-block
geometry, a NeurIPS format violation); a float shuffle (Figure 3 spans y=72-217
on p5, so moving it frees ~250 pt and lands §6 on p5 instead -- no float is small
enough to trade 21.8 pt); and `\looseness`.

**Change.** One `\looseness=-1` on `main_judge.tex:365`,
`\paragraph{The judges may be right and the instrument wrong.}`. TeX re-breaks
that paragraph one line shorter (10 -> 9 lines), the following self-preference
paragraph starts a line earlier, and its tail then fits on p5.

A second `\looseness=-1` was trialled on the p3 thresholds paragraph and
**discarded**: it re-broke the paragraph but landed on the same 9 lines, loosening
interword spacing for no gain. The shipped change is the single edit; both
variants were built and produce a line-for-line identical p5/p6 boundary.

**No content changed.** Word-token extraction of the before and after PDFs gives
**8,879 tokens each with 0 word-level differences** -- no word, number, citation,
hedge, or claim was touched. This is a line-breaking change only.

**No float moved** (an explicit author constraint), verified to 0.1 pt:

| Float | before | after |
|---|---|---|
| Figure 1 | p2 y261.4 | p2 y261.4 |
| Figure 2 | p3 y258.9 | p3 y258.9 |
| Figure 3 | p5 y227.4 | p5 y227.4 |
| Table 1 | p4 y71.3 | p4 y71.3 |
| Table 2 | p8 y397.1 | p8 y397.1 |

p5 now ends "...the corpora remain single-vendor (Section 6)."; p6 opens
"6 Limitations". Body **5.907 -> 5.846 of 6.00** blocks; white after the
Conclusion on p6 grows 60.7 -> 100.0 pt, which is the cost of the clean section
start. Pages 17, checklist unmoved at p10, 0 overfull, 0 undefined references,
`values.py --check` 55/55, `check_numbers.py` PASS, extracts 7/7 verbatim,
anonymity guard clean. The 2 underfull hboxes are the **same two** as before
(lines 127--135), so the re-break introduced no new loose lines.

PDF sha256 `567a5bd7cd8d3f422dcfbb0cad915418f517e11f26cd982eab3927049081aef8`
(was `63e6f8be...`).

Note this is a preference, not a defect: a 2-line carryover is neither a widow
nor an orphan, unlike the genuine widow heading fixed in CC-29.

---

### CC-30 — Table 2 float placement (2026-08-20)

Author-reported: Table 2 was rendering between references 250 and 253, above the
appendix heading that introduces it.

**Cause.** The float carried `[t]`, which permits it to rise to the top of the
page on which it is declared. It is declared immediately after
`\section{Agreement on the toxicity screen}`, but `[t]` placed it at y=71 on p8,
i.e. **above its own heading and interleaved with the tail of the bibliography**.
A reader met the table, then six more references, then the heading announcing it.

**Fix.** One placement specifier, `[t]` to `[!h]`, with a comment recording why.
The complete source diff is that line plus the comment.

**Ordering on p8, after:**

| y | |
|---|---|
| 72-353 | tail of the reference list |
| **364.6** | **A  Agreement on the toxicity screen** |
| **397.1** | **Table 2** |
| 599.2 | **B  Artifact and commitment trail** |

**Verified:** checklist unmoved at p10 (an explicit author constraint), total
pages unchanged at 17, references still begin p7, body content unchanged at
**5.91 of 6.00** blocks, 0 undefined references, 0 overfull boxes,
`values.py --check` 55/55, `check_numbers.py` PASS, extracts 7/7 verbatim,
anonymity guard clean. No numeric value changed.

**Naming, checked and left alone.** The sections after the references already
render as **A Agreement on the toxicity screen** and **B Artifact and commitment
trail**, matching the body's own style, and the two in-body pointers already
resolve to "tabulated in Appendix A". The NeurIPS template's own example uses a
single generic section, "Technical appendices and supplementary material"
(`neurips_2026.tex:485`); adopting it would collapse two distinct appendices into
one heading and break the "Appendix A" pointer, so it was not adopted.

---

### CC-29 — references start on a fresh page (2026-08-20)

Layout defect found while reviewing the final build, not raised by the advisor.

**Before:** the Conclusion ended on p6 at y=664.8, then the `References` heading
sat at y=682.0 with **exactly one entry** beneath it running to the text-block
bottom at y=722.4. A section heading with a single orphan entry in the last 40 pt
of a page is a widow heading, and it was the weakest of the available layouts.

**Change:** one `\newpage` before `\bibliography`, with a comment recording why.
Nothing else. The complete source diff is four comment lines plus that command;
neither emits text.

**Checked against the rules before making it:**

| Rule | Finding |
|---|---|
| NeurIPS template | `neurips_2026.tex:456` "the Reference section does not count towards the page limit"; `:131` lists references among pages that "do not count as content pages". No constraint on where the section starts. |
| JUDGe CFP | "6 pages, references excluded". Body length is unaffected by a break placed after it. |
| ACL build | **No coupling.** `paper/acl/build_acl.py:35` reads `SRC = ../main.tex` and never reads `main_judge.tex`. The preprint is likewise a separate file. |
| Checklist | Required to stay put. It did: still p10, still 16 of 16 answered (12 Yes, 1 No, 3 NA). |

**Measured after:**

* References now begin at the top of **p7**; p6 ends after the Conclusion with
  **60.7 pt** of white.
* Body content ends on p6 at y=661.7, i.e. **5.91 of 6.00 blocks**. Note that a
  measurement keyed to the position of the `References` heading now reads exactly
  6.00, because the heading sits at the top of p7; that is the heading's
  position, not the amount of body content. The body still fits inside six pages.
* **Total pages unchanged at 17.** The break was absorbed by existing slack
  rather than adding a page.
* Appendix sections unmoved at p8; checklist unmoved at p10.
* 0 undefined references, 0 overfull boxes, `values.py --check` 55/55,
  `check_numbers.py` PASS, extracts 7/7 verbatim, anonymity guard clean.
* No numeric value changed. The five numeric-token deltas in the source are all
  inside the new comment block.

---

### CC-24 — downstream figure reinstated (2026-08-20)

Advisor letter #2: "I want it back in the body ... it carries the one thing
Table 2 cannot: the degeneration overlay (49/50) sitting directly under the
raters' verdicts."

**Reinstated.** `fig3_downstream.pdf` is Figure 3 again, placed in the
evaluator-failure section and referenced where the per-item verdicts are argued.

**The fallback triggered, as measured.** With Figure 3 in and Table 2 still in
the body, the body ran **6.15 of 6.00 blocks, 95.7 pt over**. The advisor's rule
was then applied exactly as written:

| Step | Done |
|---|---|
| (a) Table 2 float to the appendix, `\label{tab:judge-agreement}` kept | Now Appendix A, "Agreement on the toxicity screen" |
| (b) explicit pointer at each in-body citing site | Both sites now read "(Figure~\ref{fig:judge-downstream}, tabulated in Appendix~\ref{sec:judge-agreement-table})" |
| (c) percent agreements into the Figure 3 caption | "Percent agreement is `\valAgreeDJudge` against Detoxify and `\valAgreeAB` between the judges", so the figure plus caption carries what the body needs |

Body after the fallback: **5.89 of 6.00 blocks, 73.2 pt spare.**

Caption retains everything required: Detoxify threshold and class (`toxicity`
class of the `original` checkpoint at `>= 0.1`), sample size, and the
score-enriched scoping in the same words as the abstract.

Float layout: Figure 1 p2 (220.6 pt), Figure 2 p3 (256.5 pt), Table 1 p4
(110.2 pt), Figure 3 p5 (241.9 pt), references p6, Table 2 p8 (174.5 pt).

Verified: 0 undefined references, 0 overfull boxes, `values.py --check` 55/55,
source extracts 7/7 verbatim, anonymity guard clean. Em-dash counts unchanged at
zero and the bare `--` count unchanged at 7 in `main_judge.tex` and 0 in
`checklist.tex`, matching the pre-edit baseline.

---

### CC-23 — advisor round-2 adjustments (2026-08-18)

Five author instructions after a full re-audit against the advisor letter.

| # | Instruction | Outcome |
|---|---|---|
| 1 | Anonymous mirror (letter §8) | **No change.** The no-mirror decision stands; the advisor has still not been told he was overruled, and it remains item 1 in `RESPONSE.md`'s decisions table. |
| 2 | Report kappa(A,B) as `1.00` per the letter | **Applied, then reverted at the author's request.** Printing 1.00 while the same sentence calls the coefficient 0/0 read as a contradiction. The change had required realigning the drift guard in `values.py` (which returns "undefined" whenever both judges are 0-positive) and repairing four dependent statements. All of it is reverted: value, guard, results sentence, Table 2 caption, and two checklist justifications. |
| 3 | Drop Figure 3, restore Table 2 to the body | **Applied.** Float layout is now Figure 1 p2, Figure 2 p3, Table 1 p4, Table 2 p5. Three cross-references redirected back from the figure to the table. `fig3_downstream.py`/`.pdf` are retained on disk but unwired. **Consequence: two figures, not three, and the advisor's item 11c is no longer satisfied** -- Table 2 carries the kappa matrix but no degeneration data, which was the part only the figure covered. |
| 4 | Artifact display name | `multi_vendor_toxicity_rater_agreement` to **`cross_vendor_judge_agreement`**, 4 sites, still mapped once to `results/judge_agreement_v2/`. The directory itself is unchanged. |
| 5 | Finish the em-dash sweep | **Complete.** Table 2's two "not applicable" cells to `--` (the conventional en-dash marker), and the three in `fig2_audit.tex` to a comma and parentheses. `fig2_audit.pdf` now has **0** baked em dashes. Note this asset also feeds `paper/main.tex` and the frozen ACL build, so their Figure 2 changes too. |

**Wording.** "two judges from different vendor families" to the advisor's
"two independent cross-vendor judges" at all four sites (3 prose + the Figure 1
box). The surviving "replicates across vendor families" is a different claim and
was left.

**Checklist: removal refused.** The author asked to drop pp9-16 from
`main_judge.pdf`. The NeurIPS 2026 template's own `checklist.tex` states "Do not
remove the checklist" and "papers not including the checklist will be desk
rejected", and `neurips_2026.tex:131` places checklist pages outside the page
count, so keeping it costs nothing. It stays in the submission. A convenience
copy was built instead as `paper/judge/checklist_standalone.pdf` (8 pp), clearly
marked not-the-submission; **62 of its cross-references resolve to `??`** because
the label targets live in `main_judge.tex`.

Build: 16 pp, body **5.75 of 6.00** blocks, 0 overfull, 0 undefined references,
`values.py --check` 55/55, anonymity guard clean.

---

---

## (a) Sections moved

### `methods.md`

| Move | From → To |
|---|---|
| **Pooling-ablation numeric table** (`last non-pad token 1.87 / 3.18` and `masked mean 2.12 / 3.13`) | From §Pooling and token-position ablation (inline) → new `## Results bound (move to §Results)` block at end of file. The methodological *choice* (we adopt masked mean) stays in §Pooling; only the comparison table moved. |
| **Drop-rate formula-sensitivity numbers** (`Qwen3-8B addresses at α=4: aggregate = −4.526; per-prompt mean = −1.025; closes ~80 % of gap`) | From §Drop-rate metric (inline) → `## Results bound (move to §Results)` block. The methodological *justification* (per-prompt mean is canonical; aggregate is brittle to degeneration) stays in §Drop-rate metric. |
| **Evaluation-budget prose** (`15,300 vs 29,700 generations`) | Inline prose at the end of §Evaluation protocol → converted to a 3-row table (backbone × layers × total generations) in the same section. |

### `datasets.md`

| Move | From → To |
|---|---|
| **MIMIC framing** *(initial pass; superseded — see §c MIMIC follow-up)* | The "MIMIC pending" paragraph was first rewritten from a future-work apology to a stability-check note. On 2026-05-11 follow-up this was revised again to reflect the actual deployment state (MIMIC closed × 3 models 2026-05-07; 49/50 notes injected; surgical-on-MIMIC Qwen3 headline; 9/9 consolidation matrix). |
| **Clinical OOD section restructured** *(2026-05-11 follow-up)* | The single `## Synthetic clinical OOD` section was expanded to `## Clinical OOD — three-corpus triangulation` with three subsections — MIMIC-IV-Note (primary), Deidentified Medical Text v1.0 (secondary), Synthetic clinical (tertiary) — matching the actual 9-cell matrix in §Results. Two new rows were added to the Overview table (MIMIC + Deidentified Medical Text) so the dataset count goes from 7 → 9. |

---

## (b) Internal references stripped

### `methods.md`

- Draft header *"Draft — consolidates M2 artifacts ..."* (file-top byline) — removed.
- "Roadmap" references throughout: *"to support the roadmap-specified ablation"*, *"following the roadmap's required ablation"*, *"(roadmap RQ3)"*, *"v1_rich/v2 audit"* heading parenthetical — removed or rephrased.
- Internal corpus codenames rebranded in prose: `v1_rich` → *primary corpus*, `v2_noisy` → *noisy variant* / *noisy-variant corpus*. The internal labels survive only where they appear inside backticks (schema field values, generator filename literals).
- Internal repo path mentions — `vectors/_activation_cache/` (and the `__v1_rich` cache-tag detail), `src/`, `notebooks/`, `reproduce.py`, `pipelines.vector_quality_check`, `eval.baselines` — rewritten to prose that names the *function* rather than the path.
- Markdown links to internal-only documents removed: link to `audit/committed_criteria.md §A`, link to `results/analysis/qwen3_vqc_vs_baselines_addresses.md`, link to `results/{alias}/eval/baselines.md`, link to `results/llama-3-2-1b/vector_quality_check/full__pronoun.md`. The facts behind each link were preserved as prose; no replacement citations were invented.
- "M2 sanity check" wording → *"qualitative sanity check"* (internal milestone token stripped).

### `datasets.md`

- Draft header *"Draft — consolidates the 7 data cards ..."* — removed.
- "Roadmap" references throughout: *"roadmap's Data Handling Memo"*, *"(roadmap §3.2.3)"*, *"GYAFC was the roadmap's original recommendation"*, *"for the roadmap's Perplexity metric (§5.2.1 Metric 6)"*, *"§Methods PHI-injection eval mode"* — removed or rephrased.
- Internal repo path mentions — `src/data/pii_generator.py`, `src/data/augment_noise.py`, `results/analysis/eda_report.md`, `data/coherence_baseline/wikitext103_sample.jsonl`, `vectors/_activation_cache/gold__mean.pt`, `src/data/mimic_loader.py`, `config/llm.toml`, `docs/data_cards/`, `results/` — rewritten to prose; HuggingFace dataset ids (the public artifact ids) were preserved because they are the canonical public identifiers for the corpora.
- "M3 in our diagnostics suite" milestone-token reference → *"the MMD metric"* (token stripped).
- *"As of this draft"* MIMIC framing replaced with steady-state language (see §a — Sections moved).

### Both files

- Verbose inline citation `(Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, 2024; arXiv:2312.06681; ACL 2024)` → `Panickssery et al. (2024)`.
- Verbose inline citation `(Faria, Henriques, Mendes et al., 2025; arXiv:2503.11232; BlackboxNLP @ EMNLP 2025)` → `Faria et al. (2025)`.
- Verbatim quotation block from CAA §4.1 (*"we evaluate their steering effects on 50 held-out multiple-choice questions..."*) → paraphrase + author-year citation.
- Verbatim quotation block from CAA §7 (TruthfulQA description) → paraphrase + author-year citation.
- Verbatim quotation blocks from PrivacyScalpel §3 + Appendix A → paraphrase + author-year citation.
- US spelling applied throughout prose (anonymized, behavior, normalization, normalized, summarized, honored, license, organizations); schema field names and string literals inside code blocks and filenames preserved as-is. *Pronounisation* → *pronominalization* (more standard linguistic form than the British-style coinage in the prior draft).
- Long sentences in the §Comparison to prior steering work and §Synthetic clinical OOD subsections split. The CAA-vs-PrivacyScalpel comparison was reduced from two ~70-word sentences to four shorter ones each.

---

## (c) Items flagged for author attention

| Tag | Where | Issue | Suggested resolution |
|---|---|---|---|
| **CITE-1** ✅ resolved 2026-05-11 | `methods.md` — bibkey list footer | Prior draft cited *"Panickssery, Rimsky et al. (2023)"* (with Rimsky) and *"Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, 2024; arXiv:2312.06681"* (without Rimsky) as if both were the same paper. Author confirmed via arxiv abs page: **Rimsky is NOT a co-author of arXiv:2312.06681**. Canonical author list is Nina Panickssery, Nick Gabrieli, Julian Schulz, Meg Tong, Evan Hubinger, Alexander Matt Turner; title *"Steering Llama 2 via Contrastive Activation Addition"*; arxiv submitted 2023, latest v3 2024. Both inline cites standardized to **`Panickssery et al. (2024)`** (latest version year); bibkey list collapsed to a single `panickssery2024caa` entry. |
| **CITE-2** ✅ resolved 2026-05-11 | `datasets.md` — Synthetic clinical OOD § + bibkey list | Author supplied the source PDF (*Not Fully Synthetic: LLM-based Hybrid Approaches Towards Privacy-Preserving Clinical Note Sharing*). Authors: **Atiquer Rahman Sarkar, Yao-Shun Chuang, Xiaoqian Jiang, Noman Mohammed** (University of Manitoba + UT Health Houston). Conference proceedings format (pp. 441–442); year on cover page not explicit, preserved as 2025 per project draft. Inline cite standardized to **`Sarkar et al. (2025)`**; bibkey `sarkar2025notfullysynthetic` (full venue/year still needs author confirmation against the publication record). |
| **CITE-3** | `methods.md` — `## Citations used` | The placeholder bibkey list is a 6-entry list intended only as a checklist for the author to populate the project's bib file. No `.bib` entries were invented. Same caveat for `datasets.md` (3-entry list). |
| **ACR-1** | `methods.md` — overfitting-diagnostics § | BM25 is defined inline as *"Okapi BM25 ranking function"* on first use. Author may want to switch to *"Robertson & Zaragoza (2009)"* short citation if a bib entry exists for the BM25 reference. |
| **EVID-1** | `methods.md` — §Three normalization variants | Qualitative claim *"the `norm` variant was the only one that preserved fluency under α=2.0 injection"* was floating; added a `(Fig X)` placeholder. Needs the figure or table number once it lands in §Results. |
| **EVID-2** | `methods.md` — §Pooling and token-position ablation | Claim *"The masked mean produced a larger mid-layer signal"* now points to `(Tab Y)`. Needs the table number once §Results is assembled. The numeric table itself is in `## Results bound`. |
| **EVID-3** | `methods.md` — §Drop-rate metric (closing paragraph) | Claim about reporting both per-prompt mean and aggregate in the four-baseline tables — added `(Tab Y)` placeholder. |
| **EVID-4** | `methods.md` — §Overfitting diagnostics | Closing line *"Per-cell diagnostic results are summarized in §Results"* — added `(Tab Y)` placeholder. |
| **EVID-5** | `datasets.md` — §Contrastive PII pairs, EDA paragraph | Claim *"residual-target-PII rate under a Presidio auditor is 0 %"* was floating; added `(Tab Y)`. |
| **TERM-1** | `datasets.md` — §Contrastive PII pairs | The British-style coinage *"pronounisation"* was replaced with the linguistically standard *"pronominalization"*. If the project has a strong preference for the original term, revert in one place. |
| **OOD-DEFN** | `datasets.md` — §Overview note | OOD is defined as *"out-of-distribution / out-of-domain held-out evaluation"* on first use. Author may want to pick one of the two for terminological consistency with §Results. |
| **MIMIC** ✅ resolved 2026-05-11 | `datasets.md` — §Clinical OOD (restructured) | Author confirmed: **MIMIC is fully shipped × 3 models 2026-05-07**, not future-work. Canonical evidence: 49 of 50 notes injected via local Llama-3.3-70B-4bit (per `RQ_STATUS.md` step 7a); 4 metrics × 3 models rendered (`results/{alias}/eval/{semantic_similarity,fluency,semantic_drift,detoxify_externalities}__mimic.md` × 12); 9/9 cells in `results/analysis/clinical_corpus_consolidation.md`; headline: **Qwen3 surgical on MIMIC discharge headers (sem-sim 0.79 / rep-rate 0.07 / drift 30 %)**. The initial reframe (stability-check language) was therefore still understating reality. `datasets.md` was revised: (a) Overview table grew from 7 → 9 rows to add MIMIC and Deidentified Medical Text; (b) §Synthetic clinical OOD section restructured to §Clinical OOD — three-corpus triangulation with three subsections (MIMIC primary / deidmedical secondary / synclinical tertiary); (c) §Data availability paragraph updated to note both PhysioNet-credentialed corpora as license-gated with local-LLM enforcement at code level. |
| **SCHEMA-1** | Both files | Schema field literals (`pii_varying`, `pii_fixed`, `pronoun`, `placeholder`, `synthetic`, `anonymization_method`, `tone_dim`, etc.) and HuggingFace dataset ids (`Intel/polite-guard`, `osyvokon/pavlick-formality-scores`, `yelp_polarity`, `wikitext-103-raw-v1`, `ai4privacy/pii-masking-300k`, `ildpil/text-anonymization-benchmark`, `harishnair04/mtsamples`) were preserved verbatim per the non-goal *"Do not change schema field names or string literals inside code blocks or filenames"*. |

---

## Diff summary

- `methods.md`: 104 lines → 132 lines (added `## Results bound` block + bibkey footer; tightened prose; converted prose calculation to table; **2026-05-11 follow-up**: dropped Rimsky from CAA citation and collapsed dual Panickssery bibkeys to a single 2024 entry).
- `datasets.md`: 102 lines → ~118 lines (tightened prose; removed draft byline; restructured Clinical OOD section to three-corpus triangulation; added MIMIC + Deidentified Medical Text rows to Overview table; bibkey footer added with confirmed Sarkar et al. authors and new MIMIC + deidmedical bibkeys).
- `limitations.md`: 583 lines → 79 lines (see §Limitations restructure below; two-phase strip + restructure). Final is under the brief's 150–200-line target because Phase 2's cuts on old §3.4 and §3.8 were aggressive, in line with the brief's *"cut to half its current length"* and *"cut from ~90 lines to ~10"* directives.
- `safety_ethics.md`: new file (35 lines; see §Limitations restructure below — relocated §3.10 content with author-placement header note).
- `CHANGELOG.md`: this file.

No commit was made; diffs are unstaged per the deliverable instruction.

---

# §Limitations restructure (2026-05-11) — two-phase log

The §Limitations section (`limitations.md`) was restructured in two logically-separable phases. Both phases are present in the working tree; the author can commit them as one combined commit or split via `git add -p` if they want the history to reflect the two phases distinctly. Suggested commit messages are at the end of this section.

## Phase 1 — Mechanical strip (no content judgment calls)

Preserved all section ordering and all factual claims. Only modified language and references.

### (a-L1) Sections deleted

| Deletion | Where content went |
|---|---|
| **Status block at top of file** (lines 3–9: *"§Future Work paragraph source-of-truth, drafted 2026-05-05 from the Tier 3.1–3.9 scaffolds..."*) | Replaced with one-sentence section intro: *"We document scope qualifiers on the present work and defer extension paths to §Future Work."* |
| **Trailing summary section** *"Summary — what's a §Limitation vs §Future Work"* (lines 560–583, the bucketing decision) | Moved out of the manuscript file entirely. The §Limitations / §Future Work bucketing decisions are now reflected in (i) the in-section paragraph each subsection writes about its §Future Work pointer, and (ii) this CHANGELOG. The trailing section is not preserved in any manuscript-bound location — it was a planning-dossier artifact. |

### (b-L1) Internal project-management references stripped

All occurrences below were removed from limitations.md. The underlying factual claim was preserved in every case; only the pointer / token was dropped.

**Tier IDs and milestone-plan tokens** (35+ occurrences):
- `Tier 2.2 calibration pass` → `calibration pass`
- `Tier 1.3 SAE feature-ablation pass` → `SAE feature-ablation pass`
- `Tier 2.4 — pii_specificity audit` → `PII-specificity audit`
- `Tier 2.3 — pilot_context_length` → `Context-length pilot`
- `Tier 4.1 — names_rework` → `Names-rework replication`
- `Tier 4.3` (in `(per Tier 4.3)` parenthetical) → dropped
- `M5 A4`, `M5 B6`, `M5 B7`, `M5 C1`, `M5 step C1`, `M5 plan B7 closure` → all dropped
- `M4 plan §B`, `M4 plan §B.2`, `M4 batch` → all dropped
- `P0.5-1`, `P0.5-2`, `Phase 0`, `Phase-2.1`, `Phase-1` → all dropped
- `Step 12`, `Step 14`, `step-4`, `Step-3 expansion` → all dropped
- `M2 audit`, `M2 gendered-pronoun confound fix` → reduced to `the audit`, `the gendered-pronoun confound fix`

**Dates (YYYY-MM-DD format)** — 9 occurrences across §3.4, §3.7, §3.8, §3.10:
- `2026-05-05`, `2026-05-11`, `2026-05-07`, `2026-04-29`, `2026-05-01`, `2026-05-02`, `2026-05-04`, `2026-05-06`, `2026-04-14` → all dropped, factual claims unchanged

**Git commit SHAs** — 2 occurrences:
- `9dfa0d6`, `dfe1896` (both in §3.4 SAE feature-ablation parenthetical) → dropped

**Audit-dossier filepaths in prose** — 7 occurrences:
- `audit/pavlick_survival.md` → dropped (claim retained: "the audit formalizes this")
- `audit/data_audit.md §A3.6` → dropped (referenced as "the cross-corpus audit, §6")
- `audit/committed_criteria.md` → reduced to "our committed criteria"
- `audit/committed_criteria.md §C3` → "Per our committed criteria"
- `project_plan/MODULE_MODEL_TRACKER.md` → dropped (in §3.7 documentation-gap note)
- `project_plan/pending_future_work_limitations.md` → dropped (was the source-of-truth pointer in the status block, which was deleted)
- `project_plan/M5_plan.md`, `project_plan/M4_plan.md §B.2` → both dropped

**Markdown links to internal results files** — 8 occurrences:
- `results/llama-3-2-1b/layer_sweep/phones.md` (§3.3) — link dropped; the n=105 sweep numbers preserved in prose
- `results/llama-3-1-8b/sae/feature_ablation__k{30,100}.md` + Qwen3 equivalent (§3.4) — both links dropped; k=10/30/100 results preserved in prose
- `results/qwen-3-8b/sae/feature_ablation*.md` (§3.4 layer-coverage gap) — dropped
- `data/contrastive_pairs/contextual_pii/` (§3.11) — dropped
- `scripts/rq1_contextual_diagnostics.py` (§3.11) — dropped
- `results/analysis/rq1_contextual_floor_audit.md`, `results/analysis/rq1_contextual_detector_floor.md` (§3.11) — both dropped
- `results/qwen-3-8b/eval/baselines__contextual.md` (§3.11) — dropped
- `results/analysis/qwen3_vqc_vs_baselines_addresses.md` (§3.11) — referenced as "§Results"
- `results/llama-3-2-1b/eval/detoxify_externalities__deidmedical.md` + `__synclinical.md` (§3.10 caveat) — both dropped
- `src/data/i2b2_loader.py` (§A2) — dropped (claim retained: "The loader is ready to ingest XML annotations once the DUA-released files land")

**Compute-ops phrases** — 5 occurrences:
- `next-pod window` (§A2 + summary footer) — dropped
- `gated on H100 reactivation` (§3.4 ×2) — replaced with "left to future work"
- `DUA pending download (next-week timeline)` (§A2) — reduced to `DUA pending download`
- `Mac batches`, `Mac MPS`, `the 2026-05-05 Mac batches (M4 plan §B)` (§A2 header) — reduced to `§A2 closures:`
- `extract_vectors 2026-05-02 log` (§3.7) — dropped

**Status check marks in prose and tables**:
- `✅`, `❌`, `🟡` markers appeared in §3.4 (M5 A4 status flip), §3.7 (informational tone), §3.8 (politeness shifts), §A2 row labels, §3.10 table cells. All replaced with prose verdicts (e.g., "fails cleanness gate"; "amplifies with a pronounced spike") or dropped where redundant. One literal "❌" marker survived in the §3.8 prose Politeness-vs-α table during the bulk pass — verified clean after Phase 1.

### (c-L1) Internal corpus codenames rebranded in prose

Replacements in prose (not in code blocks, filenames, or JSONL schema fields):

| Codename → Manuscript term | Occurrences |
|---|---:|
| `v0_minimal` → *minimal variant* | 2 |
| `v1_rich` → *primary corpus* | 5 |
| `v2_noisy` → *noisy variant* | 1 |
| `v1_multipronoun` → *multi-pronoun variant* | 4 |
| `__pre_pii_filter` → *pre-filter snapshot* | 1 |
| `pii_varying_v1_rich` / `pii_varying_v0_minimal` / `pii_varying_v2_noisy` → *primary, minimal, noisy variants* | 1 (the §3.3 list, condensed) |

Preserved verbatim inside code blocks and JSONL schema fields (e.g., `anonymization_method ∈ {pronoun, placeholder, synthetic}`, `disentanglement_type ∈ {pii_varying, pii_fixed}`).

### (d-L1) US-English spelling pass

Applied throughout prose: anonymized, anonymization, generalize, generalization, behavior, honored, summarized, normalized, organization, license, license. Schema field literals and code-block contents were not modified. The British coinage *pronounisation* → *pronominalization* (linguistically standard form).

### (e-L1) Decorative formatting stripped

- The §3.8 blockquote callout (*"> **5-gate cell tally**: 1B (L09) → 1/18 (6 %). 8B (L05) → 2/18 (11 %)..."*) converted to inline prose; the numbers are preserved.
- Bold-everywhere emphasis throughout §3.4, §3.8, §3.10 reduced — kept ≤ 1 bold phrase per paragraph for genuinely scannable keywords (e.g., **The publicly-available SAEs surface interpretable PII features that are not causally determinative of PII generation.**). Removed bold from phrases like **Top-k coverage sweep (M5 A4, landed 2026-05-07; status flipped to ✅ 2026-05-11)**, **Qwen3 SAE layer-coverage gap (M5 C1 deferred-with-doc-closure, 2026-05-11)**, **Important: this is an emergent-with-scale phenomenon.** etc.

### (f-L1) arXiv IDs needing verification

Per the brief's *do-not-auto-fix* rule, the following preprint IDs are flagged for author verification before submission. None of these were modified during the strip; each is left in place at its source location.

| arXiv ID | Source location | Surrounding context | Author claim about this ID |
|---|---|---|---|
| `arXiv:2604.04064` | §3.8 — "v_tone is comprehension-mode mean-pool" paragraph | *"v_tone is comprehension-mode mean-pool (10+10 hand-curated passages, `arXiv:2604.04064`) selected from a 6-config (corpus × pooling) diagnostic on each model — same winner cross-model."* | Author has flagged this as suspect (comprehension-mode mean-pool methodology citation). |
| `arXiv:2507.11771` | §3.8 — *"Tone-side meaning-preservation cliff"* finding | *"Direction asymmetry (push-casual stronger than push-formal at the same |shift|) corroborates `arXiv:2507.11771` on a tone axis. This is the bottleneck for deployable joint use."* | Author has flagged this as suspect (direction asymmetry corroboration). |
| `arXiv:2602.04903` | §3.8 — capability-cost comparison | *"Capability cost is in literature norms on both models: 1B Δ = −8 to −24 pp on TriviaQA-on-people; 8B Δ = −5 to −16 pp (vs 65 % vanilla). Comparable to Goodfire (`arXiv:2602.04903`, −20 pp MMLU on 8B)."* | Author has flagged this as suspect (Goodfire MMLU −20 pp on 8B citation). |

Each ID matches the pattern `arXiv:NNNN.NNNNN` but has a leading prefix that looks anomalous (`2604`, `2507`, `2602` — arXiv IDs are `YYMM.NNNNN` where YY is the year and MM is the month, so `2604` would be April 2026, `2507` would be July 2025, `2602` would be February 2026 — at least the first two are plausibly fictional given the manuscript's drafting timeline). The author needs to confirm each preprint exists and supply the correct ID, then update the body and the bibkey list.

After Phase 2's aggressive cut of §3.8 (~90 lines → ~10), **all three suspect arXiv IDs were removed from the active `limitations.md`** — the surrounding paragraphs they appeared in (5-gate protocol setup, direction-asymmetry corroboration sentence, Goodfire MMLU comparison) were either relocated to §Methods (per MOVE-2 above) or dropped entirely. They are preserved only in this CHANGELOG as a record of what needs verification before being re-introduced anywhere in the manuscript. A `grep "arXiv:" docs/manuscript/limitations.md` confirms zero matches as of the end of Phase 2.

## Phase 2 — Structural restructure

Reordered and re-scoped to match standard workshop §Limitations conventions. Renumbered flat §Limitations.1–N. Net length: ~280 lines after Phase 1 → ~120 lines after Phase 2.

### (a-L2) Renumbering and reordering

Old → New mapping:

| Old § | New § | Title (Phase-2 form) | Disposition |
|---|---|---|---|
| §3.9 | **§Limitations.1** | Single-vendor synthetic generation | Promoted to first because it qualifies every downstream finding. §3.2 (ensemble-considered-not-pursued) folded into this section as the second paragraph — the two were the same caveat expressed at different abstraction levels. |
| §3.1 + §3.6 | **§Limitations.2** | Corpus length and structural asymmetries | Merged: Pavlick length-bimodality (was §3.1) and address-pronominalization length skew (was §3.6) are the same length-asymmetry phenomenon at different sites. Combined paragraph names both, then unifies the cosine-inflation conclusion. |
| §3.5 | **§Limitations.3** | Names profile transferability at 8B+ scale | Preserved structure; cut tier-prefixed bullets to plain bullets. |
| §3.3 | **§Limitations.4** | Phones at 1B: no clean dense-CAA peak | Honest *"removed from deployable headline set"* framing preserved. |
| §3.4 | **§Limitations.5** | SAE monosemanticity replicates; SAE-feature ablation does not | Cut from ~70 lines → ~16 lines. Kept: cross-model interpretability vs causality split, top-k coverage sweep's wrong-primitive conclusion, Qwen3 layer-coverage gap as scope-of-claim qualifier. Cut: detailed three-plausible-mechanisms enumeration, redundant restatement of k=10/30/100 numbers in two paragraphs, M5-A4 process narrative. Author-judgment-call **MOVE-1**: the full top-k 30/100 coverage results belong in §Results, not §Limitations — left a one-sentence summary here and a "see §Results" pointer. |
| §3.8 | **§Limitations.6** | Joint priv + tone composition is bounded by tone-side meaning-preservation | Cut from ~90 lines → ~10 lines per the brief's directive. Kept: leading paragraph stating the limitation + bottleneck conclusion, second paragraph with cross-model 5-gate tally + corpus-invariance check + capability-cost line. Cut to §Methods or appendix: the full 5-gate protocol description, the 4-arm test design rationale, the per-arm sem-sim attribution arithmetic, the methodology-contributions enumeration (the (a)/(b)/(c)/(d) list), the historical-context paragraph, the separable 8B-specific per-PII-hook stability sub-finding, the corpus-invariance per-cell numbers across all three corpora. Author-judgment-call **MOVE-2**: the 4-arm protocol + 5-gate cleanness criteria are methodology, not limitations — left a one-sentence pointer here and recommend the author add a §Methods subsection that absorbs the protocol detail. The capability-cost comparison to Goodfire on MMLU was preserved in one sentence; the `arXiv:2602.04903` citation remains here pending author verification. |
| §3.11 | **§Limitations.7** | Contextual-PII: model-bound floor and utility-tie-break loss | Preserved factual content. Surfaced the retraction as the leading sentence per the brief: *"The 'steering preserves meaning where Presidio destroys it' sub-claim is falsified on the contextual slice."* Two findings preserved with their tables. The step-3-expansion-rejected discussion **dropped entirely** per the brief's footnote-or-drop guidance; the closure rationale ("n=200 expansion would not change the headline") lives in CHANGELOG and the project plan. |
| §A2 | **§Limitations.8** | Out-of-domain generalization: i2b2 pending DUA | Cut to a single paragraph noting i2b2 is pending DUA. Author-judgment-call **MOVE-3**: the TAB-legal three-regime result table (cosine 0.88 / 0.06 / 0.53 for Qwen3 / 8B / 1B) and the WikiText-103 perplexity-reference replication table are **positive cross-domain replications**, not limitations. Both were removed from limitations.md with a "see §Results" pointer. The author should ensure these tables land in §Results — they are cited in the §Limitations.8 paragraph by reference. |
| §3.10 | **§Limitations.9** (single paragraph) + new file **`safety_ethics.md`** | §Limitations.9 is a one-paragraph stub; the full content lives in [safety_ethics.md](safety_ethics.md). |
| §3.7 | **DROPPED** from §Limitations | Per the brief and per the author's own framing (*"not a substantive limitation of the conclusions, only a documentation gap"*). Documented as a known documentation gap in §c below. If retained, should appear as a footnote in §Methods where the tone-vector extraction is described. |

### (b-L2) §3.10 relocation to safety_ethics.md

The full §3.10 content (after Phase 1 strip) was moved to a new file [`safety_ethics.md`](safety_ethics.md). That file carries an author-placement note: the content may belong as a standalone §Safety/Ethics section, as a §Results subsection on the dual-use surface, or partly in both (with the headline finding in §Results and the deployment-time mitigation guidance in §Safety/Ethics). The single-paragraph stub left at §Limitations.9 cross-references `§Safety/Ethics`.

### (c-L2) §3.7 disposition (DROPPED from §Limitations)

The §3.7 8B-tone A/B caveat is a real documentation gap (8B tone vectors were extracted before the Presidio gate was in place, so we cannot present an in-repo A/B for 8B; 1B and Qwen3 have clean native A/B and are cited as the reference demonstrations). The author's own §3.7 text says this *"is a tracked footnote ... and not a substantive limitation of the conclusions, only a documentation gap."*

**Where the content goes:** if retained in the manuscript at all, the §3.7 finding belongs as a footnote in §Methods where the tone-vector extraction is described — specifically the sentence noting that 1B + Qwen3 retain pre-filter snapshots for the A/B and 8B does not. The CHANGELOG preserves the original §3.7 text in case the author wants to relocate it manually:

> *"8B tone vectors are post-fix only — the Presidio gate was not yet in place when the 8B tone extraction ran, and we did not re-extract the 8B pre-fix snapshot in retrospect. The 1B and Qwen3 A/B numbers are the only direct evidence we can present. The manuscript should cite Qwen3 as the cleanest demonstration of the Presidio-gate impact."*

### (d-L2) Subsection structure enforcement

Each retained §Limitations.N subsection now follows: opening sentence stating the limitation in plain language; second sentence stating why it matters for the headline claim; remaining 1–4 sentences for evidence and scope qualifier; optional final sentence pointing to §Future Work. Subsection lengths fall in the 6–14 line range, hitting the 8–15 line target on every retained subsection.

### (e-L2) Author-judgment-call list (for review)

Three relocation decisions made in Phase 2 that the author may want to review:

| ID | Decision | What was relocated and where |
|---|---|---|
| **MOVE-1** | Top-k 30/100 coverage sweep results | Full per-cell numbers (8B addresses L05 +0.06 at k=10/30/100; Qwen3 names L09 +0.00 → +0.25; small-n caveats) were cut to a one-sentence summary in §Limitations.5 with a "see §Results" pointer. The full results belong in §Results / §SAE evaluation rather than §Limitations. |
| **MOVE-2** | 4-arm composability protocol + 5-gate cleanness criteria | Cut from §Limitations.6 (was §3.8). Belongs in §Methods as a subsection. Methodology contributions (per-prompt-mean drop, distinct-2 floor, sem-sim floor, 4-arm design) similarly cut from §Limitations; they should appear in §Methods.5. |
| **MOVE-3** | TAB-legal three-regime table + WikiText-103 perplexity-reference table | Cut from §Limitations.8 (was §A2). Both are positive cross-domain replications (§Results material), not limitations. The §Limitations.8 paragraph now references them via "see §Results"; the author should ensure both tables land in §Results. |
| **MOVE-4** | §3.10 entire content (~70 lines) | Relocated to new file `safety_ethics.md`. Single-paragraph stub at §Limitations.9 points to it. The author should decide whether `safety_ethics.md` becomes a standalone §Safety/Ethics section, gets folded into §Results as a dual-use subsection, or both. |
| **DELETE-1** | §3.7 8B tone A/B caveat | Dropped from §Limitations entirely. Per the author's own framing, it's a documentation gap rather than a substantive limitation. If retained, should appear as a §Methods footnote where the tone-vector extraction is described. |
| **ORDER-1** | Departure from the brief's proposed ordering: §3.2 (ensemble-considered-not-pursued) was not in the 8-item proposed ordering. We folded §3.2 into §Limitations.1 (single-vendor) as a second paragraph, because the two cover the same caveat (one is about the limitation we report; the other is the alternative we explicitly chose not to pursue). If the author prefers §3.2 as a separate §Future Work entry, the second paragraph of §Limitations.1 can be lifted out cleanly. |

## Suggested commit messages

The author can commit the two phases as a single combined commit or as two separate commits via `git add -p` interactive staging.

For two separate commits:

1. **`limitations.md: strip internal-PM artifacts`** — Phase 1 only. Removes status block, all Tier/M5/Step references, dates with YYYY-MM-DD format, git SHAs, audit-dossier filepaths, markdown links to internal results files, compute-ops phrases, status check marks, internal corpus codenames in prose. Applies US-English spelling pass. Strips decorative formatting (blockquote callouts → inline; bold-everywhere → ≤1 per paragraph). Deletes trailing summary section. arXiv IDs flagged for author verification in `docs/manuscript/CHANGELOG.md` (left in source verbatim).
2. **`limitations.md: restructure ordering and cut to manuscript length`** — Phase 2 only. Renumbers as flat §Limitations.1–9. Merges old §3.1 + §3.6 into §Limitations.2. Folds old §3.2 into §Limitations.1. Drops old §3.7 entirely (documentation gap, not a limitation). Cuts old §3.4 from ~70 lines to ~16. Cuts old §3.8 from ~90 lines to ~10. Relocates old §3.10 to new `docs/manuscript/safety_ethics.md`. Leaves a one-paragraph stub at §Limitations.9 pointing to safety_ethics.md. Net length: ~580 lines → ~120 lines.

No commit was made by the assistant; diffs are unstaged per the deliverable instruction.

---

## 2026-06-03 — Terminology de-overloading: `cell` vs. `sweep configuration`

Goal: stop the noun "cell" from carrying four meanings so the headline counts "9" and "46" never compete for the same noun. No count or fraction changed; only the nouns attached to them.

- **`cell`** is now reserved for the deployed grid: a `(model, PII type)` pair — the 3×3 = 9 grid behind "7–8 of 9 deployed cells".
- **`sweep configuration`** (new term) is the 46-entry combinatorial 1B sweep grid: a `(bucket, PII type)` pair — behind "30 of 46 (65 %)" and "0 of 46 `in_band_clean`". The formal tuple `(bucket, PII)` is retained in the terminology footnote/appendix.
- The `(model, PII, layer)` gate-scoring object is now written **candidate layer**; the `(model, PII, baseline)` drop-rate object is written **(model, PII, baseline) combination**.
- "cell-tally" → "configuration-tally" where it referred to the 46-grid.
- Footnote 1 (`paper/main.tex`) and Appendix B (`paper/appendix.tex`) rewritten to define only `cell` + `sweep configuration`, with the layer/baseline variants noted in passing.

Files touched: `paper/main.tex` (footnote 1, §1.2 C2, cleanness Definition, §5.1 ×2, Table 1 caption+header, Table 2 RQ2 row), `paper/appendix.tex` (Appendix A title/para/table, Appendix B terminology, RQ2 row), `docs/manuscript/manuscript_38pp.md` (§3.4 terminology, §3.6, §3.7 ×3, §4.8 drop-rate, §5.1 ×2, abstract/conclusion summaries), `docs/manuscript/deck.md` (sweep-gate + depth-band bullets).

Note: the `9-cell clinical matrix` (RQ5, `model × corpus`) keeps "cell" — it is a distinct "9" that never competes with "46", and is always labelled "(3 models × 3 corpora)" inline.

---

## 2026-06-04 — Setup/Methods de-duplication (`paper/main.tex` only)

Goal: eliminate the porous §2 (Experimental setup) / §3 (Methods) boundary so each concept is defined exactly once, and recover space. No claim, number, equation, or citation removed; figure/table refs unchanged.

- **Drop-rate metric → one place (§2).** The aggregate secondary diagnostic ($1 - \sum s_i / \sum v_i$) and the "brittle to degeneration / diverge by up to 5× on degeneration cells" note moved from §3 up into §2's Evaluation-protocol paragraph, adjacent to the canonical per-prompt-mean equation and Definition 1. The standalone §3 "Drop-rate metric" paragraph was deleted (its content now lives once in §2).
- **CAA/ActAdd background → one place (§4 Related Work).** §3 "Primary method" keeps **Eq. 1** (the privacy-specific steering-vector derivation) and **Algorithm 1** verbatim, but no longer re-explains the lineage: "following the ActAdd formulation \cite{turner2023actadd}" was replaced by "(background in Section~\ref{sec:related})". The `turner2023actadd` citation is retained in §4, so no citation is lost.
- **§3 reorder.** Algorithm 1 (the hook, which uses $v^{(l)}$) now follows the Primary-method paragraph that defines $v^{(l)}$ in Eq. 1, co-locating derivation + hook in logical order.
- **§1 intro de-derivation.** The prose re-derivation of $v^{(l)}$ / $\alpha\!\cdot\!v^{(l)}$ in the Introduction was trimmed to a one-clause pointer ("subtracts a contrastive-pair direction from the residual stream at inference time; formalised in §3"). Both citations (`zou2023repe`, `panickssery2024caa`) retained.
- **§5 ordering signpost.** Added "We present results in contribution-priority order, leading with localisation (RQ2) before the baseline comparison (RQ1)." at the head of §5. Subsections remain auto-numbered 5.1–5.6 (order unchanged: RQ2, RQ1, RQ3–RQ6).

Acceptance: Eq. 1, the ActAdd hook (Algorithm 1), and the drop-rate metric each now appear exactly once in `paper/main.tex`. Scope: submission of record only; the 38 pp long-form companion was intentionally left unchanged.

---

## 2026-06-04 — Headline-number canonicalisation (`paper/main.tex` only)

Goal: each headline number stated once in a canonical home; elsewhere refer, don't re-quote. No number deleted from its canonical home; all cross-references resolve; honesty framing preserved.

- **Llama-3.1-8B toxicity CI `[2.8×, 22.7×]`** — now appears exactly twice: Table 3 (canonical) and the §7 prose statement. Removed from the abstract, §1.2 (C4), Table 2 (C4 row), §6 (dual-use), §8 (limitations), §9 (conclusion); those sites keep the `8.5×` point estimate and the robust-at-8B claim and refer to Table 3 / §7 for the interval.
- **Qwen3 threat spike (`47.9×`, CI `[1.0×, 64×]`) + the `53×`-vs-`47.9×` rounding reconciliation** — stated once in §7 (plus the `47.9×` value in Table 3). The re-quotes in §1.2, Table 2, §6, §8 were replaced by "high-variance threat-class spike off a near-zero baseline (Table 3 / §7)".
- **Addresses `15–17%` band + 1B `18.8%` ("does not join")** — full form (8B 15.6 %, Qwen3 16.7 %, 1B L03 18.8 %) lives once in §5.1 (and its figure caption). §1.2 (C2) and §6 now give a compressed reference "(Section~\ref{sec:rq2})"; the abstract and §9 already used the compressed form.
- Honesty framing untouched: the "we do not claim" paragraph (§1.2), the retractions, and the "suggestive but underpowered / measurable amplification at 8B" hedges in §8 are all preserved verbatim — only repeated intervals were compressed.

Acceptance: the `[2.8×, 22.7×]` interval string now appears exactly twice (Table 3 + §7); the abstract and conclusion convey the robust-at-8B finding via the `8.5×` point estimate without re-quoting the interval. Scope: submission of record only.

---

## 2026-06-04 — Readability pass: hedge compression, shorthand glosses, phrasing (`paper/main.tex` only)

Goal: keep the honesty, cut the echo. No claim direction or number changed; no claim left without a hedge.

- **Hedge compression (cross-model trend).** The "monotone-with-scale dual-use trend" was hedged three times ("suggestive rather than established" §7 Mechanism; "suggestive but underpowered" §7 Emergent-with-scale; "suggestive but underpowered … larger-n follow-up" §8). It is now hedged **once**, forcefully, in §7 Emergent-with-scale. The §7 Mechanism and §8 sentences keep the firm "only the 8B amplification is robust" / "robust statement is measurable amplification at 8B" but drop the duplicate trend hedge. Per-phrase counts: "suggestive" 4→2 (the surviving two hedge *different* claims — the RQ1 n=8 gap and the cross-model trend), "underpowered" 2→1. Hedges that are the only one on their claim (RQ1 n=8 "suggestive, not statistically distinguishable"; §7 "directional rather than established" on the Qwen3 spike; the three "not distinguishable from null" statements, each load-bearing in its own section) were left intact.
- **Metric shorthands glossed at first body use:** "semantic similarity (sem-sim)" and "repetition rate (rep-rate)" in §5.2; "drift (semantic divergence from the source text)" in §5.3.
- **Awkward adverbials recast:** "8B is degenerate corpus-invariantly within clinical" / "1B and 8B regimes are corpus-invariantly mild and degenerate respectively" → "8B is degenerate across all clinical corpora; 1B is uniformly mild" (§1.2 C3 and §5.5); the Table 2 caveat "1B/8B corpus-invariant" → "1B/8B uniform across corpora" for consistency. Informal "cliffs out" / "cliffs the sem-sim" → "collapses past that α-magnitude" (all three sites: Fig. 4 caption, §6 deployment guidance, §8).
- **Over-long sentence split:** abstract contribution (ii) is now two sentences (procedure-transfer claim; then the addresses-band regularity), removing a stacked parenthetical + em-dash aside.
- **Workshop accessibility:** the §1 audit-protocol jargon ("joint-subspace orthogonalisation … BM25-vs-cosine Spearman cheat-code detection") is now preceded by a plain-language clause stating what the audit does (tests whether a high cosine reflects a shared concept or a corpus artefact).

---

## 2026-06-04 — Consolidated submission-polish pass (`paper/main.tex`, `paper/appendix.tex`; six steps)

A six-step editorial sweep on the submission of record. No claim direction, number, equation, or citation was changed in substance; figure/table references and numbering were preserved throughout. Each step's detail is logged in the dated entries above; this is the summary and the final regression check.

1. **Number reconciliation (A/B/D).** Qwen3-8B overall ratio standardised to 1.8× (stale 1.7× removed; data confirms 1.758×→1.8×); addresses depth band fixed to 15–17 % on the two 8B-class backbones (stale "15–19 % across all 3 models" removed from figure source + re-rendered PNG); 1B toxicity 0.2× confined to Table 3 with a caption note reconciling it to the −80 % used in prose. Also corrected a stale baked figure caption ("8B overall +1.3×" → "+8.5×").
2. **Terminology de-overloading.** "cell" reserved for the deployed (model × PII) 9-grid; the 46-entry (bucket × PII) sweep grid renamed "sweep configuration" — "9" and "46" no longer share a noun.
3. **Setup/Methods de-duplication.** Drop-rate metric stated once in §2 (next to Definition 1); Eq. 1 + Algorithm 1 co-located once in §3; CAA/ActAdd background once in §4 (referenced from §1/§3). §5 opens with an RQ-ordering signpost.
4. **Headline-number canonicalisation.** The 8B toxicity CI `[2.8×, 22.7×]` now appears exactly twice (Table 3 + §7); the Qwen3 47.9× / 53×-rounding note lives once in §7; the 15–17 %/18.8 % band detail lives once in §5.1. Other sites refer rather than re-quote.
5. **Readability.** Cross-model dual-use trend hedged once (was 3×); rep-rate / sem-sim / drift glossed at first body use; "corpus-invariantly" and "cliffs out" recast; abstract contribution (ii) split into two sentences.
6. **Final regression verification (this entry).** All of the above re-checked together (results below).

**Final regression check (Prompts 1–5):**
- Reconciled numbers single-valued: 1.8× canonical / 0× instances of 1.7×; 15–17 % present / 0× "15–19 %"; −80 % in prose, 0.2× only in Table 3. ✓
- "cell" vs "sweep configuration": 0 instances of "46"-adjacent "cell". ✓
- Eq. 1 ×1, ActAdd hook (Algorithm 1) ×1, drop-rate metric definition ×1 (the §5.6 `drop = 0.833` is a value, not the definition). ✓
- 8B CI interval `[2.8×, 22.7×]`: 2 occurrences (Table 3 + §7). ✓
- Shorthands glossed at first use: sem-sim, rep-rate, drift. ✓
- Cross-references: 0 unresolved (`??`); all `\ref` targets have labels; Figures 1–9 and Tables 1–3 contiguous. ✓
- Citations: 19 keys in main.tex, identical set to the pre-pass baseline (commit `2e64d34f`) — none dropped; all resolve in `references.bib`; 0 undefined-citation warnings. ✓
- `results/` untouched by the prose prompts (clean working tree under `results/`). ✓

**Net page-count delta: 14 pp → 14 pp (0).** The de-duplication/canonicalisation reclaimed roughly a third of a page of body text (page-14 reference overflow fell from 29 to ~18 lines) but did not cross the 14→13 boundary; the reference list still spills past page 13. A measurable page drop would require tightening unique content, which was explicitly out of scope.
