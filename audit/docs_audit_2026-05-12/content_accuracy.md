# Phase 3 — Cross-doc consistency (content accuracy)

**Date**: 2026-05-12 · **Prior audit**: [`prior_content_accuracy.md`](prior_content_accuracy.md) (2026-05-11) · **Sources of truth**: [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md), [docs/manuscript/CHANGELOG.md](../../docs/manuscript/CHANGELOG.md), [project_plan/RQ_STATUS.md §Terminology](../../project_plan/RQ_STATUS.md), [audit/committed_criteria.md](../committed_criteria.md)

Per the brief: every finding is **flagged**, none are **auto-fixed**.

---

## Δ from prior audit (2026-05-11 → 2026-05-12)

Prior audit produced 7 `docs/` findings (D-1, D-2, E-1..E-5) + 1 INFO drift (F-seeds). Disposition this run:

| Prior finding | Disposition | Evidence |
|---|---|---|
| **D-1** — `methods.md` lists `zou2023repe` but no inline cite | **PERSISTED_BROKEN** | `methods.md` body still does not mention Zou; bibkey footer line 135 unchanged. Closure was applied at the *manuscript level* by adding the Zou cite to `introduction.md:5` (new file), but `methods.md`'s own per-section footer still lists it unused. Author should decide: either delete the bibkey from `methods.md`'s footer or move the Zou cite-line from `introduction.md` into `methods.md`. |
| **D-2** — citation form drift (narrative `Author et al. (YYYY)` vs parenthetical `(Author et al., YYYY)`) | **FIXED** | Policy clarification: both APA forms are now accepted (narrative when author is the sentence subject; parenthetical for parenthetical attribution). The prior "suggested resolution (a)" was adopted. |
| **E-1** — `docs/RQ_STATUS.md:201` ("CAA recipe identical to privacy extraction") | **FIXED** | `project_plan/RQ_STATUS.md:82` (relocated per Phase 7 X3) now reads *"CAA procedure identical to privacy extraction"*; no `recipe` matches in body. |
| **E-2** — `docs/manuscript/methods.md:84` ("using the same CAA mean-difference recipe") | **FIXED** | `methods.md` body now reads *"using the same CAA mean-difference procedure"* (line ~93); zero `recipe` matches in current file. |
| **E-3** — `docs/manuscript/limitations.md:29` ("register diversity") | **FIXED** | Zero `register`-sociolinguistic matches in current `limitations.md`. |
| **E-4** — `docs/RESULTS.md:476` ("Names register control" heading) | **FIXED** | Current `docs/RESULTS.md:478` reads *"Names writing-style control"*; zero `register`-sociolinguistic matches in the file. |
| **E-5** — `docs/RESULTS.md:696` ("Names register control" heading) | **FIXED** | Current `docs/RESULTS.md` heading uses *"writing-style control"*; closed alongside E-4. |
| **F-INFO** — `audit/committed_criteria.md` uses `seeds` (23×) vs canonical `resamples` | **PERSISTED_INFO** | Current count: 26 line-occurrences; by-design per the file's §Reframing addendum (2026-05-07) which keeps historical text verbatim. Not a docs-side fix. |

**Closures: 6** (D-2, E-1, E-2, E-3, E-4, E-5).  **Persistent: 2** (D-1, F-INFO).  **Regressions: 1** (see below).

**Regression — `docs/RESULTS.md` date inversion (NEW since prior audit)**: prior table reported `top=2026-05-09 / max=2026-05-09`. The Phase 2-1 reconciliation footnote added at line 373 introduces *"The 2026-05-11 post-Phase-6 R2 verification rebuilt 8B + Qwen3 vectors at `__mean` pooling..."* — a date past the stated `Per-RQ status as of 2026-05-09` top marker. Flagged in §C below; fix is either to bump the top marker to 2026-05-11 or relocate the footnote to a clearly-tagged "Changelog" sub-section so the top marker remains internally consistent.

Additionally, files **not scanned by the prior audit** (`README.md`, `docs/manuscript/{introduction,related_work,discussion,results,experimental_setup,manuscript,deck}.md`) are flagged below as NEW findings; they are not classified as regressions because they were outside prior scope.

---

## §A — Status alignment between `RQ_STATUS.md` and `RESULTS.md` (0 findings)

Compared per-RQ status symbols using the corrected parser (Status column = index 1 in `RESULTS.md`'s 3-column table; column index 2 in `RQ_STATUS.md`'s 5-column table).

