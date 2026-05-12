# Phase 10 — M6 deliverable closure verification

**Date**: 2026-05-12 · **M6 plan**: [`project_plan/M6_plan.md`](../../project_plan/M6_plan.md) · **Audit scope**: 27 named deliverables across L1–L4, F1–F5, T1–T3, R1–R3, M1–M6, M7–M8, X1–X5.

Verdict legend: ✅ shipped (matches spec) · ⚠ partial (renamed / relocated / page-count divergence / partial coverage) · ❌ missing · N/A (gated on a D-decision that resolved to drop).

## Closure table

| Step | Deliverable | Path | Exists? | Content check | Verdict |
|---|---|---|:---:|---|:---:|
| **L1** | literature_matrix.xlsx cols 12-17 populated | `docs/literature_matrix.xlsx` | ✓ (33 KB) | Phase 8 §C skipped (no .bib); M6 plan §L1 line 17 records **❌ dropped 2026-05-11** as a descope decision (M2 §Related Work drafts from `RQ_STATUS.md` + `ARCHITECTURE.md` + audit dossier instead) | N/A |
| **L2** | scope_ethics_memo with 7 sections | `docs/scope_ethics_memo.{md,pdf}` | ✓ both | `## ` H2 count: 8 (≥ 7 required) | ✅ |
| **L3** | environment_verified with ✓ for MPS / MLX / sae-lens / spaCy / Presidio / forward-pass | `docs/env_verified.txt` (renamed from `environment_verified.txt` per D5) | ✓ (2.8 KB) | MPS✓ MLX✓ sae_lens✓ spacy✓ presidio_analyzer✓ CLI smoke (extract-vectors / layer-sweep / hybrid-steer / orthogonalize) ✓; the literal phrase "forward-pass" is absent but the CLI smoke + 223-passed pytest suite cover the forward-pass acceptance via the project entry points | ✅ |
| **L4** | metric_plan with 15 metrics, 4 categories | `docs/metric_plan.md` | ✓ | 14 active metrics in the numbered table + Metric 15 explicitly dropped per D2 = 15 enumerated; 4 categories (A–D) ✓ | ✅ |
| **F1** | metrics.csv (16-column schema, thousands of rows) | `results/metrics.csv` | ✓ (47 MB) | 20 columns (header line) — ≥ 16 required; 282 906 rows (≫ thousands) | ✅ |
| **F2** | 4-baseline × 15-metric bar chart × 3 models | `results/figs/{alias}/eval/baselines_4cat_bar.png` × 3 (brief-stated) | ⚠ at alt path | 3 files exist at `results/figs/{alias}/baselines_4cat_bars.png` (renamed `bar` → `bars`, relocated up one level from `eval/`) | ⚠ |
| **F3** | layer × α heatmaps | `results/figs/{alias}/layer_sweep/heatmap_layer_alpha__{pii}.png` × 9 (brief-stated) | ⚠ at alt path | 9 files exist at `results/figs/{alias}/heatmaps/{pii}__layer_alpha_decomp.png` — the `MODULE_MODEL_TRACKER.md` row for `scripts/render_layer_alpha_decomp.py` documents the reframe ("from roadmap §5.2.3 figure type #1 'layer × α heatmap' to match the actual sweep strategy"); the deliverable shipped under the reframed name | ⚠ |
| **F4** | per-entity breakdown × 3 | `results/figs/{alias}/eval/per_entity_breakdown.png` × 3 (brief-stated) | ⚠ consolidated | 1 cross-model file at `results/figs/analysis/per_entity_breakdown.png` (deck.md slide C2 cites this single consolidated file via `../../results/figs/analysis/per_entity_breakdown.png`); per-alias splits not produced | ⚠ |
| **F5** | 4-category report × 3 | `results/{alias}/eval/4_category_report.md` × 3 | ✓ all 3 | 1B 93 lines, 8B 83 lines, Qwen3 83 lines | ✅ |
| **T1** | failure_taxonomy #5 wired (`pii_inferable` via LLM-judge) | `results/{alias}/eval/failure_taxonomy.md` × 3 | ✓ all 3 | 1B category #5: 3/20 = 15.0% (non-zero ✓); LLM-judge note on row 1 records *"Category #5 (`pii_inferable`) is wired via claude-sonnet-4-6 LLM-judge (T1, M6 Phase 4)"* | ✅ |
| **T2** | failure_taxonomy #6 wired (`tone_overrides_privacy` cell-level summary) | same files | ✓ | 1B category #6: 2/36 cells = 5.6% (non-zero ✓); cell-level signal from `rq3_step4_midtone__*.json` composability data | ✅ |
| **T3** | curated qualitative examples (≥20 rows, 6 modes) | spec'd `results/qualitative_examples_curated.md`; actual `results/analysis/qualitative_examples.md` | ⚠ renamed; 5 of 6 modes | 26 curated examples (≥ 20 ✓); covers 5 of 6 categories — category #6 `tone_overrides_privacy` is back-filled at cell-level summary (per `failure_taxonomy.md`) not via curated example excerpts | ⚠ |
| **R1** | reproduce.py multi-LLM | `reproduce.py` with `--model {1B,8B,Qwen3,all}` | ✓ | `ap.add_argument("--model", choices=ALL_MODELS + ["all"], …)` at line 185; `ALL_MODELS = list(MODEL_ALPHAS.keys())` at line 87 (3 backbones) | ✅ |
| **R2** | reproduce verification log (zero failed stages) | `docs/reproduce_verification_*.log` | ✓ 3 logs | grep `FAIL\|ERROR` returns 0 on all three logs (2026-05-11; full / 1B-only / hybrid-all) | ✅ |
| **R3** | notebooks decision (Option A: extract_vectors.ipynb; or B: removed) | `notebooks/extract_vectors.ipynb` | ✓ Option A | 11 KB notebook present (per M6 §R3 sub-option C); `notebooks/runners.ipynb` also retained per pre-existing pairing | ✅ |
| **M1** | manuscript §Introduction (~1 pp) | spec said `.tex`; actual `docs/manuscript/introduction.md` | ✓ md (per D3) | 44 lines; D3 decision (line 61 of M6 plan): ✅ Both — markdown source-of-truth + pandoc-rendered PDF (no raw `.tex` is in scope) | ✅ |
| **M2** | manuscript §Related Work (~1 pp) | `docs/manuscript/related_work.md` | ✓ | 48 lines | ✅ |
| **M3** | manuscript §Experimental Setup (~0.5 pp) | `docs/manuscript/experimental_setup.md` | ✓ | 56 lines | ✅ |
| **M4** | manuscript §Results (RQ2 / RQ1 / RQ3 / RQ4-sub / RQ5 order) | `docs/manuscript/results.md` | ✓ | 76 lines; Phase 9 §D markdown-surrogate check confirmed order matches RQ2 → RQ1 → RQ3 → RQ4-as-sub → RQ5 | ✅ |
| **M5** | manuscript §Analysis & Discussion (~1 pp) | spec'd `analysis_discussion.md`; actual `docs/manuscript/discussion.md` | ⚠ renamed | 33 lines; renamed from `analysis_discussion.md` → `discussion.md` (sections covered: cross-model analysis, audit-as-methodology motivation, failure modes, dual-use surface, deployment gating) | ⚠ |
| **M6** | manuscript §Safety & Ethics (~0.5 pp) | `docs/manuscript/safety_ethics.md` | ✓ | 51 lines | ✅ |
| **M7** | camera-ready PDF (6–8 pp) | spec'd `privacy_steering_camera_ready.pdf`; actual `docs/manuscript/manuscript.pdf` | ⚠ renamed; 29 pp | PDF exists (1.6 MB, 29 image objects embedded, last rendered 2026-05-12); page count is 29 — well above the 6–8 pp ACL spec because the current render is the default pandoc/`xelatex` 1-column layout, not the ACL-template 2-column layout — D3 calls for `pandoc manuscript.md --template=acl.tex -o manuscript.pdf` and the `acl.tex` template was not applied on the most recent render (no `acl.tex` is present anywhere in the repo) | ⚠ |
| **M8** | 6–8 slide presentation deck | spec'd `slides.pdf`; actual `docs/manuscript/deck.pdf` + `deck.pptx` | ⚠ renamed; 10 pp | deck.pdf 10 pages (≥ 6–8 spec by 2–4 pp); D4 decision: ✅ Both — marp markdown + Keynote/PowerPoint export; `deck.md` + `deck.pdf` + `deck.pptx` all present | ⚠ |
| **X1** | drop-rate footnote in methods.md | `docs/manuscript/methods.md` | ✓ | `methods.md:84` contains `### Drop-rate formula (footnote)`; `methods.md:127` references the formula sensitivity at the Qwen3-8B addresses cell α=4 | ✅ |
| **X2** | §A2 limitations refresh (zero "queued for next-pod" hits) | `docs/manuscript/limitations.md` | ✓ | `grep -c "queued for next-pod" docs/manuscript/limitations.md` returns 0 | ✅ |
| **X3** | RQ_STATUS / MODULE_MODEL_TRACKER moved to `project_plan/` | `project_plan/RQ_STATUS.md`, `project_plan/MODULE_MODEL_TRACKER.md` | ⚠ moved; 3 stale refs | Both moved (`docs/RQ_STATUS.md` does not exist); `git grep "docs/RQ_STATUS\.md" -- ':!audit/'` returns **3 stale refs** in `results/{alias}/eval/4_category_report.md` × 3 (single line each: *"Per-RQ verdicts: docs/RQ_STATUS.md (single source of truth for headline status)"*) — these would 404 once the move is committed and the old path is GC'd | ⚠ |
| **X4** | MODULE_MODEL_TRACKER synced (7 expected rows) | `project_plan/MODULE_MODEL_TRACKER.md` | ⚠ all present; 2 renamed | llm_judge ✓, aggregate_metrics_csv ✓, render_baselines_bar_chart ✓, render_layer_alpha_heatmap → **renamed** `render_layer_alpha_decomp.py` (line 183; explicit reframing-note documented inline), render_per_entity_breakdown ✓, render_4cat_report ✓, reproduce-multi-LLM → present as `reproduce.py (multi-LLM)` at line 188 (formatting variant) | ⚠ |
| **X5** | abstract scope verification (M6 X5 check at M7) | Phase 9 §C executed at markdown level | (covered by Phase 9 §C) | `project_plan/abstract_committed_scope.md` exists (M6 X5 binding spec); full claim-mapping deferred to .tex re-run; markdown-surrogate state recorded in Phase 9 §C of this audit | ⚠ |

