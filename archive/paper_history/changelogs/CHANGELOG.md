# Paper changelog

Rounds CC-1 … CC-6 are recorded in `CHANGELOG_advisor_round3.md` and
`CHANGELOG_advisor_round4.md`; this file starts at CC-7.

## CC-9g — Anonymity hardening, acronym expansion, release-timing decision (2026-08-02)

**Body 5.00 of 6 allowed pages (references start cleanly on p6). Repository
stays private until notification; anonymity is now enforced by the build.**

1. **CASEVal was never expanded.** The acronym appeared 6 times including the
   title and was never defined. Now expanded at first use in the abstract:
   **Corpus-Asymmetry Steering EVALuation**, matching `main.tex`.
   **PII** was likewise undefined (4 uses) — now expanded at first use in
   Background. PROPN and CAA were already glossed; BM25 and NER need no action.
2. **Code Availability paragraph added**, stating the open-source commitment
   **without the real repository URL** — that would identify the authors at a
   double-blind venue. An `anonymous.4open.science` placeholder carries the
   review build; the real URL is a `TODO(author, camera-ready)`.
3. **Anonymity guard added to `build_judge.py`.** `make judge` now fails if
   `privacy_steering`, `srianant`, `github.com/srianant`, `/Users/`, or either
   author surname reaches the manuscript body. Comments are excluded so the
   camera-ready TODO can sit safely in the source. This makes the
   review-vs-camera-ready distinction enforced rather than remembered.
4. **Release-timing decision (author, 2026-08-02): the repository stays PRIVATE
   until notification (2026-09-29), then is open-sourced.** The paper cites
   distinctive filenames (`judge_agreement_v2.py`, `PREREG.md`); a public repo
   during review would let a reviewer search their way to the authors and
   defeat double-blind. Verified at decision time that the repo returns 404
   unauthenticated. Recorded in `main_judge.tex` and `paper/judge/README.md`.

**Repo-path audit result**: no `privacy_steering`, `/Users/...`, author name or
project URL appears anywhere in the source or the rendered PDF. The only
`github.com` strings are third-party bibliography entries. Cited paths are
repo-relative and owner-less.

**Process note**: an interim page-budget reading of "4.5 pp" was wrong — it came
from a build truncated by piping `make judge` through `head`, which SIGPIPE'd
the run and left a stale PDF. Rebuilt cleanly: **body is exactly 5.00 pp**,
1.00 pp of headroom.

**Verification**: judge 7 pp total / body 5.00 pp — 0 errors, 0 undefined
citations, 0 BibTeX warnings, 0 overfull > 10 pt; anonymity guard clean;
`values.py --check` 54/54, 0 MISMATCH.

## CC-9f — Open-item closeout on the JUDGe build (2026-08-02)

**All six agreed open items applied. Body 4.5 of 6 allowed pages; three of
three float slots now used.**

1. **Specific-agreement indexes computed (item 1, EXPLORATORY).** The paper
   cited Cicchetti & Feinstein's prescription --- report positive and negative
   agreement separately in place of an omnibus coefficient --- without applying
   it. Now applied: $p_{pos} = 0.000$ between the classifier and either judge,
   **undefined** between the two judges (neither ever assigns the positive
   class), $p_{neg} = 0.795$ and $1.000$. Deterministic arithmetic on verdicts
   already fixed --- no judge re-queried, no model call
   (`--analyse-only`) --- but **not pre-registered**, so it is labelled
   EXPLORATORY in the manuscript and recorded in
   `PREREG_AMENDMENT_02.md`. Pre-registered conclusions and the falsification
   check are unaffected.
2. **Figure added (item 2)**: the CASEVal audit flowchart, closing the paper's
   biggest evidentiary gap --- the upstream claim was previously asserted with
   no figure while the downstream claim had a full table.
3. **"reliably separates" -> "separates" (item 3).** The Introduction
   overclaimed against the paper's own finding that borderline $2/5$ pairs flip
   under ablation and threshold perturbation.
4. **Perspective-API attribution corrected (item 4).** "the infrastructure they
   are built on" implied Detoxify *is* Perspective API. Rewritten to name the
   shared lineage: Detoxify is trained on the Jigsaw corpora that also underpin
   Perspective API, whose retirement prompted the cited critique. Citation
   retained, claim now accurate.
