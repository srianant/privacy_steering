# Building the DAI paper (camera-ready since 2026-12-17)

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
"File `binhex.tex' not found". Figure sources live in `../figures/` (`\graphicspath`).
Generated fragments (`generated/`, `sections/*` tables) come from `scripts/paper_fragments.py`;
never edit them by hand. Lint before every commit: `.venv/bin/python scripts/check_numbers.py`.


## Figure 1 (2026-11-04)

`paper/figures/fig1_checks.png` is a raster generated with Nano Banana 2 (`gemini-3.1-flash-image`) through `scripts/fig1_generate.sh`, refined once with feedback, margins cropped, finalized by `scripts/fig1_finalize.py` (dpi for `\columnwidth`, sha256 exemption in `figure_exemptions.json`, verification row in `paper/figures/fig1_labels.md`). The earlier TikZ figure `fig1_failure_points.tex` is superseded and archived (local only). Regenerating the image changes its hash: re-inspect it against `fig1_labels.md` and re-run the finalize step, or both lints fail.

## Figure 2 (2026-11-15)

`paper/figures/fig2_results.pdf` is written by `scripts/fig2_results.py` (`PYTHONPATH=src`, no model run; it needs
the 1B masked-mean activation caches, the corpora and the tokenizer). Panel (a) recomputes the per-text
values behind prediction B2 and asserts the fits against `audit/bos_pooling/bos_pooling.json`; panel (b)
re-aggregates the stored 1B addresses re-sweep per resample and asserts the peak against the stored
outcome. The numbers printed inside the figure are read from those files. It uses matplotlib's pgf backend
with the paper's `newtx` fonts, so every font is Type 1 (the script fails otherwise) and all text is 9 pt at
`\columnwidth`; do not scale it in `\includegraphics`. The legend of panel (b) sits below the plot, clear of the drop line. To make room for the figure the addresses gate example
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

## Camera-ready (2026-12-17)

Accepted at the DAI Workshop, AAAI 2027 (poster); camera-ready due 2026-12-20, PDF only, through OpenReview.
`main.tex` loads `aaai2027` without the `submission` option, so the author block prints. Author names and
order follow OpenReview; the first author's affiliation is OpenObscure, San Jose, California. `\nocopyright` is set because DAI is non-archival
with no proceedings; the kit says the AAAI notice may not be disabled for AAAI Press publications, so this
line is the author's decision to confirm with the organisers (delete it to print the AAAI notice).
`scripts/check_anonymity.py` fails by design on a de-anonymised paper and was archived with the other pre-DAI files.

Changes for the reviewers, all from stored outputs except one regeneration:

- Gate order (Methodology, Appendix C): coherence is applied inside each resample before the argmax, as in
  `pipelines.layer_sweep.peak_per_seed`; the 1B addresses worked example and the 8B names run at alpha = 1
  come from `audit/bos_pooling/gate_threshold_sensitivity.json` and `reaggregate_n100.json`.
- Sign of the BOS control (Results, Appendix F, `tab_bos_control`): the hook subtracts `alpha * vec`, the
  matching arm is `vec = -h_BOS`, so the control adds the BOS direction. "Subtracting the BOS direction" was
  wrong in the submission and is gone from the abstract, introduction, Results and the artifacts table.
- Where the held-out 1B addresses reduction sits (Results, Appendix C): the held-out run stored no per-prompt
  degenerate flag, so the content arm was regenerated (`audit/bos_pooling/step3_split.py`, predictions C1-C2
  in `PROTOCOL_step3_eval.md` Amendment 03, committed before the run). "Survives" became "remains after the
  checks".
- CASEVal denominators (Results, Appendix G, `tab_caseval`): 15 pairs with BOS included, 10 with BOS
  excluded; the submission's caption said 15 for both.
- Coherence-limit sensitivity (Limitations, Appendix C, `tab_gate_sensitivity`):
  `audit/bos_pooling/gate_threshold_sensitivity.py`, no model run.
- Related Work sentence on massive activations and attention sinks; two future-work items; Acknowledgments;
  repository URL in the Introduction (the repository must be public before the paper is).

Page budget: the main text, the Ethical Statement, the Use of AI Tools note and the Acknowledgments end on
page 7; the references start page 8. Figure 1 stays at `0.90\textwidth` (narrowing it to
0.82 recovers no lines). The Phones paragraph of the held-out section was removed (its content is the
dagger note of the held-out table) and four limitation sentences were shortened to make room.

Second pass (2026-12-18), before upload:

- Corpus provenance corrected. Background said every contrastive corpus was generated with Claude Sonnet
  4.5; that holds for the PII corpora used in the sweeps only. The formality corpus of the headline pair is
  from Pavlick and Tetreault (2016), and the known-answer pairs also use C4 text labelled by a
  GYAFC-trained classifier, Yelp reviews, Polite Guard and RealToxicityPrompts (sources read from the
  `source` field of `data/tone/*` and `data/contrastive_pairs/safety`). Limitations scoped to match. Three
  of the 49 buckets in the BOS tally come from ai4privacy text (Appendix E). New references: Raffel et al.
  2020 and Rao and Tetreault 2018, checked against the JMLR and ACL Anthology pages.
- "at every layer" in the 49-bucket sentence became "at every layer from L02 to L12", which is what the
  stored statistic (`min_abs_cos_L02_L12`) measures.
- Appendix C: the split on the 34 prompts whose unsteered continuation contains an address.
- To make room, about a dozen sentences and two table captions lost a few words each (no number or claim
  removed): the Massive-activations and CASEVal paragraphs of Background, criteria 4 and the clean-cell
  sentence of Methodology, the R3 and toxic-continuations sentences of Results, the opening of the CASEVal
  and held-out subsections, and three Limitations sentences.
