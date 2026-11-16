# Building the DAI submission

```
cd paper/aaai
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The AAAI-27 style (`aaai2027.sty`, unmodified from the AuthorKit) requires TeX packages that the
basictex distribution lacks. Install them once in user mode (no sudo):

```
tlmgr init-usertree
tlmgr --usermode install newtx placeins fontaxes xstring txfonts kastrup
```

`kastrup` provides `binhex.tex`, pulled in by `newtxtext`; without it the compile stops with
"File `binhex.tex' not found". Figure sources live in `../figures/`; `fig1_failure_points.pdf` is
copied here because `aaai2027.sty` forbids `geometry`/`hyperref` but `\graphicspath` is fine.
Generated fragments (`generated/`, `sections/*` tables) come from `scripts/paper_fragments.py`;
never edit them by hand. Lint before every commit: `.venv/bin/python scripts/check_numbers.py`.


## Figure 1 (2026-11-04)

`paper/figures/fig1_checks.png` is a raster generated with Nano Banana 2 (`gemini-3.1-flash-image`) through `scripts/fig1_generate.sh`, refined once with feedback, margins cropped, finalized by `scripts/fig1_finalize.py` (dpi for `\columnwidth`, sha256 exemption in `figure_exemptions.json`, verification row in `paper/figures/fig1_labels.md`). The earlier TikZ figure `paper/figures/fig1_failure_points.tex` is superseded and kept only for the record. Regenerating the image changes its hash: re-inspect it against `fig1_labels.md` and re-run the finalize step, or both lints fail.

## Figure 2 (2026-11-15)

`paper/figures/fig2_results.pdf` is written by `scripts/fig2_results.py` (`PYTHONPATH=src`, no model run; it needs
the 1B masked-mean activation caches, the corpora and the tokenizer). Panel (a) recomputes the per-text
values behind prediction B2 and asserts the fits against `audit/bos_pooling/bos_pooling.json`; panel (b)
re-aggregates the stored 1B addresses re-sweep per resample and asserts the peak against the stored
outcome. The numbers printed inside the figure are read from those files. It uses matplotlib's pgf backend
with the paper's `newtx` fonts, so every font is Type 1 (the script fails otherwise) and all text is 9 pt at
`\columnwidth`; do not scale it in `\includegraphics`. The legend of panel (b) sits below the plot, clear of the drop line (advisor letter 6). To make room for the figure the addresses gate example
(`tab_gate_examples`) moved to Appendix D. Paragraph columns in every table are ragged right (the `L{}`
column type in `main.tex`, package `array`).

## AAAI-27 kit rules the generator enforces (2026-11-12)

`scripts/paper_fragments.py` writes every table with the caption and label under the tabular, the
caption in plain roman (no bold lead), and `\small` (9 pt) as the smallest size; no `\resizebox`.
Main-text fragments: `tab_artifacts`, `tab_resweep` (one run
per cell), `tab_caseval`, `tab_heldout`. Appendix fragments: `tab_gate_examples` (addresses example, in the appendix since 2026-11-15), `tab_toxicity`, `tab_protocols` (every
committed prediction and whether it held), `tab_gate_examples_more` (names, phones), `tab_resweep_full`
(all runs). Figure 1 is a `figure*` at `0.90\textwidth` (since 2026-11-15; `0.82\textwidth` is the floor). At the floor the smallest labels inside the image print at
about 9.3 pt, at 0.90 about 10.2 pt (measured: cap height 44 px in a 2708 px wide image, cap-height ratio 0.72 to 0.74 gives 9.1 to 9.4 pt; the kit minimum is 9 pt; do not go below 0.82). The
body, including the Ethical Statement and the Use of AI Tools note, must end within 7 pages; nothing
the paper relies on may live outside the PDF.