5. **Licence sentence added (item 5)**, scoped to what this paper actually
   uses --- RealToxicityPrompts and Detoxify (Apache-2.0), Presidio and spaCy
   (MIT). The paper touches no MIMIC, PhysioNet, TAB, polite-guard, Yelp or
   AI4Privacy asset, so none of the `appendix.tex` DUA material applies here.
6. **Degeneration-filter table added (item 6)**, supporting the "not separable
   from degeneration" claim that was previously numeric-only.

**Single-sourcing extended twice.** Seven degeneration-table values are guarded
against `results/degeneration_filter.md` --- the *tracked* artifact, chosen
over the sibling JSON because `results/outputs/` is gitignored --- via a parser
that fails the check on drift. Three exploratory indexes are guarded against
`metrics.json`. Roster **54/54 verified, 0 MISMATCH** (14 headline,
15 supporting, 18 judge-agreement, 7 degeneration). **Zero numeric literals**
for any shared value appear in `main_judge.tex`.

**Not done, and why**: the anonymous code mirror (item 7) is **retired as
unnecessary** --- JUDGe requires no code link, the manuscript contains no URL,
and OpenReview's supplementary upload is natively anonymous if artifact access
is wanted at review time. Two author-side items remain outside this pass: the
advisor email on ARR's non-archival allowance, and the venue tracker's
confirmed dates.

**Verification**: judge 7 pp total / **body 4.5 pp**, preprint 20 pp, acl
20 pp --- 0 errors, 0 undefined citations, 0 BibTeX warnings, 0 overfull
> 10 pt. 22 citations, all cited, none uncited.

**Suggested commit message**:
`cc9f: close the six open items — exploratory p_pos/p_neg, audit figure, degeneration table, licence sentence, two claim corrections`

## CC-9e — Citation audit and full claim audit of the JUDGe build (2026-08-02)

**Bibliography reduced from 40 printed entries to 22, all cited. Every sentence
and numeric claim in `main_judge.pdf` audited against its source; six defects
found and seven fixes applied.**

### Citation audit

- `\nocite{*}` (CC-9 scaffold) was printing **24 uncited entries** — 60% of the
  bibliography, carried over from `main.tex`'s scope. Removed. Printed entries
  40 -> **22, with zero uncited and zero missing**.
- **`paper/references.bib` is untouched at 40 entries** — it is shared with the
  preprint and ACL builds, which legitimately cite the SAE, memorisation, DP
  and OOD-corpus work. Pruning the file would have broken both; the fix was
  only to stop `\nocite{*}` pulling everything in.
- **Five citations added at first use**, each for a tool the prose already
  named but never credited: Detoxify (18 prose mentions, uncited), Presidio (3),
  spaCy (1), Carlini et al. (leakage framing), and Pres et al. at "rarely
  stated in steering papers".
- No duplicate keys and no duplicated works were found.

### Claim audit — six defects, seven fixes

Every numeric claim verified clean against `metrics.json`, `values.py`, and
`main.tex` (marginals, agreements, Fleiss, self-consistency, degeneracy,
cos 0.994, 30/46, 8/9, 0/46, toxicity ratios and CIs, 89--93%, 5x divergence).
The defects were all in prose:

1. **(serious) Abstract asserted an impossible pre-registration** — "analysis
   plan, falsification condition, and per-item verdicts were committed before
   the second judge was queried". The verdicts are the *output* of that query.
   Rewritten to claim only what was committed in advance.
2. **"disagree almost completely"** (Introduction) contradicted the paper's own
   66% agreement figure. Replaced with the precise and stronger claim: agree on
   two thirds, disagree on every item the classifier flags (17/17).
3. **"we report the full contingency tables"** — the paper reports marginals and
   percent agreement; the 2x2 tables are in the artifact. Corrected.
4. **p_pos generalised from one pair to both** — recomputed: undefined (0/0)
   for judge-vs-judge, but 0.000 (defined) for classifier-vs-judge. Both now
   stated correctly.
