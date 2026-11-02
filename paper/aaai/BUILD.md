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
