# Phase 12 — Auto-fixes applied

**Date**: 2026-05-12 · **Audit window**: 2026-05-11 (prior) → 2026-05-12 (this run) · **Auto-fix commit**: [`d0660f2f`](https://example.invalid/commit/d0660f2f) (in-window)

This Phase 12 invocation produced **no new auto-fixes**. All unambiguously fixable broken-link rows from `internal_links_status.csv` were applied earlier in the audit window via commit `d0660f2f` (Phase 2-1 closure, 9 of 10 rows repaired). The remaining 1 broken-link row is an intentional placeholder retained by design.

## Auto-fix audit-window summary

| Source CSV row | File | Line | Old target | New target | Commit |
|---|---|---:|---|---|---|
| internal_links_status.csv | `README.md` | 27 | `results/M3_week1_summary.md` | `results/llama-3-2-1b/eval/recipe_lockin_summary.md` | d0660f2f |
| internal_links_status.csv | `README.md` | 31 | `results/figs/diagnostics/summary_L12.png` | `results/figs/llama-3-2-1b/vector_quality_check/summary_L12.png` | d0660f2f |
| internal_links_status.csv | `README.md` | 35 | `results/figs/diagnostics/m5_spearman.png` | `results/figs/llama-3-2-1b/vector_quality_check/sp_spearman.png` | d0660f2f |
| internal_links_status.csv | `README.md` | 45 | `results/diagnostics_v0_vs_v1_vs_v2.md` | `results/llama-3-2-1b/vector_quality_check/full__pronoun.md` | d0660f2f |
| internal_links_status.csv | `README.md` | 93 | `results/diagnostics_v0_vs_v1_vs_v2.md` | `results/llama-3-2-1b/vector_quality_check/full__pronoun.md` | d0660f2f |
| internal_links_status.csv | `docs/manuscript/experimental_setup.md` | 21 | `docs/manuscript/data_cards/` | `../data_cards/` (relative to file location) | d0660f2f |
| internal_links_status.csv | `docs/manuscript/manuscript.md` | 124 | `docs/manuscript/data_cards/` | `../data_cards/` | d0660f2f |
| internal_links_status.csv | `docs/manuscript/manuscript.md` | 348 | `results/llama-3-1-8b/orthogonalization` (brace-pattern broken) | `../../results/llama-3-1-8b/eval/privacy_orthogonalization.md` (+ Qwen3 split) | d0660f2f |
| internal_links_status.csv | `docs/manuscript/results.md` | 48 | same as 348 | same fix | d0660f2f |

`git diff --stat d0660f2f`:
```
 README.md                             | 19 ++++++++++---------
 docs/manuscript/experimental_setup.md |  2 +-
 docs/manuscript/manuscript.md         |  4 ++--
 docs/manuscript/manuscript.pdf        | Bin 1696597 -> 1696734 bytes
 docs/manuscript/results.md            |  2 +-
 5 files changed, 14 insertions(+), 13 deletions(-)
```

(The PDF byte-change is the side-effect of re-rendering `manuscript.md` after the link fix — pandoc regenerated the PDF; the link fix itself is in the markdown source.)

## Phase 12 re-verification

Re-running the resolver against the current on-disk state of every CSV-flagged file:

- **9/10 rows now resolve** (`README.md:27,31,35,45,93`; `docs/manuscript/experimental_setup.md:21`; `docs/manuscript/manuscript.md:124,348`; `docs/manuscript/results.md:48`).
- **1/10 row remains intentionally broken**: `docs/ARCHITECTURE.md:855` — the line is project-maintenance prose explaining the link-formatting convention: *"Cross-references. Standardized repo-file references to the `[\`path/to/file.md\`](../path/to/file.md)` Markdown-link form ..."*. The `[path/to/file.md](../path/to/file.md)` substring is an inline literal example of the convention itself, not an active link to fix. Per the Phase 12 brief's auto-fix exclusion list (*"Anything that would change documentation prose semantically"* — interpreted as the spirit of the "high-visibility prose" exclusion), this row is **flagged-only**, never auto-fixed.

## Other phases — auto-fix eligibility

| Phase | Findings | Auto-fix this run? | Why |
|---|---|---|---|
| §3 content_accuracy | 24 docs/ findings (including §C inversion, §D unused bibkeys, §E terminology) | **No** | Brief excludes `content_accuracy.md` cross-doc items as flag-only; §D unused-bibkey + §E terminology require prose edits (manuscript-bound). |
| §4 manuscript leakage | 0 prose hits | No fixes needed | Nothing to fix. |
| §5 data-card conformance | 7 deviations | **No** | 6 are `## Size + ## Composition → ## Size & composition` heading merges (structural, not typo); 1 is the `mimic_inject` TBD-placeholder per the data card's own *"script-name TBD"* annotation. Both author-decisions, not unambiguous fixes. |
| §6 TOC anchors | 0 mismatches | No fixes needed | All 7 prior `RQ_STATUS.md` anchor mismatches closed earlier in the audit window. |
| §7 LaTeX | SKIPPED | n/a | No `.tex` files. |
| §8 Bibliography | SKIPPED | n/a | No `.bib` files. |
| §9 Manuscript consistency | SKIPPED | n/a | No `.tex` files. |
| §10 M6 closure | 10 ⚠ partial, 0 ❌ | **No** | Each partial is either a documented rename (F2/F3/F4/M5/T3), a page-count-overrun requiring re-render (M7/M8), a stale-ref fix in `4_category_report.md` × 3 (X3 residual — could be auto-fixed but the 3 files are under `results/`, which is excluded from auto-fix in spirit by the brief's "audit/ other than today's folder" rule — promoted to flag-only as a §13 critical-path item). |
| §11 README | 14 findings | **No** | Brief excludes README headline-table cells, status narrative, and repo-tour descriptions as flag-only; the 0 README broken-link findings (§D) are already at zero post-Phase 2-1. |

## git add / commit posture

No new files were edited in this Phase 12 invocation. The Phase 2-1 commit (`d0660f2f`) is already in the audit-window git history with the audit-bot commit message convention. No `git add` is required.

If a downstream consumer wants to re-stage the audit-window fix as a separate commit for review purposes:

```
git cherry-pick d0660f2f
```

would replay the link-only changes. The Phase 12 brief's "Suggested commit" line at the bottom of the consolidated `audit_report.md` lists the canonical commit subject — already used as the title of `d0660f2f`.
