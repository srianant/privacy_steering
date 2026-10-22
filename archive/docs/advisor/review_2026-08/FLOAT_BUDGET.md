# FLOAT_BUDGET — measured float and page geometry of the JUDGe build

All values below were **measured** from `paper/judge/main_judge.pdf` with
PyMuPDF 1.28.2, not estimated and not read off the style file. Measured
2026-08-14, against the build as of CC-16.

Method: page and text-block geometry from `page.rect` and text-block bounding
boxes; vector float extents from `page.get_drawings()` path rectangles; caption
extents from the text block whose first token is `Figure N:` or `Table N:`.
The existing figure is an embedded vector Form XObject, so it carries no raster
image and `page.get_images()` correctly returns nothing for it.

---

## 1. Page and text block

| Quantity | Measured |
|---|---|
| Page size | 612.0 x 792.0 pt (8.500 x 11.000 in) |
| Text block, horizontal | x 107.7 to 505.7 pt = **398.0 pt (5.528 in)** |
| Text block, vertical | y 71.3 to 722.4 pt = **651.1 pt (9.043 in)** |
| Text block area | 398.0 x 651.1 pt |
| Total pages in build | 16 |
| Main body | pages 1 to 6 (references begin p. 7) |

The measured text block matches the NeurIPS 2026 single-column specification of
5.5 in x 9 in to within 0.03 in, which is the expected difference between the
declared `\textwidth` and the inked extent of justified text.

---

## 2. Existing floats, measured

Each float's span is measured from the top of its first element to the bottom of
its last, caption included. "Share of text block" is that span divided by the
651.1 pt text height.

| Float | Page | Graphic / rules | Caption | Total span | Share of text block |
|---|---|---|---|---|---|
| Figure 1 (`fig2_audit.pdf`, cross-corpus audit) | 2 | y 82.0-236.2 (154.2 pt) | y 258.9-323.6 (64.7 pt) | y 82.0-323.6 = **241.6 pt** | **37.1 %** |
| Table 1 (toxicity not separable from degeneration) | 4 | y 133.0-183.6 (50.6 pt) | y 71.3-124.9 (53.6 pt) | y 71.3-183.6 = **112.3 pt** | **17.2 %** |
| Table 2 (agreement on the toxicity screen) | 4 | y 280.7-371.3 (90.6 pt) | y 196.8-272.5 (75.7 pt) | y 196.8-371.3 = **174.5 pt** | **26.8 %** |
| **Total float area** | | | | **528.4 pt** | **81.2 %** of one text block |

Note the caption-to-graphic ratio: Figure 1's caption is 30 % of its total span,
and Table 2's caption is 43 % of its. Caption length, not graphic height, is the
dominant cost of a float in this build.

---

## 3. Remaining space for two additional figures

**Measured: zero.**

On page 6, the last body text block ends at y = 722.4 pt, which is the exact
bottom of the text block. Measured slack on the final body page is
**-0.0 pt (0.00 in, 0.0 % of a text block)**.

The body occupies its six pages completely. There is no residual space into
which a float can be placed. Any figure added to the body must be paid for, one
of three ways:

1. **Remove body text equal to the float's span.** At the measured precedent of
   241.6 pt for Figure 1, two further figures of comparable size would require
   removing about **483 pt of body text, or 74 % of one full text block.**
2. **Add figures materially smaller than the existing one.** A wide, short
   schematic with a two-line caption is the cheapest float shape available: the
   measurements above show the caption is where the cost concentrates.
3. **Displace an existing float.** Table 2 (174.5 pt) and Table 1 (112.3 pt) are
   the only candidates, and both carry committed numeric results.

No option is free. This is a measurement, not a recommendation; the trade is the
author's to make.

---

## 4. New float measured area

`paper/figures/fig_pipeline_judge.pdf`, measured from the rendered standalone PDF.

| Quantity | Measured |
|---|---|
| Canvas | 398.0 x 235.3 pt (14.04 x 8.30 cm) |
| Canvas width vs text block | 398.0 pt vs 398.0 pt, so **scale factor 1.00** at `width=\textwidth` |
| Graphic height in build | **235.3 pt** |
| Graphic as share of text block | **36.1 %** |
| Smallest type | `\small` in a 10pt class = **9.0 pt effective**, at the stated floor |
| Numeric values in the figure | **none** |

Comparison against the existing floats: the schematic's graphic is 235.3 pt
against Figure 1's 154.2 pt, so it is **52 % taller than the paper's current
figure**. Adding a caption at the measured precedent for this build (Figure 1's
caption is 64.7 pt; Table 2's is 75.7 pt) puts the placed float at roughly
300 pt, or **46 % of a text block**.

### 4.1 Placed, measured in build (CC-17 final)

The figure is now Figure 1 of the build, placed on p. 2.

| Quantity | Measured |
|---|---|
| Graphic | y 77.8-264.7 = **186.9 pt** |
| Caption | **42.7 pt** |
| Total float span | **253.1 pt = 38.9 %** of a text block |

### 4.2 How the space was found

Wiring the figure in initially pushed the body **316.3 pt** past p. 6. That was
closed in two moves, neither of which deleted a claim, number, hedge, or
citation:

1. **Prose compression, 164.6 pt.** Duplicated material only: three separate
   statements of the same non-informativeness point in the judge paragraph
   collapsed to one; the Limitations margin-degeneracy paragraph, which restated
   the Results section; the Discussion literature passages; both table captions;
   repository path prefixes; the per-hook layer detail in the Background.
2. **The artifact trail moved to an appendix, the rest.** The NeurIPS 2026
   template is explicit that "additional pages containing acknowledgments,
   references, checklist, and optional technical appendices do not count as
   content pages" (`neurips_2026.tex:131`) and that "there is no page limit for
   the technical appendices" (`:486`). The Artifact and commitment trail section
   (artifact pointers, broader impact, compute, licences, code availability) is
   reproducibility and ethics metadata, not experiments, so moving it satisfies
   the template's binding caveat at `:488` that the paper must stand alone
   without the appendix.

### 4.3 Body usage after the change

| Quantity | Measured |
|---|---|
| Body | 5 full pages + 440.2 pt on p. 6 = **5.68 text blocks** |
| Limit | 6.00 |
| **Spare body capacity** | **210.9 pt = 32.4 % of a page** |

The build now carries four floats in the body (two figures, two tables) and has
real headroom for the first time. A second figure at this one's measured
precedent of 253.1 pt would not fit in the 210.9 pt that remains, so the
advisor's third figure still needs either a smaller footprint or a further
compression pass.

> **Superseded 2026-08-20 (CC-24).** The advisor asked for the downstream
> figure back. It was reinstated and the body then ran 6.15 of 6.00 blocks, so
> his fallback was applied: Table 2 moved to the appendix and the percent
> agreements moved into the figure caption. The body now carries **three
> figures and one table**, measured at 5.94 of 6.00 blocks. The figure counts
> and headroom above are the 2026-08-14 state, kept as a dated measurement.