## Summary

**M6 closure: 16/27 deliverables shipped, 10 partial, 0 missing (1 N/A — L1 dropped per descope decision).**

The 10 ⚠ partial cells are all **non-blocking quality variants** rather than missing content:
- **5 path/name divergences** (F2 `bar→bars` + relocated; F3 reframed to `layer_alpha_decomp` per `MODULE_MODEL_TRACKER` note; F4 consolidated to 1 cross-model figure instead of × 3; M5 `analysis_discussion`→`discussion`; T3 `qualitative_examples_curated`→`qualitative_examples`).
- **2 page-count overruns** (M7 manuscript.pdf at 29 pp vs spec 6–8 pp because `acl.tex` template not applied during the latest pandoc render — load-bearing fix for camera-ready submission; M8 deck.pdf at 10 pp vs spec 6–8 pp — mild overrun).
- **1 partial-coverage** (T3 curated examples cover 5 of 6 modes; mode #6 `tone_overrides_privacy` is back-filled at cell-level per failure_taxonomy.md design).
- **1 stale-reference residual** (X3 — 3 `docs/RQ_STATUS.md` refs in `4_category_report.md` × 3 need a path rewrite to `../../project_plan/RQ_STATUS.md` to close the move cleanly).
- **1 spec-vs-actual format gap** (X4 — 2 of 7 rows use slightly different names/format than the M6 spec but all 7 are present).

**Critical-path blockers**: zero ❌ in the table. The two camera-ready load-bearing items are M7 (apply `acl.tex` pandoc template to bring `manuscript.pdf` from 29 pp → 6–8 pp ACL-format) and X3-residual (rewrite the 3 stale `docs/RQ_STATUS.md` refs in `4_category_report.md` × 3). Both are mechanical fixes, not content gaps.