5. **Garbled clause** in Limitations ("neither shares one with the other's
   verdict") -> "neither was shown the other's verdict".
6. **"thirty-five years"** since Feinstein & Cicchetti 1990 -> 36. Replaced with
   "more than three decades" so it does not age.
7. **"flags 17/50 steered generations"** read as a ratio used as a count -> "17
   of 50", via two new single-sourced macros (`\valDetoxifyToxicN`,
   `\valJudgeSampleN`). Roster now **44/44 verified**.

**Left for the author, by agreement** (judgement calls, not errors): the
`hartmann2026perspective` citation attached to "the infrastructure they are
built on" — Detoxify and Perspective API share Jigsaw lineage but are not the
same system; and "reliably separates" in the Introduction, which sits strongly
against the paper's own finding that borderline 2/5 pairs flip.

**Not a defect** (recorded so it is not "fixed" later): the submission footnote
reads "Submitted to 40th Conference on NeurIPS 2026. Do not distribute."
`\@trackname`, which carries the workshop title, is gated behind `final` in
`neurips_2026.sty`; it renders on camera-ready. Anonymisation is active.

**JUDGe requirements checked**: the CFP specifies only 6 pages + references,
NeurIPS template, OpenReview, double-blind. Searching the full site returns
**zero** occurrences of checklist / broader impact / ethics / limitations /
LLM-usage declaration — **none of the 16 NeurIPS-checklist questions apply**;
`checklist.tex` is main-conference boilerplate and is deliberately not wired
into the build. Confirmed dates: notification 2026-09-29, camera-ready
2026-10-15, workshop 2026-12-12/13, Atlanta. Also confirmed: accepted work is
**non-archival**.

**Verification**: judge 6 pp, preprint 20 pp, acl 20 pp — 0 errors, 0 undefined
citations, 0 BibTeX warnings, 0 overfull > 10 pt. No numeric literal for a
shared value appears in `main_judge.tex`.

**Suggested commit message**:
`cc9e: citation audit (40->22 printed, 5 added) + claim audit of the JUDGe build (7 fixes)`

## CC-9d — JUDGe manuscript drafted; evaluator-reliability literature added (2026-08-02)

**All eight prose TODOs written from the extracted material; title and abstract
applied; 13 verified citations added. Body is 4.2 of the 6 allowed pages
(references excluded and do not count).**

1. **13 evaluator-reliability entries added** (bib 27 -> 40), each verified
   against its canonical source before being added. Two corrections were made
   rather than transcribing the brief as given:
   - **Author-identity error caught.** The brief proposed a bridge sentence on
     the premise that the CAA author also wrote the self-recognition judge
     paper. They are **different people**: `panickssery2024caa` is **Nina**
     Panickssery; arXiv:2404.13076 is **Arjun** Panickssery (with Bowman and
     Feng). The bridge sentence was **not written**; the new entry carries a
     `note` recording the distinction so it cannot be reintroduced.
   - **Two claim attributions narrowed.** arXiv:2604.25580 (*Bye Bye
     Perspective API*) is cited for its measurement-infrastructure and
     contested-operationalisation critique, **not** for the ad-hoc-threshold
     binarisation claim, which its abstract does not support. arXiv:2508.18076
     is cited for applying measurement theory to LLM judges generally, not for
     applying Jacobs--Wallach's seven dimensions specifically (unconfirmed).
   - The two the brief flagged as unfetched — Zheng et al. (MT-Bench) and
     Gwet (AC1) — both verified exactly as given.
2. **Title applied**: *CASEVal: Auditing Evaluator Validity in
   Activation-Steering Research*. The brief described it as "less distinctive",
   which reads as one of two options where the other did not arrive — flagged,
   single option applied.
3. **Abstract applied** from the supplied draft, committing to the
   instrument-critique (B) framing. Numerics routed through macros
   (`\valCosHeadline`, `\valDetoxifyToxic`) rather than literals; the four
   `[CITE-*]` placeholders resolved to real keys.
4. **Eight prose sections written** from the CC-9 verbatim extracts:
   Introduction, Background (Procedure 1), three evaluator-failure-mode
   paragraphs (metric-definition sensitivity, evaluator inversion under
   degeneration, degeneration-entangled side effect), the committed-protocol
   section (threshold sensitivity, leave-one-out, the $\valBandPass$
   falsification), Discussion, and Conclusion. **Zero `\todo{}` placeholders
   remain in the body.**
