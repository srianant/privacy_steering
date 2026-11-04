# Title, abstract and Figure 1 sketch — for the advisor's agreement before the full draft

> Superseded 2026-11-04: the advisor agreed the story (letter 3); the title and the checks-first abstract
> now live in `main.tex` / `sections/abstract.tex` and the full draft is `main.pdf`. Kept for the record.

Drafted 2026-11-01. Every number below is sourced: `audit/bos_pooling/` (BOS test, probes, Step 3,
CIs, H7), `audit/caseval_known_answer/` (known-answer validation), `results/analysis/1b_matrix_triage__pre_bos_fix.*`
(the original matrix). Nothing here is from memory.

## Title (agreed 2026-11-04, advisor's wording)

**Four Checks Before Deploying a Steering Vector: Pipeline Artifacts in Activation Steering for Privacy**

Earlier candidates (superseded; they led with the collapse):

1. **How an 8-of-9 Steering Result Fell Apart: Four Pipeline Artifacts and the Checks That Catch Them**
2. A Coherence-Gated Audit for Activation Steering: Lessons from a Privacy-Steering Result That Did Not Survive
3. Destroyed Output Is Not Suppression: Auditing Deployability Claims for Steering Vectors

## Abstract (≈ 230 words)

Activation steering is attractive for deployment because it is weight-free and cheap, and steering
results are typically reported as a layer sweep with a cleanness gate and a downstream evaluator.
We report what happened when we audited our own such result: a per-PII steering profile that
appeared to suppress addresses, names and phone numbers in 8 of 9 (model × PII type) cells across
three backbones. Under committed protocols with predictions written before each run, the result
decomposed into four pipeline artifacts, each of which a reader of the original paper could not
have detected. (1) On Llama models, masked-mean pooling averages in the BOS token's massive
activations, so the "privacy direction" at early and mid layers was the BOS direction itself:
steering with that direction alone reproduces the deployed hook's suppression, and excluding the
BOS position drops the headline cosine from 0.993 to 0.068. (2) The cleanness gate had no
coherence condition, so repetition loops, which contain no PII, scored as perfect suppression
(drop 1.000, zero variance). (3) The vectors the sweep ranked were not the vectors deployed.
(4) The toxicity evaluator scored degenerate output: a 2.26× amplification measured on the shipped profile reproduces
exactly with 93% of steered continuations degenerate, and falls to 1.10× on coherent output. We
give the amended gate with worked examples, validate our corpus-asymmetry audit (CASEVal) on a
known-answer set (operational accuracy 0.60–0.67; it cannot detect the pooling artifact), and
report what survives: one modest, coherent effect (1B addresses, held-out drop 0.41, 95% CI
0.18–0.61, with caveats). The checks are cheap; the claim they would have prevented was not.

## Figure 1 sketch

`paper/figures/fig1_failure_points.tex` (TikZ, compiled to `fig1_failure_points.pdf`). Left to
right, the deployed steering pipeline as a row of five boxes; beneath four of them a red marker
with the artifact and a green box with the check. Right-hand end: what survives.

```
 corpora ──► extraction ──► layer sweep + gate ──► deploy ──► evaluate
                 │                 │                 │            │
            ① BOS pooling     ② no coherence    ③ ranked ≠     ④ evaluator scores
            cos .993→.068     loops = drop 1.0    deployed       degenerate output
                 │                 │                 │          2.26× → 1.10×
            check: exclude    check: degenerate  check: recompute  check: report
            BOS, re-measure   fraction ≤ 20%     vector from cache degenerate fraction
                                                                  beside every score
 survives: 1B addresses L16, drop 0.41 [0.18, 0.61], 23% degenerate
```

CASEVal sits under the "corpora" box as the corpus-asymmetry check, with its validated scope
stated in the caption: catches planted entity contamination, misses the pooling artifact.
