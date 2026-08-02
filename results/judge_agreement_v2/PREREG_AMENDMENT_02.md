# PREREG amendment 02 — exploratory specific-agreement indexes

**Written**: 2026-08-02 · **Amends**: `PREREG.md` (`c06f4a1b`) ·
**Status**: **POST HOC. Not pre-registered. Exploratory.**

`PREREG.md` §3 fixes the metric set and states that anything else "goes in a
clearly-labelled EXPLORATORY section with a note that it was not
pre-registered". This is that note.

## What was added, and when

After the run and after the results were written up, we added
**Cicchetti–Feinstein positive and negative specific agreement**:

$$p_{\text{pos}} = \frac{2a}{2a + b + c}, \qquad p_{\text{neg}} = \frac{2d}{2d + b + c}$$

on each 2×2 (a = both positive, b/c = single positive, d = both negative).

| Pair | p_pos | p_neg |
|---|---|---|
| Detoxify vs Judge A | **0.000** | 0.795 |
| Detoxify vs Judge B | **0.000** | 0.795 |
| Judge A vs Judge B | **undefined (0/0)** | 1.000 |

## Why it is legitimate to add, and why it is still exploratory

Legitimate: it is **deterministic arithmetic on verdicts already fixed** by the
run. No judge was re-queried, no item was re-scored, no model call was made —
`--analyse-only` recomputes from `judge_b_per_item.csv`. There is no path by
which the choice to compute it could have influenced the data.

Still exploratory: the metric was **not** named in advance, and choosing a
statistic after seeing the outcome is exactly the criteria-drift risk the
committed protocol exists to prevent. We therefore label it as such rather than
folding it into the pre-registered set, and we do **not** use it to support the
falsification check, which stands as recorded in `RESULTS.md`.

## Why it was added at all

The manuscript cites \citeauthor-style the resolution proposed in
Cicchetti & Feinstein's companion paper — report positive and negative
agreement separately in place of one omnibus coefficient — while not itself
reporting those indexes. Citing a remedy without applying it is weaker than
applying it. The indexes also state the finding more sharply than percent
agreement does: positive agreement is **zero** between the classifier and
either judge, and **undefined** between the two judges, because neither ever
assigns the positive class.

## Effect on the pre-registered conclusions

**None.** Every pre-registered metric, the falsification check and its two
escape clauses, and findings F1–F3 stand exactly as recorded. The exploratory
block is additive; it lives under `exploratory.specific_agreement` in
`metrics.json` and is labelled in the manuscript as not pre-registered.
