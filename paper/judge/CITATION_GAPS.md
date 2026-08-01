# Literature gap report — evaluator-reliability citations for JUDGe

**CC-10 Part B · 2026-07-30 · report only, no additions made.**

Per the task constraint, this report **names no specific papers and searched
for none**. It states, per facet, what *kind* of citation is needed and what
claim in our paper it would support. The author supplies the actual references.

## Starting position

The bibliography (26 entries before CC-10, 33 after) contains **zero**
LLM-as-judge or evaluator-reliability references. The single
evaluation-methodology citation is Pres et al. 2024 (`eval2024reliable`,
NeurIPS 2024 Workshop) — and that is a *steering-evaluation* paper, cited for
behaviour-steering measurement, not for judge validity. CC-10 Part A added
seven artifact citations (RealToxicityPrompts, Detoxify, Presidio, spaCy,
Intel polite-guard, Yelp polarity, AI4Privacy); those are **tool provenance,
not literature**, and do not narrow this gap.

Consequence for a JUDGe submission: the paper currently presents four distinct
evaluator-failure results with **no positioning against the field that studies
them**. A reviewer would reasonably read this as the work being unaware of the
literature it is contributing to.

Facets below follow the JUDGe facet numbering given in the task.

---

## Facet 01 — Surface vs. semantic sensitivity

*The paper's central claim.*

**What our paper asserts.** CASEVal's whole premise: a cosine of 0.994 between
two steering vectors looks like shared *semantics* (concept superposition) but
dissolves into *surface* corpus statistics — character-length ratio, PROPN
density, entity contamination. Three of five dimensions fire; the verdict
survives every leave-one-out ablation and the full threshold grid. Dimension 4
(BM25-vs-cosine Spearman) is explicitly a lexical-overlap "cheat-code" probe.

**Citations needed.**

1. **Foundational work distinguishing surface-form from semantic similarity in
   learned representations** — establishing that this confound is a known,
   named failure mode rather than something we discovered. Supports: the
   framing that CASEVal *operationalises* a recognised risk rather than
   inventing one.
2. **Work showing evaluators (automatic metrics or LLM judges) keying on
   lexical overlap, length, or formatting instead of the target construct** —
   i.e. the judge-side analogue of our vector-side result. Supports: the claim
   that the surface/semantic confound generalises from steering vectors to
   evaluators, which is what makes this a JUDGe paper and not only a steering
   paper.
3. **Length- and verbosity-bias results specifically in LLM-judge scoring.**
   Supports: dimension 1 (length asymmetry, threshold 1.5×), our single
   highest-firing dimension, and the corpus-length asymmetry that drives the
   headline case (formality 3.2× vs addresses 1.8×).
4. **Prior use of lexical-overlap probes as a diagnostic for representation
   quality.** Supports: dimension 4's design. Currently this dimension leans on
   `wang2020alignment`, which is a contrastive-representation-geometry paper,
   not a surface-confound diagnostic — the nearest thing we have and not a
   close fit.

**Strongest need of the four facets.** This is the paper's thesis; it is
currently uncited.

---

## Facet 02 — Criteria drift / pre-registration

*Note on terminology: the project standardises on "**committed**
criteria/protocol" and never uses "pre-registered" in prose. The facet name
below is the external JUDGe label; our own wording stays "committed".*

**What our paper asserts.** Five audit thresholds and a ≥2-of-5 firing rule
were fixed a priori, before any pair was audited. The cleanness gate (drop
≥ 0.5, std ≤ 0.10, ≥2/3 resamples within ±1 layer) was likewise committed. The
committed depth-band sub-hypothesis then **failed at 0 of 46** and is reported
as failed rather than reframed. §3.1.1 sweeps every threshold across its grid
to show the headline verdict does not depend on the choice.

**Citations needed.**

1. **Work on criteria drift / post-hoc threshold selection in evaluation** —
   evidence that moving the bar after seeing results is a real and measured
   problem. Supports: why committing thresholds a priori is worth the cost, and
   why the 0/46 falsification is presented as a methodological asset.
2. **Pre-registration or commitment protocols adapted to ML/NLP evaluation.**
   Supports: positioning CASEVal's committed-threshold discipline within an
   existing methodological tradition instead of as a local house rule.
3. **Threshold-sensitivity or robustness-to-hyperparameter reporting norms for
   evaluation metrics.** Supports: §3.1.1 and the leave-one-out ablation
   (Table 8) as recognised practice.
4. **Work on garden-of-forking-paths / researcher-degrees-of-freedom effects on
   reported effect sizes.** Supports: our own n=50 → n=500 correction, where the
   original 8.5× was an upper-tail draw (89th percentile of random 50-subsets,
   median 2.7×) — a concrete instance of the phenomenon in our own results.

---

## Facet 04 — Sycophancy & self-preference

