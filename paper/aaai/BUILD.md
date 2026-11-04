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