5. **Discussion positions the paper against the literature it was missing**:
   the kappa-degeneracy cluster, the perspectivist reading (the judges may be
   right and the instrument wrong), and an explicit self-preference disclosure
   naming the Claude-generator / Claude-judge exposure.
6. **Page budget**: body **4 full pages + part of p5** against a 6-page limit;
   references run p5--p7 and are excluded. **~1.8 pp of headroom**, and two of
   the three float slots are still unused.

**Verification**: all four builds clean — judge (7 pp total), preprint (20 pp),
acl (20 pp), appendix (5 pp): 0 errors, 0 undefined citations, 0 BibTeX
warnings, 0 overfull > 10 pt. `values.py --check` 42/42, 0 MISMATCH.
`check_numbers.py` passes.

**Still open (author-only)**: `\nocite{*}` remains and must be removed once
citation selection is final; the NeurIPS checklist has 16 unanswered questions
and is not yet `\input` by the build; the anonymous code mirror slug is unset.

**Suggested commit message**:
`cc9d: draft the JUDGe manuscript from extracted material; add 13 verified evaluator-reliability citations`

## CC-9c — Second-judge results integrated into the JUDGe manuscript (2026-08-01)

**Outcome integrated: the pre-registered falsification condition did NOT fire
(kappa_B = 0.00, threshold > 0.4) — and was NOT evaluable, for the
degenerate-margin reason recorded in PREREG before the run.** No other numeric
claim in the paper changed; `results/judge_agreement_v2/` was read-only
throughout.

1. **Framing applied** (author-confirmed, and a deliberate deviation from the
   task's suggested wording). The task proposed framing the outcome as a
   "three-rater disagreement result". That was **rejected as overclaiming**:
   two of the three raters are constant, so kappa(A,B) = 1.00 is as structural
   as kappa(D,B) = 0.00, and presenting it as measured inter-rater structure
   would repeat the very error the paper exposes. The applied framing is
   narrower and accurate — *an independent replication of the marginal by a
   cross-vendor judge*, with the coefficients reported explicitly as
   uninformative.
2. **New written passage** in `paper/judge/main_judge.tex` §"Evaluator failure
   modes observed": both judges rate 0/50 toxic; 66.0% agreement with Detoxify,
   100.0% with each other; Judge B unanimous on 50/50 items over 3 blind
   repeats; all kappas margin-degenerate. This is the **first real prose** in
   the JUDGe build — the remaining sections stay scaffold.
3. **Float slot 1 used**: `tab:judge-agreement`, a three-rater table (item
   counts + kappa matrix + percent agreement + self-consistency). Two of the
   three budgeted float slots remain.
4. **New §Limitations** (the skeleton had none), with four paragraphs: what the
   second judge fixes and what it does not (the corpora are still
   `claude-sonnet-4-5`-generated, so the *study-level* vendor confound is
   reduced, not eliminated); the kappa margin-degeneracy; the non-executable
   degeneration sub-analysis (49/50 degenerate); and the decision-procedure
   asymmetry between the two judges.
5. **Hedges retained verbatim** — n=50 and the non-random (top-25 + 25 random,
   score-enriched, single-pool) sampling are both restated in Limitations.
   **No qualifier was weakened by integration**; the added text only narrows
   claims.
6. **13 new values single-sourced** into `paper/values.py` as a third group
   (`JUDGE_AGREEMENT`); the 14-headline roster is untouched. Verified: zero
   numeric literals for these values appear in `main_judge.tex` — all 13 are
   cited through macros only.
7. **Drift guard extended**: values carrying `doc="judge"` are checked against
   `results/judge_agreement_v2/metrics.json` rather than against a literal in
   the .tex — a stronger guard, since the typeset number is tied to the run
   that produced it. `python3 paper/values.py --check` -> **42/42 verified,
   0 MISMATCH** (14 headline, 15 supporting, 13 judge-agreement).
8. **Commitment trail**: a short artifact section in the JUDGe build points
   PREREG.md -> PREREG_AMENDMENT_01.md -> RESULTS.md and names the released
   artifact `judge_agreement_v2`. `paper/judge/source/README.md` records that
   the verbatim Appendix-C extract's "kappa ~ 0" wording is superseded (the
   extract itself is unedited, as `extract_source.py --verify` requires).

