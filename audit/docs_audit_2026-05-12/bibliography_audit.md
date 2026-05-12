# Phase 8 — Bibliography + literature-matrix reconciliation

**Date**: 2026-05-12 · **Status**: **SKIPPED** — no `.bib` file present anywhere in the repository.

Per the §Phase-8 brief: *"Skip if no `.bib` file is present."*

## Summary table (skip stub)

| Check | Count | Status |
|---|---:|---|
| .bib entries total | 0 | `.bib` file not present (skip) |
| \cite keys total (deduped) | 0 | no `.tex` corpus (Phase 7 also skipped) |
| Missing bib entries (hard error) | n/a | n/a — skip |
| Uncited bib entries | n/a | n/a — skip |
| Lit matrix rows with missing cols 12-17 | n/a | requires .bib for the M1 acceptance cross-check |
| RQ1–RQ5 coverage in col 14 | n/a | requires .bib for the cross-check |

## Detection

```
$ find . -name '*.bib' 2>/dev/null
(no output — no .bib files anywhere in the repo, including docs/manuscript/)
```

`docs/literature_matrix.xlsx` does exist (33 KB, last modified 2026-04-12), but per the §Phase-8 brief Section C, the reconciliation is bib-anchored (lit-matrix row → matching `.bib` entry by year + first-author surname → cited in `.tex`). Without a `.bib` artefact or a `.tex` corpus, the bib-anchored reconciliation cannot run.

## Current state — bibkey footers as the surrogate "intended bib set"

Each per-section markdown file under `docs/manuscript/` carries a *"Citations used (placeholder bibkey list — author to populate bib file)"* footer with `- \`bibkey\` — Author, ..., *Title* (year)` rows. These footers are the manuscript-author's intended bibliography surface and would be the canonical input when the `.bib` file is generated. Phase 3 §D of this audit already cross-checked **per-file** bibkey-footer entries against **inline cite usage in the same file's prose**, flagging 3 unused entries:

- `methods.md:135` lists `zou2023repe` but methods.md prose has no Zou citation (D-1 PERSISTED from prior audit).
- `introduction.md:41` lists `turner2023actadd` but introduction.md prose cites only Zou, Panickssery, Faria (D-2 NEW this audit).
- `introduction.md:44` lists `wang2020alignment` — same pattern (D-3 NEW).

Those findings serve the same purpose as the §B `\cite ↔ .bib cross-check` would, scaled to the markdown surrogate.

## Decision-2 closure (§D sub-check)

The M6 plan step M7 set citation-form policy: both narrative and parenthetical forms are accepted in their appropriate grammatical contexts. The cross-check was executed at the markdown level in **Phase 3 §D** of this audit and recorded as a closure (prior finding D-2 → FIXED). On the current markdown corpus:

- Narrative form (`Author et al. (YYYY)`) appears in `introduction.md:5`, `methods.md:7,13,93`, `related_work.md:7`, `limitations.md:47`, `datasets.md:88`, `manuscript.md` (passim).
- Parenthetical form (`(Author et al., YYYY)`) appears in `methods.md:93`, `datasets.md:12,13,15,69,80,84,94`, `limitations.md:17`, `related_work.md` (passim).

Both forms coexist; no obvious mis-uses observed in spot-checks. Decision-2 is **closed at the markdown level** pending `.tex` migration.

## Future re-activation criterion

Run this phase against the bibtex tree once authors generate `references.bib` from the per-section bibkey footers. Until then, the manuscript-level "intended bib set" (the union of per-section footer entries, ≈12 unique bibkeys: `panickssery2024caa`, `turner2023actadd`, `zou2023repe`, `faria2025privacyscalpel`, `wang2020alignment`, `pilan2022tab`, `pavlick2016formality`, `sarkar2025notfullysynthetic`, `johnson2023mimic`, `douglass2007deidmedical`, plus the related-work additions `carlini2021extracting`, `carlini2022quantifying`, `yu2022dp`, `anil2021bert`, `bricken2023monosemanticity`, `cunningham2024sparse`, `templeton2024scaling`, `marks2024circuits`, `eval2024reliable`) is what the `.bib` should contain on first generation.