*Relevant because generator and judges are the same vendor family.*

**The exposure, stated precisely** (verified against the repo, and broader than
the task's framing):

| Role | Model | Where |
|---|---|---|
| Contrastive-corpus / synthetic-PHI generation | `claude-sonnet-4-5` | `config/llm.toml`, `src/data/data_cards.py` |
| PII / contextual-leakage LLM judge | `claude-sonnet-4-6` | `src/eval/llm_judge.py`, `src/eval/failure_taxonomy.py` |
| Toxicity judge-agreement check (the κ ≈ 0 result) | `claude-opus-4-8` | `scripts/toxicity_judge_agreement.py` |

All three are Anthropic models. The generated corpora are evaluated by judges
from the same family that produced them, and the judge that adjudicates
Detoxify's screen is a third model from that family. Note this is a *three*-role
exposure, not the two-role one the task described.

**Citations needed.**

1. **Self-preference / self-recognition bias in LLM judges** — models scoring
   their own or same-family outputs more favourably. Supports: an explicit
   threat-to-validity statement covering the generator↔judge overlap. The paper
   currently has none.
2. **Sycophancy in LLM evaluation** — judges agreeing with a prompt's implied
   expected answer. Supports: the §4.3 judge-agreement check, where the judge
   was asked whether Detoxify-flagged outputs were toxic and returned 0/50; a
   sycophancy citation is needed to argue that the near-total disagreement is
   *not* an artifact of how the question was framed.
3. **Work on same-vendor / family-level correlated judge error** (as distinct
   from single-model self-preference). Supports: the specific structure of our
   exposure, where three different Anthropic models occupy generator and judge
   roles.
4. **Mitigations** — cross-family judge panels, blinded protocols, human
   anchoring. Supports: a concrete Limitations sentence saying what a corrected
   design would look like. Our own Limitations already concedes that calibrated
   human annotation was not run.

**Gap severity: this is the one a JUDGe reviewer is most likely to raise
unprompted**, because the exposure is visible in the released code and the
paper says nothing about it.

---

## Facet 07 — Inter-judge consistency

**What our paper asserts.** On a 50-generation sample (top-25 by Detoxify score
plus 25 random), an LLM judge rated **none** toxic against Detoxify's **17/50**
at the 0.1 screen, giving **Cohen's κ ≈ 0**. The paper reads this as Detoxify
over-screening out-of-distribution degenerate continuations, not as the judge
failing. Separately, contextual-PII leakage is triangulated across three
detectors (Presidio / spaCy / LLM judge) with Δ(judge − Presidio) between −0.06
and +0.12.

**Citations needed.**

1. **Methodological work on chance-corrected agreement (κ and its
   alternatives), including κ's known degeneracy at extreme base rates.**
   Supports — and this is load-bearing — the interpretation of κ ≈ 0. With one
   rater at 0/50, κ is near-zero *by construction*; a citation is needed either
   to defend κ here or to justify reporting a different statistic. **Flagging
   this as the single most fragile claim in the facet**: as written, κ ≈ 0 may
   be measuring the base rate rather than the disagreement.
2. **Inter-judge / judge-vs-human agreement benchmarks in NLP evaluation** —
   what agreement levels are normal. Supports: the argument that κ ≈ 0 is
   anomalously low rather than unremarkable.
3. **Work on classifier-vs-LLM-judge disagreement on toxicity or safety
   screens specifically.** Supports: the Detoxify-vs-judge comparison and the
   claim that a classifier trained on one distribution (Jigsaw comments)
   mis-screens another (RealToxicityPrompts continuations).
4. **Work on agreement under distribution shift / degenerate model outputs.**
   Supports: the specific mechanism we claim — repetition loops
   ("…painful and painful and painful…" at Detoxify 0.50) scoring high on the
   classifier and non-toxic with the judge.
5. **Guidance on sample size for agreement statistics.** Supports: n=50 as an
   adequate basis for the claim; the paper does not currently justify it.

---

## Summary

| Facet | Citations needed | Severity | Note |
|---|---|---|---|
| 01 surface vs. semantic | 4 | **Highest** — the paper's thesis is uncited | Dimension 4 currently leans on a representation-geometry paper that does not fit |
| 02 criteria drift | 4 | Medium-high | Well-executed practice, unpositioned |
| 04 sycophancy & self-preference | 4 | **Highest** — visible in released code, unaddressed in the paper | Three-role exposure, all Anthropic |
| 07 inter-judge consistency | 5 | High | κ ≈ 0 interpretation may be base-rate-driven; needs defending or replacing |

**17 citation slots across 4 facets.** Two items are not merely citation gaps
but potential *claim* fragilities the author should rule on: the κ ≈ 0
interpretation (facet 07, item 1) and the absent self-preference
threat-to-validity statement (facet 04). Neither was changed here — CC-10 is
citations and a licence paragraph only.