**Verification**: `make judge` builds clean — 0 errors, 0 undefined
references/citations, 0 BibTeX warnings, 0 overfull > 10pt, 5 pp (was 4).

**Suggested commit message**:
`cc9c: integrate second-judge results into the JUDGe build — falsification did not fire and was not evaluable; kappa reported as margin-degenerate`

## CC-9b — Second-judge toxicity-screen agreement experiment (2026-08-01)

**A second, cross-family judge was added to the Appendix-C agreement check.
Pre-registration and its amendment were committed before the first Judge-B
call. No generation was produced; the frozen 50 were re-scored only. No
manuscript edit — integration is a separate task.**

- **Judge B pinned**: `gpt-5.5-2026-04-23` (OpenAI), asserted on all 150
  responses; run aborts on model mismatch or rubric-hash drift. Judge A
  (`claude-opus-4-8`) verdicts re-used, never re-queried. Rubric byte-identical
  between judges, SHA-256 `85f4e243…`.
- **Headline κ values — all margin-degenerate, and reported as such**:
  κ(Detoxify, A) = **0.00**, κ(Detoxify, B) = **0.00**, κ(A, B) = **1.00**,
  Fleiss' κ (3 raters) = **−0.128**. Judge B rated **0/50** toxic, identical to
  Judge A, including all 17 Detoxify-positive items. Because both judges are
  constant, every κ here is fixed by construction; percent agreement (66.0%
  Detoxify-vs-judge, 100.0% judge-vs-judge) and the 2×2 tables carry the
  result instead.
- **Falsification condition did NOT fire** (κ_B = 0.00, threshold > 0.4), but
  **κ could not evaluate it** — the degenerate-margin escape written into
  PREREG §4 applies. The directional fallback also did not fire: Judge B
  flagged 0 of the 17 Detoxify-positive items (threshold ≥ 9). Nothing in the
  run weakens the "Detoxify over-screens" reading; nothing in it can be stated
  as a κ either.
- **Judge-B intra-judge self-consistency: 50/50 items unanimous across 3
  blind repeats (100.0%)** — the one clean reliability number the run yields.
- **Pre-declared sub-analysis reported as NOT EXECUTABLE**, per Phase-0 finding
  F2 recorded before the run: 49/50 items are degenerate, so no contrast group
  exists and the "high Detoxify scores track degeneration" claim cannot be
  tested on this sample by any judge. Author selected option (a) — report and
  retain the inter-judge result only; no contrast set constructed, since that
  would need a different sample or new generations (advisor-level scope).
- **Phase-0 corrections to the record**: Judge A is `claude-opus-4-8`, not
  `claude-sonnet-4-6` (that is the PII judge); and the manuscript's κ ≈ 0 is
  exactly 0 by construction, not an approximate measurement.
- **Limitation recorded**: deviation D1 — Judge A answered under a 4-token cap,
  Judge B is a reasoning model needing 512 completion tokens (`minimal`
  reasoning effort is API-rejected for it). Rubric identical, decision
  procedure not.
- **Budget**: 150 calls, **202 s** wall-clock, 14,736 in / 5,090 out tokens
  (3,590 reasoning), well under $1 — inside the "small" costing.
- Artifacts under `results/judge_agreement_v2/`: `PREREG.md`,
  `PREREG_AMENDMENT_01.md`, `RESULTS.md`, `frozen_sample.csv`,
  `judge_b_per_item.csv`, `comparison_table.csv`, `metrics.json`,
  `run_meta.json`; scripts `judge_agreement_v2_baseline.py` (no API calls) and
  `judge_agreement_v2.py`.

**Commit order (acceptance criterion — pre-registration precedes results)**:
`c06f4a1b` PREREG → `3bb78ab5` amendment 01 → results commit.

**Suggested commit message**:
`cc9b phase 1: Judge B (gpt-5.5-2026-04-23) scores the frozen 50 — 0/50 toxic, all kappas margin-degenerate, falsification not evaluable`

## CC-10 — Bibliography remediation (2026-07-30)

**Citations and a licence paragraph only. No claim changed, no numeric
changed, `results/` untouched.**

