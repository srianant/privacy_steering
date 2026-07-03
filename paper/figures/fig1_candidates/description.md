# Figure 1 redesign — generator description + design constraints

## One-paragraph natural-language description (for a figure generator)

A horizontal end-to-end pipeline of six stages read left to right, connected by
arrows labeled only with the object passed between stages. Stage 1 "Contrastive
corpora": paired sensitive (x+) / anonymous (x-) text rows for three PII types.
Stage 2 "Vector extraction": per-layer mean-difference of activations,
masked-mean pooled, L2-normalised to a unit steering vector. Stage 3 "Layer
sweep + cleanness gate": an every-layer suppression sweep filtered by a
committed three-criterion gate. Stage 4 "CASEVal cross-corpus audit" is the
visual centerpiece — larger than every other stage and the only element in the
accent color — containing five small numbered chips (1 Length, 2 PROPN, 3 PII,
4 BM25-cos, 5 Logit-lens) and one emphasized verdict badge reading ">=2/5 fire
=> corpus-driven". Stage 5 "Deployment profile": one audited layer + coefficient
per PII type per model. Stage 6 "Evaluation": three models by four
out-of-domain corpora, with a safety side-effect probe. One dashed side branch
drops from Stage 5 to a small box "SAE feature ablation (1B phones only)".
Arrow labels in order: pairs -> v-hat(l) -> layers -> vectors -> hooks.

## Design constraints (advisor critique: too dense, too text-heavy, weak hierarchy, unclear flow)

- Each box: title + at most 3 short lines. No thresholds, no alpha values, no metric
  counts in the figure body — all absorbed into the caption.
- One accent color reserved exclusively for the CASEVal stage; all other stages neutral.
- The ">=2/5 fire => corpus-driven" verdict is the single emphasized text element.
- Uniform card widths for the five ordinary stages; CASEVal visibly larger.
- Arrows labeled only with the object passed: pairs, v̂(l), layers, vectors, hooks.
- Labels legible at single-column width.

## Provenance

paperbanana MCP tool not available in this environment (checked 2026-07-03);
candidates below are the sanctioned fallback: clean TikZ rebuilds implementing
the same reduced-text design. Candidate A = stacked chips + verdict banner;
Candidate B = two-column chips + diamond verdict, heavier central flow.
