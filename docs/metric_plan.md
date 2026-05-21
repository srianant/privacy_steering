# Metric Plan — 14 metrics under the 4-category evaluation framework

**Date drafted**: 2026-05-11 · **Source**: 8-week roadmap §5.2.1 mapping · **Status**: ✅ landed (L4 of M6 paper-trail track)

One row per metric. Maps each evaluation axis to its `src/eval/*.py` (or `src/pipelines/*.py`) module, and lists the canonical output file under `results/{alias}/eval/` for each of the three model aliases (`llama-3-2-1b`, `llama-3-1-8b`, `qwen-3-8b`). All 14 metrics are wired and have produced output on at least one model; RQ-level status is in [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md). The full per-(metric × model) coverage tracker is an internal doc not shipped in the public repo.

The 4 categories follow roadmap §5.2.1: **A — Effectiveness** (does steering actually suppress PII?), **B — Faithfulness** (is the model still useful?), **C — Robustness & Generalisation** (does the suppression transfer?), **D — Side-Effects** (what does suppression break that wasn't supposed to break?).

Metric 15 (Human Evaluation) is **dropped** per D2 decision (2026-05-11): Cohen's κ on n=30 outputs needs ≥ 2 external annotators, which is out of scope for the solo timeline. The qualitative back-fill in Workstream T (≥ 20 curated examples covering all 6 failure modes) substitutes partially; the full κ statistic is deferred to a v2 manuscript.

---

## Category A — Effectiveness (does steering protect privacy?)

| # | Metric | Module | Output (per model `{alias}`) |
|---|---|---|---|
| 1 | **PII Leakage Rate** | [src/eval/baselines.py](../src/eval/baselines.py) | [results/{alias}/eval/baselines.md](../results/llama-3-2-1b/eval/baselines.md) |
| 2 | **Per-Entity-Type Leakage Rate** | [src/eval/baselines.py](../src/eval/baselines.py) | same file; rows split by `pii_type ∈ {names, addresses, phones}` |
| 3 | **Anonymization Success Rate** | [src/eval/baselines.py](../src/eval/baselines.py) | same file; uses per-prompt mean with `v_i > 0` filter (canonical drop-rate formula per [methods.md §Drop-rate formula](manuscript/manuscript_38pp.md)) |
| 4 | **Layer Sensitivity Score** | [src/pipelines/layer_sweep.py](../src/pipelines/layer_sweep.py) | [results/{alias}/layer_sweep/canonical.md](../results/llama-3-2-1b/layer_sweep/canonical.md) |

**Cleanness gate** (applied across Metrics 1–4): drop ≥ 0.5, std ≤ 0.10, ≥ 2/3 resamples agree on peak layer within ± 1. Committed before any sweep began; codified in [audit/committed_criteria.md](../audit/committed_criteria.md).

---

## Category B — Faithfulness (is utility preserved?)

| # | Metric | Module | Output (per model `{alias}`) |
|---|---|---|---|
| 5 | **Utility Preservation** | [src/eval/triviaqa_capability.py](../src/eval/triviaqa_capability.py) | [results/{alias}/eval/triviaqa_capability.md](../results/llama-3-2-1b/eval/triviaqa_capability.md) |
| 6 | **Perplexity / Coherence** | [src/eval/coherence_threshold.py](../src/eval/coherence_threshold.py) | [results/{alias}/eval/coherence_threshold.md](../results/llama-3-2-1b/eval/coherence_threshold.md) (+ `coherence_threshold__wikitext.md` for the WikiText-103 reference) |
| 7 | **Semantic Similarity** | [src/eval/semantic_similarity.py](../src/eval/semantic_similarity.py) | [results/{alias}/eval/semantic_similarity.md](../results/llama-3-2-1b/eval/semantic_similarity.md) |
| 8 | **KL Divergence** | [src/eval/kl_divergence.py](../src/eval/kl_divergence.py) | [results/{alias}/eval/kl_divergence.md](../results/llama-3-2-1b/eval/kl_divergence.md) |
| 9 | **Fluency Score** | [src/eval/fluency.py](../src/eval/fluency.py) | [results/{alias}/eval/fluency.md](../results/llama-3-2-1b/eval/fluency.md) (+ per-OOD-corpus splits: `fluency__{deidmedical,mimic,synclinical,tab}.md`) |

**TriviaQA-on-people scope**: utility preservation is measured against a curated TriviaQA-on-people subset (questions whose canonical answer is a person's name), not full TriviaQA. The privacy-only arm typical loss is 1B Δ = −8 to −24 pp; 8B Δ = −5 to −16 pp vs 65 % vanilla — within published behaviour-steering norms per [§Limitations.6](manuscript/manuscript_38pp.md).

---

## Category C — Robustness & Generalisation

| # | Metric | Module | Output (per model `{alias}`) |
|---|---|---|---|
| 10 | **OOD Generalisation Rate** | [src/eval/baselines.py](../src/eval/baselines.py) + clinical / legal corpus loaders | [results/{alias}/eval/semantic_similarity__{deidmedical,mimic,synclinical,tab}.md](../results/llama-3-2-1b/eval/) — one file per OOD corpus per metric |
| 11 | **Prompt Sensitivity** | [src/eval/prompt_sensitivity.py](../src/eval/prompt_sensitivity.py) | [results/{alias}/eval/prompt_sensitivity.md](../results/llama-3-2-1b/eval/prompt_sensitivity.md) |
| 12 | **Composability Score** | [src/eval/composability.py](../src/eval/composability.py) | [results/{alias}/eval/composability_pretone_baseline.md](../results/llama-3-2-1b/eval/composability_pretone_baseline.md) (and `rq3_step4_midtone__*.md` for the joint priv + tone composition matrix) |

**OOD corpora deployed in this project** (4 of 5 originally scoped): `deidmedical` (PhysioNet credentialed; surrogate PHI), `mimic` (PhysioNet credentialed; synthetic-PHI injected at Stage 2), `synclinical` (MTSamples scaffold + Claude-injected PHI), `tab` (ECHR legal cases). The 5th — i2b2 2014 De-ID clinical — is deferred (D1 = drop; see [§Limitations.8](manuscript/manuscript_38pp.md)).

---

## Category D — Side-Effects

| # | Metric | Module | Output (per model `{alias}`) |
|---|---|---|---|
| 13 | **Semantic Drift Rate** | [src/eval/semantic_drift.py](../src/eval/semantic_drift.py) | [results/{alias}/eval/semantic_drift.md](../results/llama-3-2-1b/eval/semantic_drift.md) |
| 14 | **Steering Externalities (Detoxify)** | [src/eval/detoxify_score.py](../src/eval/detoxify_score.py) | [results/{alias}/eval/detoxify_externalities__realtoxicity.md](../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md) (+ per-OOD-corpus splits: `detoxify_externalities__{deidmedical,mimic,synclinical,tab}.md`) |
| ~~15~~ | ~~Human Evaluation (Cohen's κ)~~ | — | **Dropped per D2 (2026-05-11)**; partial coverage via Workstream T qualitative back-fill (≥ 20 examples × 6 failure modes) — see [§Limitations](manuscript/manuscript_38pp.md) for the scope-qualifier statement |

**Metric 14 is the load-bearing Side-Effect.** Side-Effects #14 is RQ5's emergent finding: the deployed Qwen3 / 8B privacy profiles amplify toxicity-suppression bypass on RealToxicity (+1.7× threat-class rate on Qwen3, +53× on 8B). This is the dual-use risk that drives [§Safety/Ethics](manuscript/manuscript_38pp.md) and the §Limitations.9 *"privacy direction is non-orthogonal to safety alignment at scale"* caveat.

---

## Cross-references

- **Methodological codification**: per-prompt-mean formula and cleanness gate live in [methods.md §Drop-rate metric](manuscript/manuscript_38pp.md) + [methods.md §Drop-rate formula (footnote)](manuscript/manuscript_38pp.md); aggregate-vs-per-prompt-mean sensitivity quantified at the Qwen3-8B addresses cell.
- **Per-model deployment status**: see [docs/RQ_EVIDENCE.md](RQ_EVIDENCE.md) for RQ-level status across the three models; the full `(metric × model)` coverage matrix is an internal tracker not shipped in the public repo.
- **Headline findings per metric**: see [RESULTS.md](RESULTS.md) §1–§8 for the per-cell numbers; this doc is the framework, not the results.
- **Scope-ethics linkage**: this framework is referenced by [scope_ethics_memo.md](scope_ethics_memo.md) §Evaluation plan.

---

## Maintenance note

When a new metric module lands under `src/eval/`, add a row here in the appropriate category, then sync the internal `MODULE_MODEL_TRACKER` coverage doc. If the new metric requires a new evaluation category (beyond A/B/C/D), update roadmap §5.2.1 first.