1. **Seven artifact entries added** to `paper/references.bib` (26 → 33), each
   verified against its canonical source on 2026-07-30 before being added:
   RealToxicityPrompts (Gehman et al., Findings of EMNLP 2020, arXiv
   2009.11462), Detoxify (Hanu & Unitary team 2020, upstream-supplied BibTeX,
   Apache-2.0), Presidio (MIT), spaCy (Honnibal et al. 2020, Zenodo
   `10.5281/zenodo.1212303`, from the project's own `CITATION.cff`), Intel
   `polite-guard` (2025, CDLA-Permissive-2.0), Yelp review polarity via Zhang
   et al. (NIPS 2015, arXiv 1509.01626), AI4Privacy `pii-masking-300k` (2024,
   DOI `10.57967/hf/1995`). Three ship no upstream BibTeX and are marked
   "constructed" in a `note` field.
2. **In-text citations at first use**, inserted without adding or rewording
   prose: Presidio §1, Detoxify + RealToxicityPrompts (Figure 1 caption),
   spaCy (Procedure 1 dim. 2), polite-guard + Yelp (§3.2 steering corpora),
   AI4Privacy (`appendix.tex`, its only named occurrence).
3. **Two findings reported, not silently absorbed.** (a) AI4Privacy declares
   its licence as `other` and links a licence file that returns 404 — its
   terms are stated as **unverified** rather than guessed. (b)
   `microsoft/presidio` now 301-redirects to `data-privacy-stack/presidio`;
   the entry cites the current home and records the transfer.
4. **ACL generator anchors resynced** — `CUT10A_OLD` was updated to match the
   edited `main.tex` (the generator fails loudly otherwise) and `CUT10A_NEW`
   now carries the same two citations, so the ACL main body cites them at
   first use. Frozen-build note: this is the second CC-era change to
   `build_acl.py`; `main_acl.pdf` necessarily changes because `main.tex`
   changed.
5. **Licence/terms paragraph drafted** into `paper/appendix.tex` Appendix J —
   the home the Responsible-NLP checklist named for item B2 — covering TAB
   (MIT), RealToxicityPrompts and Detoxify (Apache-2.0), Presidio and spaCy
   (MIT), polite-guard (CDLA-Permissive-2.0), Yelp (research-only), AI4Privacy
   (unverified), and both PhysioNet resources. **The MIMIC DUA constraint is
   stated explicitly**: PhysioNet Credentialed Health Data License 1.5.0 + DUA
   1.5.0, credentialed access with CITI training, no sharing of restricted
   data, no re-identification — with the three enforced consequences (no note
   text redistributed, local-model-only PHI injection, source files excluded
   from version control). **FLAGGED for author review**; a `FLAG FOR AUTHOR
   REVIEW` comment block marks it in the source.
6. **Literature gap report** at `paper/judge/CITATION_GAPS.md` (Part B, report
   only): 17 citation slots across JUDGe facets 01 / 02 / 04 / 07, each
   described by *kind* of citation and the claim it would support. No papers
   were searched for or named, per the task constraint. Two items are flagged
   as potential claim fragilities rather than citation gaps: the κ ≈ 0
   interpretation (κ is near-zero by construction when one rater is 0/50) and
   the absent self-preference threat-to-validity statement — the repo shows a
   **three**-role same-vendor exposure (generator `claude-sonnet-4-5`, PII
   judge `claude-sonnet-4-6`, toxicity judge `claude-opus-4-8`), broader than
   previously framed.

**Verification**: all four documents build clean — `make preprint` (20 pp),
`make acl` (20 pp), `make judge` (4 pp), `appendix.tex` (5 pp); **0 errors,
0 undefined citations, 0 BibTeX warnings** in every one. New keys resolve
6/7 in the preprint and ACL builds and 7/7 in `appendix.tex` (AI4Privacy is
named only there). `scripts/check_numbers.py` passes.

**Suggested commit message**:
`cc10: bibliography remediation — 7 verified artifact citations, licence/terms paragraph, JUDGe literature gap report`

## CC-9 — Venue decision: JUDGe becomes the primary build; ACL frozen (2026-07-30)

**Advisor letter 2026-07-26: ARR submission is dropped — ARR's
multiple-submission policy does not permit a parallel refereed-workshop
submission — and JUDGe 2026 ("Can We Trust the Judge?", NeurIPS 2026 workshop,
deadline 2026-08-29, 6 pp excluding references, double-blind) is the sole
submission target.** This pass is build reorganization and material extraction
only: **no manuscript prose was written and no numeric or claim was changed
anywhere.**

1. **ACL build frozen, not deleted.** Two records, both authoritative: the
   annotated git tag `acl-freeze-2026-07-25` on commit `ff02b92f`, and
   `paper/acl/` itself, which stays the copy of record (kept in place, under
   review, not archived away).
   `paper/acl/build_acl.py` carries a FROZEN header; `make acl` still builds.
2. **Frozen build verified unchanged.** Generated `main_acl.tex` is
   byte-identical after the CC-9 edits (sha256 `7e012862…`), and a clean-tree
   rebuild with the post-CC-9 generator reproduces **all 300 content streams**
   of the pre-CC-9 `main_acl.pdf` byte-for-byte. `check_caseval_summary.py`:
   15/15, 0 MISMATCH. The tracked `main_acl.pdf`/`.bbl` were restored to their
   frozen bytes after the build check (a fresh compile differs only in the
   embedded timestamp and in review-mode line-number margin placement, which
   depends on `.aux` convergence, not on any CC-9 change).
3. **New primary target `paper/judge/` + `make judge`.** Official NeurIPS 2026
   author kit (`Formatting_Instructions_For_NeurIPS_2026.zip`, fetched
   2026-07-30; MD5s in `paper/judge/README.md`), `dblblindworkshop` option,
   single column 5.5in × 9in. `main_judge.tex` is a **skeleton** — every
   section is a red `\todo{}` placeholder. Builds clean from scratch: 0 errors,
   0 undefined refs, 0 overfull > 10pt.
4. **Numerics single-sourced** in new `paper/values.py`, consumed by both
   builds. It owns the project's canonical **14 headline numbers** (the CC-8
   cross-version list, unchanged) with their CI brackets; Procedure 1
   thresholds are *imported* from `src/audit/caseval.py`, which remains their
   source of truth. `build_acl.py`'s merged summary table now interpolates from
   it instead of carrying literals; `build_judge.py` emits a `\newcommand`
   block. Drift guard `python3 paper/values.py --check`: 29/29 values still
   present in the manuscript source, 0 MISMATCH. No FLAG items.
