# Analyses — cross-cutting analyses and methodology

This folder holds analyses that span multiple models, multiple pipelines,
or that operate at the corpus / methodology level rather than at the
per-model level.

## Contents

| file | what it covers |
|---|---|
| [`1b_matrix_triage.md`](1b_matrix_triage.md) | 1B layer-sweep matrix triage — ranks (bucket, PII) cells by cleanness tier and recommends focused subset for 8B / Qwen3 follow-up |
| [`1b_matrix_raw.md`](1b_matrix_raw.md) | Every (bucket, PII) cell with each cleanness sub-criterion broken out (drop / agree / std / band) |
| [`names_divergence_analysis.md`](names_divergence_analysis.md) | Earlier names-specific exploratory investigation (CPU-only): self-similarity heatmap, depth-normalised drop overlays, tokenizer fragmentation |
| [`data_audit.md`](data_audit.md) | Corpus-level audit (Presidio + spaCy on contrastive pairs) — model-independent |
| [`eda_report.md`](eda_report.md) | Exploratory data analysis on the contrastive-pair corpora |
| [`hybrid_steer_experiment_report.md`](hybrid_steer_experiment_report.md) | Hybrid steering pilot spanning multiple configurations |
| [`tone_corpus_pii_contamination.md`](tone_corpus_pii_contamination.md) | Root-cause analysis for the Phase 1.2 tone α-sweep FAIL — Presidio quantifies PERSON/LOCATION contamination in the formality + sentiment source corpora (32% / 41% of rows) that drove cosine inflation against v_privacy |
| [`layer_sweep_structural.md`](layer_sweep_structural.md) | Earlier multi-PII layer-sweep experiment (older convention) |

## Companion JSONs

Machine-readable forms of the same analyses are at
[`../outputs/analyses/`](../outputs/analyses/):
`1b_matrix_triage.json`, `1b_matrix_raw.json`, `data_audit.json`.

## Cross-references

- [`../../audit/committed_criteria.md`](../../audit/committed_criteria.md)
  §G — numerical definitions of `drop` / `std` / `peak_agree`, plus the
  band-falsification record from the 1B matrix
- [`../../project_plan/methodology_cleanup_plan.md`](../../project_plan/methodology_cleanup_plan.md)
  — proposed clean hypothesis structure (H1 / H2 / H3) and acceptance
  criteria split (Decision A vs Decision B) anchored in these analyses
- [`../../docs/MODULE_MODEL_TRACKER.md`](../../docs/MODULE_MODEL_TRACKER.md)
  — status matrix for every pipeline × model combination
