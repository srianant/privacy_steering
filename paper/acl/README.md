# ACL ARR build target — **FROZEN**

> **FROZEN 2026-07-30 (CC-9).** ARR path deferred per the advisor letter of
> 2026-07-26: ARR's multiple-submission policy does not permit a parallel
> refereed-workshop submission, so ARR was dropped and **JUDGe** (NeurIPS 2026
> workshop, deadline Aug 29) is the sole submission target. This build is
> **retained, not retired** — the work is still under review and may be used —
> but is not developed further without author instruction. `make acl` must keep
> working. The active manuscript target is `paper/judge/` (`make judge`).
>
> **This directory is the copy of record.** Keep it up to date; do not move or
> delete it. The frozen state is additionally recoverable from the annotated
> git tag `acl-freeze-2026-07-25` (commit `ff02b92f`).
>
> One CC-9 change was made here: the merged CASEVal summary table now
> interpolates its numbers from `paper/values.py` instead of carrying literals,
> so nothing is duplicated between this build and the JUDGe one. Verified
> neutral — generated `main_acl.tex` is byte-identical and a clean-tree rebuild
> reproduces all 300 content streams of the pre-CC-9 PDF.
>
> Everything below describes the build as it stood at the freeze.

## Recovering the pre-CC-9 (2026-07-25) state

Only three files differ from the freeze: this README, `build_acl.py`, and
`../Makefile`. Everything else in this directory — including `main_acl.pdf`,
`main_acl.tex`, `main_acl.bbl`, and all three vendored ACL style files — is
still byte-identical to the frozen state.

```bash
git show acl-freeze-2026-07-25                       # tag annotation + commit
git show acl-freeze-2026-07-25:paper/acl/build_acl.py # pre-CC-9 generator
git checkout acl-freeze-2026-07-25 -- paper/acl paper/main.tex paper/appendix.tex
```

The tag is local until pushed: `git push origin acl-freeze-2026-07-25`.

## Reactivation checklist (if a later ARR cycle is targeted)

Carried-over blockers, unchanged since 2026-07-25:

1. 8-page compression residual: main body 10.77 pp vs the 8.0 pp ARR limit.
2. `anonymous.4open.science` mirror creation + slug substitution
   (`TODO(author)` in `build_acl.py`).
3. Responsible-NLP-checklist AUTHOR-DECISION items — missing bib entries
   (RealToxicityPrompts, Detoxify), license/terms paragraph,
   AI-writing-assistance disclosure (`responsible_nlp_checklist.md`).
4. ARR reviewer registration for all four authors.

This directory holds the ACL-format build of the paper for the ARR August 3,
2026 cycle (feeding EACL 2027). It is a **format port only** — content is
single-sourced from `../main.tex`; nothing here is edited by hand except
`build_acl.py`.

## How it builds

`make acl` (from `paper/`) runs `build_acl.py`, which generates
`main_acl.tex` from `../main.tex` and then compiles it
(`pdflatex + bibtex + 2×pdflatex`). `make preprint` builds the existing
arxiv-style `../main.pdf` and is untouched by this target.

`main_acl.tex` is a **generated file — do not edit it by hand**; edit
`../main.tex` (content) or `build_acl.py` (format mapping) instead.

## What the generator changes (format only, no wording/numeric changes)

1. Swaps the arxiv preamble for the ACL one: `\usepackage[review]{acl}`
   (anonymized, line-numbered review mode; switch to `final` for camera-ready).
2. Moves §Limitations after §Conclusion and before References (ACL
   convention; it does not count toward the page limit). It stays a
   **numbered** section so the three `\ref{sec:limitations}` cross-references
   in the body keep resolving; if ARR requires the unnumbered
   `\section*{Limitations}`, those cross-references need rewording — deferred
   to the compression pass.
3. Two-column float adaptation: wide floats become `figure*`/`table*` —
   Figure 1 (pipeline), Figure 3 (audit flowchart), the three 2-panel
   appendix figures, and all seven tables (each overflows a 3-inch column;
   the exact set is `FULLWIDTH` in `build_acl.py`). The Algorithm 1 block
   becomes a `figure*`, and all single-column figures are rescaled to
   `\columnwidth`.
4. Stacks the two formulas of Eq. 1 (`gathered`, same equation number) so it
   fits a single column.
5. Re-points `\graphicspath` to `../figs`/`../figures`, the bibliography to
   `../references.bib`, and the style to `acl_natbib`.

## Unavoidable duplication (kept minimal, documented per the build rule)

- The title is restated inside `build_acl.py`'s `PREAMBLE`. The author block
  is an **anonymous placeholder** for ARR review — the real names/emails are
  deliberately absent from this directory; for the camera-ready, restore the
  four-author block from `../main.tex` in ACL `\author{...\And...}` format.
  The Code Availability URL is likewise swapped for an
  `anonymous.4open.science` placeholder at generation time (see the
  `TODO(author)` in `build_acl.py`: create the mirror before submission).
- The custom macros (`\cmark`/`\xmark`, `definition`/`procedure` theorem
  environments, the `algoblock` algorithm float) are redefined in `PREAMBLE`
  because the ACL variant of `algoblock` must be a `figure*`.

Everything else — abstract, all sections, tables, figures, captions,
bibliography — flows from `../main.tex` at build time.

## CC-3 compression cuts (ACL build only)

`build_acl.py` applies five advisor-approved compression cuts at generation
time (the preprint keeps the long form): (1) PrivacyScalpel prose → 4
sentences, Table 2 → Appendix D; (2) three §3.2 methods paragraphs → one
summary sentence each; (3) §5 failure-mode list → 2 sentences; (4) two
Related Work paragraphs merged; (5) 1B L03-vs-L16 layer-selection rationale
→ Appendix D. Every moved block appears **verbatim** in generated Appendix D
(`app:extended`); each cut anchors on the exact `../main.tex` text and the
build fails loudly if the source drifts. `ACL_CUTS=N` applies cuts 1..N
(default all 5) for incremental page measurement. Note: with all five cuts
the main body still ends on p. 13 (~12.3 pp) — the 8-page ARR limit needs a
further, deeper cut round (author decision; see CHANGELOG round 4).

## Template version

`acl.sty` / `acl_latex.tex` / `acl_natbib.bst` vendored from
[acl-org/acl-style-files](https://github.com/acl-org/acl-style-files),
master commit `d5adc823ff0f80f98c80405ca0ab66c68e684409` (upstream date
2026-06-29), fetched 2026-07-19.

## Local TeX note

basictex lacks the Helvetica/Courier metrics the ACL style needs; they were
installed once into the user tree with
`tlmgr init-usertree && tlmgr --usermode install helvetic courier`.

## Page map (build of 2026-07-19, no compression yet)

19 pages total in review mode. Main body (§1 Intro → §6 Conclusion,
excluding Limitations/references/appendices): **~12.7 pages** (Conclusion
ends partway down p. 13, where Limitations starts). §7 Limitations
pp. 13–14; References pp. 14–15; Appendices A–C pp. 16–19. ARR long-paper
limit is 8 pages, so the compression pass must remove ≈ 4.7 body pages.
