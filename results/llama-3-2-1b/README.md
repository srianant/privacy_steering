# Llama-3.2-1B (`meta-llama/Llama-3.2-1B`) — reference model

This folder holds every per-model result for `llama-3-2-1b` — the
project's reference / smallest model. Subfolders mirror the
`docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped) rows.

## Layout

| folder | what's in it |
|---|---|
| [`layer_sweep/`](layer_sweep/) | 31 layer-sweep result MDs spanning the (disentanglement × method × variant) matrix plus phones-only and multi_pronoun specials |
| [`vector_quality_check/`](vector_quality_check/) | 6-metric geometric audit per anonymisation method (`full__pronoun.md`, `full__placeholder.md`, `full__synthetic.md`) plus the per-PII-type-vs-uniform-config head-to-head (`per-pii-config.md`) |
| [`sae/`](sae/) | SAE probe outputs + the disentanglement-figs report |
| [`audit/`](audit/) | PII specificity audit (corpus-style robustness) + Pavlick survival (formality structural property) |
| [`eval/`](eval/) | downstream evaluations: tone steering, tone α-sweep, LoRA baseline, composability, names-rework, pilot context length, privacy orthogonalization, recipe-lockin summary, sanity check |

## Headline results (snapshot)

- **Layer-sweep matrix verdict:** 30/46 cells pass cleanness on this
  model (drop ≥ 0.5, std ≤ 0.10, ≥ 2/3 seeds agree); 0/46 land in the
  committed depth band. See
  [`../analyses/1b_matrix_triage.md`](../analyses/1b_matrix_triage.md)
  for ranked candidates and
  [`../analyses/1b_matrix_raw.md`](../analyses/1b_matrix_raw.md) for
  every cell with sub-criterion pass flags.
- **Per-PII-type-config head-to-head:** addresses lifted +0.51 OOD
  drop vs the uniform-config baseline at L03 dense-CAA — see
  [`vector_quality_check/per-pii-config.md`](vector_quality_check/per-pii-config.md).
- **SAE finding:** phones have 9/10 monosemantic features at L08 and
  L12 (area-code + 555-exchange detectors); see
  [`sae/disentanglement.md`](sae/disentanglement.md).

## Cross-references

- [`../../config/recipes/llama-3-2-1b.toml`](../../config/recipes/llama-3-2-1b.toml)
  — deployed config for this model
- [`../../audit/committed_criteria.md`](../../audit/committed_criteria.md)
  — committed hypotheses and cleanness criterion
- `docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped)
  — status matrix