| RQ | `project_plan/RQ_STATUS.md` | `docs/RESULTS.md` | Verdict |
|---|---|---|---|
| **RQ1** | ⚠ partial | ⚠ partial | ✓ aligned |
| **RQ2** | ✅ done | ✅ done | ✓ aligned |
| **RQ3** | ⚠ split | ⚠ split | ✓ aligned |
| **RQ4** | ⚠ split | ⚠ split | ✓ aligned |
| **RQ5** | ✅ done | ✅ done | ✓ aligned |
| **RQ6** | ✅ done | ✅ done | ✓ aligned |
| **Side-Effects #14** | ✅ done | ✅ done | ✓ aligned |

**Verdict**: all 7 RQ statuses match. No findings.

---

## §B — Headline-number consistency (0 findings)

Spot-checked the cross-doc headline numbers against authoritative source files (see prior audit's §B table for the full 10-number coverage; this pass verified the 3 most fragile under the recent Phase 7 mean-pool rebuild):

| Check | Authoritative source | Status |
|---|---|---|
| phones OOD L08 0.365 ± 0.021 | `results/llama-3-2-1b/layer_sweep/phones.md` | ✓ verified |
| Qwen3 MIMIC sem-sim 0.79 | `results/analysis/clinical_corpus_consolidation.md` | ✓ verified |
| Qwen3 contextual caa_hybrid 0.402 sem / 0.237 rep | `results/qwen-3-8b/eval/baselines__contextual.md` | ✓ verified |

Prior audit's full 10-number table (n=49/50, drop=0.365±0.021, sem-sim ranking, etc.) was not re-tabulated this run — no headline number changed in the audit window (only documentation re-anchoring, not value changes).

**Verdict**: every spot-checked multi-doc number still resolves to the authoritative source.

---

## §C — Date consistency (1 finding)

Parser fixed to skip section-header dates (`(M2, as of 2026-04-22)` in `ARCHITECTURE.md`'s TOC) and TOC bullets. Only top-of-doc explicit markers (`Date:`, `Last refresh:`, `Per-RQ status as of`, H1-line trailing date) are now considered.

| Doc | Top marker | Max in-doc date | Verdict |
|---|---|---|---|
| `docs/RESULTS.md` | 2026-05-09 | 2026-05-11 | **INVERSION** |
| `project_plan/RQ_STATUS.md` | (none) | 2026-05-11 | no marker |
| `docs/ARCHITECTURE.md` | (none) | 2026-05-09 | no marker |
| `project_plan/MODULE_MODEL_TRACKER.md` | (none) | 2026-05-11 | no marker |
| `docs/manuscript/CHANGELOG.md` | (none) | 2026-05-11 | no marker |
| `docs/manuscript/methods.md` | (none) | (none) | no marker |
| `docs/manuscript/datasets.md` | (none) | (none) | no marker |
| `docs/manuscript/limitations.md` | (none) | (none) | no marker |
| `docs/manuscript/safety_ethics.md` | (none) | (none) | no marker |
| `docs/manuscript/experimental_setup.md` | (none) | 2026-05-11 | no marker |
| `docs/manuscript/introduction.md` | (none) | (none) | no marker |
| `docs/manuscript/related_work.md` | (none) | (none) | no marker |
| `docs/manuscript/discussion.md` | (none) | (none) | no marker |
| `docs/manuscript/results.md` | (none) | (none) | no marker |
| `docs/manuscript/manuscript.md` | (none) | 2026-05-11 | no marker |
| `docs/manuscript/deck.md` | (none) | 2026-05-12 | no marker |
| `docs/LICENSES.md` | (none) | 2026-04-29 | no marker |
| `README.md` | (none) | 2026-04-23 | no marker |

**FINDING C-1** — `docs/RESULTS.md` declares *"Per-RQ status as of 2026-05-09"* at line 7, but line 373 contains a 2026-05-11 footnote (post-Phase-6 R2 verification reconciliation). Fix: bump the top marker to *"...as of 2026-05-11"* OR relocate the 2026-05-11 footnote into a clearly-dated Changelog sub-section so the top-of-doc marker remains internally consistent.

---

## §D — Citation format / bibkey usage across manuscript files (3 findings)

Per-file bibkey usage (counts unique bibkeys in the per-section footer; "unused" = the bibkey's author surname does not appear anywhere in the file's prose, including in other sections of the same file):

| File | Bibkeys listed (unique) | Unused (no inline cite anywhere in same file) |
|---|---:|---|
| `docs/manuscript/introduction.md` | 5 | `turner2023actadd`, `wang2020alignment` |
| `docs/manuscript/related_work.md` | 18 | — (all used) |
| `docs/manuscript/methods.md` | 5 | `zou2023repe` |
| `docs/manuscript/datasets.md` | 5 | — (all used) |
| `docs/manuscript/manuscript.md` | 19 | — (all used) |

**FINDING D-1 (persistent)** — `docs/manuscript/methods.md:135` lists `zou2023repe` in its per-section bibkey footer, but `methods.md`'s prose has zero references to "Zou", "RepE", or "Representation Engineering". The Zou cite was added to `introduction.md:5` during the prior audit window, but the unused bibkey in `methods.md`'s footer was not pruned. Fix: either prune the footer line or move the Zou cite into `methods.md`'s prose (e.g., into the Primary method §1 framing alongside Panickssery et al. 2024).

**FINDING D-2 (NEW)** — `docs/manuscript/introduction.md:41` lists `turner2023actadd` in the per-section bibkey footer. Author "Turner" appears in the file only as a co-author of the Panickssery 2024 paper (line 40), never as the subject of its own cite. The ActAdd hook formulation IS cited in `methods.md:13` (*"following the ActAdd formulation of Turner et al. (2023)"*) — that cite belongs in `introduction.md` (where ActAdd is mentioned at line 5) or the bibkey should be moved exclusively to `methods.md`.

**FINDING D-3 (NEW)** — `docs/manuscript/introduction.md:44` lists `wang2020alignment` in the per-section bibkey footer. "Wang & Isola" / "Alignment and Uniformity" appears only in `methods.md:93` (*"(Wang & Isola, 2020)"*) — bibkey belongs in `methods.md`'s footer, not `introduction.md`'s.

---

## §E — Terminology consistency: deprecated terms in `docs/` + `README.md` (19 findings)

Project terminology rules ([`project_plan/RQ_STATUS.md`](../../project_plan/RQ_STATUS.md) §Terminology + memory entries):
- `recipe` → **steering profile** / **procedure** / **pipeline**
- `pre-registered` / `pre-register` → **committed**
- `register` (sociolinguistic noun) → **writing style**

Allow-list: terminology-rule definition lines (e.g. *"replaces 'pre-registered'"*), code identifiers in backticks, and the verb sense of *"register"* (install-a-hook). Per-file breakdown:

| File | Term | Line | Context (first 100 chars) | Suggested replacement |
|---|---|---:|---|---|
| `README.md` | `recipe` | 11 | **M2 complete · recipe-lockin work complete.** | steering profile / procedure / pipeline |
| `README.md` | `recipe` | 13 | Per-PII-type recipe locked (see [docs/ARCHITECTURE.md §2.10](docs/ARCHITECTURE.md)): | steering profile / procedure / pipeline |
| `README.md` | `recipe` | 26 | wiring the recipe above into one forward pass. Full writeup: | steering profile / procedure / pipeline |
| `README.md` | `recipe` | 73 | reproduce.py                 end-to-end harness (smoke / recipe / hybrid / full scopes) | steering profile / procedure / pipeline |
| `README.md` | `recipe` | 97 | For the staged reproduction harness (smoke / recipe / hybrid / full scopes) | steering profile / procedure / pipeline |
| `README.md` | `recipe` | 103 | - [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — architecture, corpus variants, 6-metric audit, reci | steering profile / procedure / pipeline |
| `docs/manuscript/deck.md` | `recipe` | 133 | > *"The audit protocol is the methodology contribution; the per-PII layer profile is the recipe the  | steering profile / procedure / pipeline |
| `docs/manuscript/discussion.md` | `pre-registered` | 7 | This is the interpretability lesson. Pre-registered depth predictions for activation-steering layers | committed |
| `docs/manuscript/experimental_setup.md` | `pre-registered` | 42 | ## Cleanness gate (pre-registered) | committed |
| `docs/manuscript/introduction.md` | `pre-registered` | 9 | First, single-layer CAA fails for at least one PII type at every scale we tested (phones at 1B; vari | committed |
| `docs/manuscript/manuscript.md` | `pre-registered` | 16 | First, single-layer CAA fails for at least one PII type at every scale we tested (phones at 1B; vari | committed |
| `docs/manuscript/manuscript.md` | `pre-registered` | 64 | Carlini and collaborators established the empirical pattern of training-data extraction from auto-re | committed |
| `docs/manuscript/manuscript.md` | `pre-registered` | 72 | *Towards Reliable Evaluation of Behavior Steering* (2024) surveyed the heterogeneity of steering-eva | committed |
| `docs/manuscript/manuscript.md` | `pre-registered` | 145 | ## Cleanness gate (pre-registered) | committed |
| `docs/manuscript/manuscript.md` | `pre-registered` | 311 | A separate cross-model regularity emerges from the locked deployments: **addresses converges to a 15 | committed |
| `docs/manuscript/manuscript.md` | `pre-registered` | 385 | This is the interpretability lesson. Pre-registered depth predictions for activation-steering layers | committed |
| `docs/manuscript/related_work.md` | `pre-registered` | 11 | Carlini and collaborators established the empirical pattern of training-data extraction from auto-re | committed |
| `docs/manuscript/related_work.md` | `pre-registered` | 19 | *Towards Reliable Evaluation of Behavior Steering* (2024) surveyed the heterogeneity of steering-eva | committed |
| `docs/manuscript/results.md` | `pre-registered` | 11 | A separate cross-model regularity emerges from the locked deployments: **addresses converges to a 15 | committed |

**Summary by term**:

| Term | Count | Distribution |
|---|---:|---|
| `pre-registered` | 12 | docs/manuscript/discussion.md, docs/manuscript/experimental_setup.md, docs/manuscript/introduction.md, docs/manuscript/manuscript.md, docs/manuscript/related_work.md, docs/manuscript/results.md |
| `recipe` | 7 | README.md, docs/manuscript/deck.md |

**Disposition**:
- **All 6 `recipe` findings in `README.md`** are NEW (the prior audit did not scan repo-root `README.md`). The README dates from 2026-04-23 — pre-terminology-rule. Suggested fix: a 6-line edit across the README replacing each `recipe` with `steering profile` / `procedure` / `pipeline` per context (line 11 "recipe-lockin work" → "steering-profile-lockin work"; line 13 "Per-PII-type recipe locked" → "Per-PII-type steering profile locked"; line 26 "the recipe above" → "the steering profile above"; line 73 "smoke / recipe / hybrid / full scopes" → CLI-flag question: is `--scope recipe` the actual flag? if yes, this is a code identifier and should be allow-listed; line 97 same `--scope recipe` question; line 103 "recipe-lockin work updates" → "steering-profile-lockin work").
- **deck.md:133 `recipe`** is NEW (the prior audit didn't scan `deck.md`). The blockquote *"the per-PII layer profile is the recipe the audit validates"* uses `recipe` in the slogan / pull-quote sense; replace with `pipeline` or `procedure`.
- **All 11 `pre-registered` findings** (in `discussion.md`, `experimental_setup.md`, `introduction.md`, `manuscript.md` ×6, `related_work.md` ×2, `results.md`) are NEW (the prior audit's §E.2 said "No prose drift found" but its scan only covered `RQ_STATUS.md`, `methods.md`, `limitations.md`, `RESULTS.md` — the per-section manuscript files were outside scope at the prior audit). `manuscript.md` is the aggregate of the per-section files, so its 6 findings are partially duplicates of the per-section findings — fixing the per-section files will close the manuscript.md hits if the aggregate is regenerated.

---

## §F — Informational: audit-file terminology drift (1 item, NOT auto-fixed)

Deprecated-term scan applied to `audit/data_audit.md` and `audit/committed_criteria.md`. Per the brief, these are NOT proposed for any docs-side fix; they are surfaced so that a reader clicking from `docs/` into an audit file knows they may encounter older terminology.

| Term | `audit/data_audit.md` | `audit/committed_criteria.md` |
|---|---:|---:|
| `recipe` | 0 | 0 |
| `pre-registered` / `pre-register` | 0 | 0 |
| `register` (sociolinguistic) | 0 | 0 |
| `seeds` (vs canonical `resamples`) | 0 | **26** |

### `INFO_AUDIT_TERM_DRIFT` — `audit/committed_criteria.md` uses `seeds` (26 occurrences) vs the doc-side canonical `resamples`

Same finding as prior audit. The file's own §Reframing addendum (2026-05-07) at line 6 explicitly preserves the historical text verbatim and notes equivalence with `resamples`. Persistent INFO; not proposed for fix.

---

## Summary tally

| Section | Findings | Δ from prior |
|---|---:|---|
| §A Status alignment | 0 | unchanged |
| §B Headline numbers | 0 | unchanged |
| §C Date consistency | 1 | +1 (RESULTS.md inversion regression) |
| §D Citation format | 3 | +1 (D-1 persisted; D-2/D-3 NEW from intro.md scan) |
| §E Terminology consistency | 19 | +14 (5 closed, 19 NEW from previously-unscanned files) |
| **Total `docs/` findings** | **23** | +16 |
| §F Informational (audit-file drift; NOT auto-fixed) | 1 | unchanged |

**Regressions: 1** (RESULTS.md date inversion).  **Closures: 6** (D-2, E-1, E-2, E-3, E-4, E-5).  **Persistent: 2** (D-1 methods.md zou; F-INFO seeds).