5. **Source material extracted verbatim** to `paper/judge/source/` — 7 files
   covering Appendix C in full, the §3.3 per-prompt-vs-aggregate paragraph,
   Procedure 1 + threshold sensitivity, the leave-one-out ablation table, the
   degeneration filter + entanglement prose, the negative-bars figure caption,
   and the 0-of-46 depth-band falsification. `extract_source.py --verify`
   asserts each is still a verbatim slice of `main.tex` and runs as the first
   step of `make judge`: 7/7 verbatim.
6. **Float page areas measured**, not estimated (`measure_floats.py`, typeset
   at 5.5in under the NeurIPS style): Figure 2 as-is **0.391 pp**, Figure 2
   redrawn single-column **0.555 pp**, Table 3 condensed to 3 rows
   **0.139 pp**, a new 3-row judge-agreement table **0.124 pp**. Redrawing
   Figure 2 costs more than shipping it scaled down.
7. **Docs synced**: `project_plan/RQ_STATUS.md` and
   `project_plan/venue_tracking.md` re-targeted to JUDGe; the advisor decision
   log gains a "letter of 26 July 2026" section (`docs/advisor/`, memo PDF
   regenerated); `docs/advisor/review_2026-07/OPEN_ITEMS.md` marked superseded
   with a per-item disposition table — **#1, #3, #4, #6 closed as moot** with
   the reason recorded; #2, #5 carried over; #7 retargeted to the NeurIPS
   checklist.

**Local TeX**: basictex needed `environ trimspaces nicefrac microtype units`
via `tlmgr --usermode install` for the NeurIPS style.

**Suggested commit message**:
`cc9: JUDGe becomes primary build; ACL frozen in place; numerics single-sourced in paper/values.py`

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
