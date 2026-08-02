# JUDGe 2026 build — the primary manuscript target

**Venue decision (advisor letter, 2026-07-26)**: JUDGe is the **sole**
submission target. ARR is dropped — ARR's multiple-submission policy does not
permit a parallel refereed-workshop submission. The ACL build is frozen for a
possible later ARR cycle — `paper/acl/` stays in place as the copy of record
(git tag `acl-freeze-2026-07-25` marks the freeze point) — and is not
developed further.

| | |
|---|---|
| Venue | **JUDGe 2026 — "Can We Trust the Judge?"**, NeurIPS 2026 workshop |
| Deadline | **2026-08-29**, 11:59 pm AoE (OpenReview opens 2026-08-01) |
| Length | **6 pages** for a full paper, references excluded |
| Review | double-blind, ≥ 3 reviewers |
| Format | official NeurIPS 2026 style, `dblblindworkshop` option |

## Status: scaffold only

CC-9 built the target, not the paper. `main_judge.tex` is a **skeleton**: every
section is a red `\todo{}` placeholder pointing at the verbatim material in
`source/`. No manuscript prose was written and no numeric or claim was changed
anywhere in the project.

## How it builds

```bash
cd paper && make judge          # -> judge/main_judge.pdf
```

`build_judge.py` runs three steps before LaTeX:

1. `extract_source.py`, then `extract_source.py --verify` — re-carve `source/`
   from `../main.tex` (the build fails loudly if an anchor no longer matches),
   then assert every file is a verbatim slice. Regenerating rather than only
   checking is what lets the target build from an empty `source/`.
2. `../values.py --check` — every shared numeric must still occur in
   `../main.tex` / `../appendix.tex`.
3. writes `values_generated.tex`, the `\newcommand` block `main_judge.tex`
   `\input`s.

Both checks fail the build loudly, so the JUDGe target cannot drift silently
away from the manuscript of record.

Unlike `acl/main_acl.tex`, **`main_judge.tex` is hand-authored** — the JUDGe
paper is a 6-page rewrite, not a format port, so there is nothing to generate
from `../main.tex`.

## Template source

Official NeurIPS 2026 author kit, downloaded 2026-07-30 from

```
https://media.neurips.cc/Conferences/NeurIPS2026/Formatting_Instructions_For_NeurIPS_2026.zip
```

(linked from <https://neurips.cc/Conferences/2026/CallForPapers>; there is no
`Styles.zip` for 2026 — that path 404s, unlike prior years). Vendored
unmodified:

| File | MD5 | Note |
|---|---|---|
| `neurips_2026.sty` | `f447d3302c8719cb27619a074c876b44` | `\ProvidesPackage{neurips_2026}[2026-01-29 …]` |
| `neurips_2026.tex` | `148d7c22d22c01779ca6bc48c954a58f` | upstream demo document, kept for reference |
| `checklist.tex` | `b3450429513a86f46735450d0288b722` | NeurIPS checklist, kept for reference |

The style ships track options `main` / `position` / `eandd` / `creativeai` /
`education` / `sglblindworkshop` / `dblblindworkshop`, plus `final` for
camera-ready. We use `dblblindworkshop` (anonymized; the author block is
suppressed and `\workshoptitle` renders in the title footnote). Text block is
single column, **5.5in × 9in**.

### Local TeX note

basictex needed three more packages for this style; installed once into the
user tree alongside the ACL build's `helvetic`/`courier`:

```bash
tlmgr --usermode install environ trimspaces nicefrac microtype units
```

## Numerics: never type a literal

`paper/values.py` is the single source for every headline number, CI bracket,
and Procedure 1 threshold shared by the JUDGe and ACL builds. The Procedure 1
thresholds are themselves *imported* from `src/audit/caseval.py`, which remains
their source of truth.

```bash
python3 ../values.py --list      # roster with macro names + provenance
python3 ../values.py --check     # drift guard against ../main.tex
python3 ../values.py --macros    # the \newcommand block
```

