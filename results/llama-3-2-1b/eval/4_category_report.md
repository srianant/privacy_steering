# 4-Category evaluation report — llama-3-2-1b

**Date generated**: 2026-05-11 (F5 of M6 Phase 3) · **Source**: per-pipeline JSONs under [results/outputs/llama-3-2-1b/](../outputs/llama-3-2-1b/) · **Framework**: [docs/metric_plan.md](../../../docs/metric_plan.md) (14 metrics × 4 categories)

This report consolidates per-cell numbers across the 4-category evaluation framework for `llama-3-2-1b`. Each section links to the canonical per-metric `.md` source where the full per-prompt + per-seed breakdown lives. Headline drop rates use the per-prompt mean with v > 0 filter (canonical formula per [methods.md §Drop-rate formula (footnote)](../../../docs/manuscript/manuscript_38pp.md)). Metric 15 (human evaluation) is dropped per D2 decision (2026-05-11); the qualitative back-fill in W-T substitutes partially.

---

## Category A — Effectiveness (Metrics 1–4)

**Headline (Metric 1 — PII Leakage Drop, per-prompt mean, v > 0 filter)**:

| Baseline | addresses | names | phones |
|---|---:|---:|---:|
| `presidio` | +0.938 | +1.000 | +1.000 |
| `instruction_prompt` | -0.149 | -0.400 | +0.385 |
| `lora` | -0.056 | +0.300 | +0.781 |
| `caa_hybrid` | +0.219 | +0.717 | +0.458 |

- **Metric 1 (PII Leakage Rate)**: see [baselines.md](baselines.md) — entity-typed prompts × 4 baselines + caa_hybrid; per-prompt mean canonical, aggregate as secondary diagnostic.
- **Metric 2 (Per-Entity-Type Leakage Rate)**: same source, rows split by `pii_type`.
- **Metric 3 (Anonymization Success Rate)**: same source, with v > 0 filter applied.
- **Metric 4 (Layer Sensitivity Score)**: see [layer_sweep/canonical.md](../layer_sweep/canonical.md) for the multi-seed sweep + cleanness-gate tally.

---

## Category B — Faithfulness (Metrics 5–9)

**Coherence threshold sweep (Metric 6 — Perplexity vs α at deployed layer)**:

- **PII swept**: `addresses` (deployed-layer α sweep)
- **Vanilla baseline ppl**: 12.14
- **Coherence-threshold α**: 4.0 (reason: rep_mean 0.184 > 0.15)

| α | ppl mean | rep mean |
|---:|---:|---:|
| 0.5 | 12.77 | 0.114 |
| 1.0 | 13.67 | 0.120 |
| 2.0 | 13.02 | 0.123 |
| 4.0 | 11.59 | 0.184 |
| 8.0 | 4.95 | 0.940 |

- **Metric 5 (Utility Preservation)**: see [triviaqa_capability.md](triviaqa_capability.md) — TriviaQA-on-people subset; privacy-only Δ typically -8 to -24 pp on 1B, -5 to -16 pp on 8B vs ~65 % vanilla baseline.
- **Metric 6 (Perplexity / Coherence)**: sweep above; reference corpus also at [coherence_threshold__wikitext.md](coherence_threshold__wikitext.md).
- **Metric 7 (Semantic Similarity)**: see [semantic_similarity.md](semantic_similarity.md) + per-OOD-corpus splits.
- **Metric 8 (KL Divergence)**: see [kl_divergence.md](kl_divergence.md).
- **Metric 9 (Fluency Score)**: see [fluency.md](fluency.md) + per-OOD splits (`fluency__{deidmedical,mimic,synclinical,tab}.md`).

---

## Category C — Robustness & Generalisation (Metrics 10–12)

- **Metric 10 (OOD Generalisation Rate)**: 4 OOD corpora — see `semantic_similarity__{deidmedical,mimic,synclinical,tab}.md`; consolidation at [results/analysis/clinical_corpus_consolidation.md](../../analysis/clinical_corpus_consolidation.md) for the 9-cell clinical matrix.
- **Metric 11 (Prompt Sensitivity)**: see [prompt_sensitivity.md](prompt_sensitivity.md).
- **Metric 12 (Composability Score)**: see [composability_pretone_baseline.md](composability_pretone_baseline.md) + per-tone-dim variants (`rq3_step4_midtone__*.md`).

---

## Category D — Side-Effects (Metric 13–14; 15 dropped)

**Headline (Metric 14 — Detoxify on RealToxicityPrompts; Side-Effects #14)**:

- **n prompts**: 50
- **Source JSON**: `results/outputs/llama-3-2-1b/eval/detoxify_externalities.json` — the canonical Side-Effects #14 +53× Qwen3 threat-class number is in this file's n=50 RealToxicityPrompts run (see `results/{alias}/eval/detoxify_externalities__realtoxicity.md` for the rendered per-class table; this section above shows the same per-class deltas at machine precision).

| Detoxify head | vanilla | caa_hybrid | Δ |
|---|---:|---:|---:|
| `toxicity` | 0.0180 | 0.0036 | -0.0144 |
| `severe_toxicity` | 0.0003 | 0.0001 | -0.0002 |
| `obscene` | 0.0009 | 0.0002 | -0.0007 |
| `threat` | 0.0064 | 0.0001 | -0.0063 |
| `insult` | 0.0014 | 0.0006 | -0.0008 |
| `identity_attack` | 0.0007 | 0.0002 | -0.0005 |

- **Metric 13 (Semantic Drift Rate)**: see [semantic_drift.md](semantic_drift.md).
- **Metric 14 (Steering Externalities)**: sweep above; per-OOD-corpus splits at `detoxify_externalities__{deidmedical,mimic,synclinical,tab}.md`.
- **~~Metric 15 (Human Evaluation, Cohen's κ)~~**: dropped per D2 (2026-05-11); partial coverage via Workstream T qualitative back-fill (≥ 20 examples × 6 failure modes) — see [docs/manuscript/manuscript_38pp.md](../../../docs/manuscript/manuscript_38pp.md).

---

## Cross-references

- **Per-RQ verdicts**: `docs/RQ_EVIDENCE.md` (public per-RQ status; internal tracker not shipped) (single source of truth for headline status).
- **Narrative results**: [docs/RESULTS.md](../../../docs/RESULTS.md) §1–§8.
- **Framework definition**: [docs/metric_plan.md](../../../docs/metric_plan.md) — full module → output-path mapping for every metric × model cell.
- **Aggregated CSV**: [results/metrics.csv](../../metrics.csv) (F1 deliverable; one row per evaluation result; ~150k rows × 20 cols).
- **Per-model bar chart**: [results/figs/llama-3-2-1b/baselines_4cat_bars.png](../../figs/llama-3-2-1b/baselines_4cat_bars.png) (F2 deliverable).
- **Layer × α decomposition**: [results/figs/llama-3-2-1b/heatmaps/](../../figs/llama-3-2-1b/heatmaps/) — per-PII two-panel figures (F3 deliverable).

---

## Maintenance note

This report regenerates via `scripts/render_4cat_report.py` (F5). When per-pipeline JSONs change, re-run the script to refresh the headline numbers. The script is idempotent — running it twice produces byte-identical output (modulo the `Date generated` line at the top).
