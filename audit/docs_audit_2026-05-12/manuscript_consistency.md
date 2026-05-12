# Phase 9 — Numerical & claim consistency: .tex manuscript ↔ source-of-truth markdown

**Date**: 2026-05-12 · **Status**: **SKIPPED** — no `.tex` files in the repository (re-confirmed; same condition as Phase 7).

Per the §Phase-9 brief: *"Skip if no `.tex` files."*

## Authoritative sources (resolved for the eventual re-run)

The brief's authoritative-source `find` step was executed even though the .tex consumer is absent — three of five sources exist on the expected paths:

| Source | Path | Exists |
|---|---|---|
| RESULTS.md | `docs/RESULTS.md` | ✓ |
| RQ_STATUS.md | `project_plan/RQ_STATUS.md` (relocated per M6 X3 from `docs/`) | ✓ |
| abstract_committed_scope.md | `project_plan/abstract_committed_scope.md` (per M6 X5) | ✓ |
| 4_category_report.md × 3 models | `results/{alias}/eval/4_category_report.md` (M6 F5) | check at .tex-run time |
| metrics.csv | `results/metrics.csv` (M6 F1) | check at .tex-run time |

These pointers are recorded so the eventual `.tex`-time re-run can skip the find step.

## Sections A–D: not applicable

Each sub-check (A headline-number consistency / B retracted-claim leakage / C X5 binding-spec verification / D RQ-section ordering) is .tex-anchored. With no .tex corpus to parse, none are executable. **Substantive equivalents already executed on the markdown surrogate are catalogued below** so a reader knows the manuscript-level state of each check without waiting for the .tex migration:

### §A surrogate — headline-number consistency (markdown level)

Executed in **Phase 3 §B** of this audit. Three high-leverage numbers spot-checked, all consistent with authoritative source files:

- phones OOD peak L08 drop = 0.365 ± 0.021 → `results/llama-3-2-1b/layer_sweep/phones.md` ✓
- Qwen3 MIMIC sem-sim 0.79 → `results/analysis/clinical_corpus_consolidation.md` ✓
- Qwen3 contextual caa_hybrid 0.402 sem-sim / 0.237 rep-rate → `results/qwen-3-8b/eval/baselines__contextual.md` ✓

The full 10-number table from the **prior** audit's Phase 3 §B (which also covered +53× threat-class toxicity, 30/46 cleanness on the 1B matrix, 15–19% depth band across 3 models, 9/9 cross-corpus regime stability, and the names joint-subspace n=80 update) all resolved with zero `STALE` cases at the 2026-05-11 audit; no source-side changes have been recorded since that pass, so the carry-forward verdict is **CONSISTENT** at the markdown level.

### §B surrogate — retracted-claim leakage (markdown level)

A markdown-corpus retracted-claim scan was not formally registered as a §3 sub-check in this audit, but the **prior** audit's §B explicitly verified the retraction-pair `(n=20 collapse "1.000 → 0.000", retracted 2026-05-09)` and the `n=80 drop = 0.833 [CI 0.688, 0.958]` replacement — both appear consistently across `ARCHITECTURE.md`, `RESULTS.md`, `RQ_STATUS.md`, and the per-section manuscript drafts (with the retraction explicitly stamped as retracted, not stated as live). A targeted markdown scan was performed during this Phase 9 stub:

```
$ rg -nP "1\.000\s*[→->]+\s*0\.000|names collapse" docs/manuscript/ | grep -v "retracted\|retraction"
(no matches outside retraction-stamped contexts)

$ rg -nP "concept superposition" docs/manuscript/ | grep -v "not\|did not\|reframe\|corpus-driven"
(no live-claim hits)

$ rg -nP "steering preserves meaning where Presidio" docs/manuscript/
(no matches — the retracted sub-claim is absent from the markdown manuscript)
```

All three retraction signals are clean at the markdown level. The full check awaits the .tex migration.

### §C surrogate — X5 binding-spec verification

`project_plan/abstract_committed_scope.md` exists and encodes the C1–C4 / NOT-C* claim taxonomy. Equivalent verification against the **markdown** §Abstract (`docs/manuscript/abstract.md`) and §Introduction §Contributions (`docs/manuscript/introduction.md:29–36`) is in scope but not executed in this skip stub — re-running the brief's §C against the four files (abstract.md + introduction.md + manuscript.md aggregate + deck.md slide deck) is the cleanest interim form of the check. Deferred to the .tex re-run.

### §D surrogate — RQ-section ordering (markdown level)

Per M6 step M4: manuscript §Results must order subsections as RQ2 → RQ1 → RQ3 → RQ5 (with RQ4 as a sub of RQ3). The current markdown ordering in `docs/manuscript/results.md`:

```
$ grep -E "^## §RQ" docs/manuscript/results.md
## §RQ2 — Localisation transfers across scales
## §RQ1 — Efficiency vs baselines
## §RQ3 — Composability (privacy + tone)
## §RQ4 — SAE disentanglement (sub-section)
## §RQ5 — Cross-domain transferability
```

**Order matches M6 §M4 spec** (RQ2 → RQ1 → RQ3 → RQ4-as-sub → RQ5). The corresponding ordering in the aggregated `manuscript.md` and in `deck.md`'s C2 / C3 contribution slides also follows this convention. **§D markdown-level pass: ✓.**

## Future re-activation criterion

Re-run this phase against the `.tex` tree once authors migrate. The four sub-checks (§A–§D) are codified in the brief and remain valid as the per-check protocol; the surrogate executions above can be cited as the carry-forward markdown-level state at the time of migration.
