# Phase 7 — LaTeX manuscript-source audit

**Date**: 2026-05-12 · **Status**: **SKIPPED** — no `.tex` files in `docs/manuscript/`.

Per the §Phase-7 brief: *"Skip if `docs/manuscript/` contains no `.tex` files."*

## Manuscript-source inventory

`docs/manuscript/` is a markdown-only authoring tree; the final manuscript and slide deck are rendered via pandoc + marp from the per-section `.md` files:

| File | Type | Role |
|---|---|---|
| `abstract.md` | markdown | per-section authoring source |
| `introduction.md` | markdown | per-section authoring source |
| `related_work.md` | markdown | per-section authoring source |
| `methods.md` | markdown | per-section authoring source |
| `experimental_setup.md` | markdown | per-section authoring source |
| `datasets.md` | markdown | per-section authoring source |
| `results.md` | markdown | per-section authoring source |
| `discussion.md` | markdown | per-section authoring source |
| `limitations.md` | markdown | per-section authoring source |
| `safety_ethics.md` | markdown | per-section authoring source |
| `manuscript.md` | markdown | aggregated final manuscript |
| `manuscript.pdf` | pdf | pandoc-rendered output of `manuscript.md` |
| `deck.md` | markdown (marp) | slide source |
| `deck.pdf` / `deck.pptx` | binary | marp-rendered slide outputs |
| `CHANGELOG.md` | markdown | per-section structural changelog |

`find docs/ -name '*.tex' -o -name '*.bib' -o -name '*.cls' -o -name '*.sty'` returns **zero results**. No bibtex/biber `.bib` file is present either; bibkeys live inline as `## Citations used (placeholder bibkey list — author to populate bib file)` footers in each `.md` (per `introduction.md:38`, `methods.md:131`, etc., flagged in Phase 3 §D).

## Sections A–F: not applicable

The six sub-checks (\input/\include resolution; \label/\ref reconciliation; \includegraphics resolution; \url/\href validation; \cite{} extraction; Decision-1 closure verification) all assume a `.tex` source tree. With no `.tex` files present, none are executable.

**Decision-1 closure** (the §F sub-check that mandates inline citation of `zou2023repe` in the §Introduction) was instead verified during **Phase 3 §D** of this audit on the markdown source: `docs/manuscript/introduction.md:5` contains *"Following the Representation Engineering framework of Zou et al. (2023) and the Contrastive Activation Addition (CAA) method of Panickssery et al. (2024)..."* — Decision-1 is closed at the manuscript level. (Phase 3 §D also flagged a residual: `docs/manuscript/methods.md:135` still lists `zou2023repe` in its per-section bibkey footer without an inline cite in `methods.md`'s own prose; tracked as Phase 3 finding D-1 PERSISTED.)

**M6-deliverable figures** (the §C cross-check list) were not file-checked in this phase because their citation surface is in markdown `![alt](path)` form, not `\includegraphics`. The Phase 2 internal-link pass already verified that figure paths cited from `docs/` resolve (`results/figs/{alias}/eval/baselines_4cat_bar.png`, `results/figs/{alias}/layer_sweep/heatmap_layer_alpha__{pii}.png`, `results/figs/{alias}/eval/per_entity_breakdown.png`); no follow-up needed here.

## Future re-activation criterion

If a future submission pivots to a LaTeX template (e.g., NeurIPS / ACL / EMNLP camera-ready `.tex`), re-run this phase against the new `.tex` tree. The six sub-checks (§A–§F) are codified in the §Phase-7 brief and remain valid as the per-check protocol.