The **14 headline numbers** are the project's own cross-version set, the one
enumerated in `CHANGELOG.md` under CC-8's "14-headline cross-version check":
cos 0.994 · 8 of 9 · 30 of 46 · 0 of 46 · 15–17% · 2.3× [1.4, 4.1] ·
0.3× [0.2, 0.8] · 8.5× · n=500 · 0.655±0.025 · 0.253±0.069 ·
0.833 [0.654, 0.972] · 17/50 κ≈0 · |cos| ≤ 0.03. A value's CI travels with it
(`\valToxEightb` / `\valToxEightbCi`) rather than counting separately, matching
how CC-8 counts them. 15 further supporting values are registered alongside.

Use the macros in prose: `$\valToxEightb$ $\valToxEightbCi$`, `$\valKappa$`,
`\valBandPass`, `$\thrLength$`, … Digits are spelled out because TeX control
words are letters only (`drop_8b` → `\valDropEightb`). Values carrying math
(`\pm`, `\times`, `\kappa`, `\rho`, `\geq`, `\le`) must be used inside `$…$`.
Add new shared values to `values.py`, not to the `.tex`.

## Source material for the rewrite

`source/` holds verbatim slices of `../main.tex` — see `source/README.md` for
the full inventory and the CC-9 item each one answers. They are deliberately
**not** `\input` by the build: their `\ref`/`\cite` point at preprint labels.

## Page-area estimates (float budget)

Measured, not estimated: `measure_floats.py` typesets each candidate at
`\textwidth` = 5.5in under `neurips_2026.sty` and reads the box height back out
of the LaTeX run. One page = 650.4pt of text height; each figure adds ~20pt of
float separation, included below.

```bash
python3 measure_floats.py
```

| Candidate | Height | Page area (pp) | % of a page |
|---|---:|---:|---:|
| Figure 2 **as-is** (full-width flowchart + caption) | 254.4pt | **0.391** | 39.1% |
| Figure 2 **redrawn single-column** (cards restacked 3+2) | 360.9pt | **0.555** | 55.5% |
| Table 3 (degeneration filter) **condensed to 3 rows** | 90.6pt | **0.139** | 13.9% |
| **New 3-row judge-agreement table** | 80.6pt | **0.124** | 12.4% |

Reading this table:

- **Redrawing Figure 2 costs more, not less.** `fig2_audit.tex` is a 17.0 ×
  8.7cm TikZ page whose body is one row of five 2.55cm dimension cards. At
  5.5in = 13.97cm the five cards no longer fit at legible width, so the
  single-column redraw restacks them 3+2 — one extra card row plus its gap
  (17.0 × 12.0cm, height/width 0.706), holding header, verdict footer, and type
  size fixed. That is +0.16 pp over shipping the wide figure scaled down. The
  assumption is stated in `measure_floats.py`; change it there and re-measure
  if the redraw takes a different shape.
- **The two tables are cheap**: 0.139 + 0.124 = 0.263 pp together, about a
  quarter page.
- **Three floats within budget**: Figure 2 as-is + both tables = **0.654 pp**
  (≈ 11% of the 6-page body). Substituting the redrawn figure takes the same
  three to 0.818 pp.
- Not modelled: reflow. A float that forces an early page break can cost more
  than its own area, so treat these as lower bounds.

## Open items carried into this build

1. **Abstract text** — advisor decision 9 (2026-07-25) approved a
   lead-with-contribution opening but no draft text is on record. Still blocked
   on author text; nothing was drafted unilaterally.
2. **Anonymous code mirror** — the ACL build's `anonymous.4open.science`
   `TODO(author)` applies here too; JUDGe is double-blind. No Code Availability
   section exists in the skeleton yet.
3. **Float selection** — all three slots now used (audit figure,
   three-rater agreement table, degeneration-filter table).
4. **Repository release timing — DECIDED 2026-08-02: keep the repo PRIVATE
   until notification (2026-09-29), then open-source.** The paper cites
   distinctive filenames (`judge_agreement_v2.py`, `PREREG.md`); a public repo
   during review would let a reviewer search their way to the authors. The
   open-source commitment is stated in the paper's Code Availability
   paragraph, which is what reviewers need. `make judge` enforces the review
   build's anonymity via the guard in `build_judge.py`.
4. **`\nocite{*}`** in `main_judge.tex` is scaffold: it exercises the shared
   `../references.bib` so the target builds with no `\cite` commands yet.
   Delete it once the rewrite cites real work.
