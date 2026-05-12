# docs/ Audit — Consolidated Report (Phases 1–7)

**Date**: 2026-05-11 · **Scope**: every `.md` and `.pdf` under `docs/` (22 files; 3620 lines of markdown + 1 PDF) · **Authoritative sources** referenced by phase 3: `docs/ARCHITECTURE.md`, `docs/manuscript/CHANGELOG.md`, `docs/data_cards/_template.md`, `docs/RQ_STATUS.md §Terminology`, `audit/committed_criteria.md §D`.

---

## Summary

| Axis | Value |
|---|---:|
| Files audited | 22 (21 `.md` + 1 `.pdf`) |
| Markdown links extracted | 603 |
| External URLs verified (live) | 5 |
| Internal links verified (filesystem + anchor) | 598 |
| Internal links OK | 588 |
| Internal links BROKEN (file missing) | 3 |
| Internal links ANCHOR_BROKEN (CLOSE → fixable) | 7 |
| External links OK | 4 |
| External links MOVED → auto-fixed | 1 |
| Content findings (Phase 3 §A–§E) | 7 (5 auto-fixed, 2 routed to M6) |
| Manuscript-leakage prose hits (Phase 4) | 0 |
| Data-card schema deviations (Phase 5) | 19 across 4 of 10 cards |
| TOC anchor mismatches (Phase 6) | 7 (all auto-fixed) |
| Files modified in Phase 7 | 4 |
| Hunks staged via `git add docs/` | 7 (13 ins / 13 del) |
| Commits made | 0 (per brief) |

**Net effect on docs/**: 8 high-confidence mechanical fixes (1 URL move, 7 anchor slugs) plus 5 user-approved Phase 3 E-fixes (terminology drift) are staged. Three flagged broken links, two citation-form findings, and 19 data-card schema gaps are routed to `project_plan/M6_plan.md` rather than auto-fixed.

---

## §1 — Broken links: auto-fixed (1)

| File · Line | Before | After | Source |
|---|---|---|---|
| `docs/RESULTS.md:722` | `https://huggingface.co/fnlp/Llama-Scope` | `https://huggingface.co/OpenMOSS-Team/Llama-Scope` | `external_links_status.csv` row 3 (MOVED, HTTP 200 at new URL) |

Full hunk in [applied_fixes.md §Category 2](applied_fixes.md#category-2--external-url-fixes-auto-fixed-1-hunk--resultsmd).

---

## §2 — Broken links: flagged (3 internal + 2 follow-on)

The internal broken links resist mechanical fix; each needs a human decision on intent.

| # | File · Line | Raw link | Why not auto-fixed | Disposition |
|---|---|---|---|---|
| B-1 | `docs/ARCHITECTURE.md:385` | `[\`notebooks/_archived/\`](../notebooks/_archived/)` | The `notebooks/_archived/` directory was deleted earlier this session ("A" choice during the notebooks cleanup). The reference should be removed or repointed — but it lives inside a Decision-Log entry, so the historical text may want to remain with a strike-through annotation rather than disappear. | Route to M6 (decision: strike-through vs delete) |
| B-2 | `docs/ARCHITECTURE.md:572` | `[\`notebooks/_archived/\`](../notebooks/_archived/)` | Same as B-1 (second occurrence, different §). | Route to M6 |
| B-3 | `docs/ARCHITECTURE.md:855` | `` [`path/to/file.md`](../path/to/file.md) `` | This is a documentation template / example string in the *Changelog (presentation-only)* footer showing the link form to use when adding entries. It is **intentionally a placeholder** (not a real link). | Leave as-is (false-positive on link checker; could wrap in inline-code-only span to suppress but cost > benefit) |
| F-1 | `docs/LICENSES.md:32` | bare-string `fnlp/Llama-Scope` (not a markdown link) | Out of strict Phase 7 scope (URL-status auto-fixer only acts on `[...](http...)` patterns). Same HF-org-move root cause as the auto-fixed RESULTS:722 case. | Route to M6 follow-on URL sweep |
| F-2 | `docs/RESULTS.md:165` | bare-string `fnlp/Llama-Scope` (not a markdown link) | Same as F-1. | Route to M6 follow-on URL sweep |

---

## §3 — Cross-doc inconsistencies (Phase 3 §A–§E)

### §3.1 Status alignment (§A) — 0 findings

All 7 RQ statuses match verbatim between `RQ_STATUS.md` and `RESULTS.md`'s overview tables (`⚠ partial`, `✅ done`, `⚠ split` codified per CHANGELOG entry `c-L1`). See [content_accuracy.md §A](content_accuracy.md).

### §3.2 Headline-number consistency (§B) — 0 findings

10 multi-doc numerical claims cross-checked (n=105 phones sweep peak, 49/50 MIMIC injection, Qwen3 MIMIC regime 0.79/0.07/30 %, contextual sem-sim ranking for Qwen3 addresses, cos(v_formality,v_addr)=0.994, sweep cleanness 30/46, addresses 15–19 % depth band, n=80 joint-subspace re-run, Side-Effects #14 cross-model magnitudes). Every claim resolves to its authoritative source within rounding. No `STALE` cases. See [content_accuracy.md §B](content_accuracy.md).

### §3.3 Date consistency (§C) — 0 findings

No top-of-doc date marker is contradicted by a later date inside the same doc. See [content_accuracy.md §C](content_accuracy.md).

### §3.4 Terminology drift (§E) — 5 findings, all auto-fixed

Per project terminology rules codified in `docs/RQ_STATUS.md` Terminology table + `ARCHITECTURE.md` Decision-Log row 711 / footnote `[^dl9]`: `recipe` → `procedure` / `pipeline` / `steering profile`; `register` (sociolinguistic noun) → `writing style`; `pre-registered` → `committed`.

| ID | File · Line | Drift | Fix applied |
|---|---|---|---|
| E-1 | `docs/RQ_STATUS.md:201` | `CAA recipe identical to privacy extraction` | → `CAA procedure identical to privacy extraction` |
| E-2 | `docs/manuscript/methods.md:84` | `using the same CAA mean-difference recipe` | → `using the same CAA mean-difference procedure` |
| E-3 | `docs/manuscript/limitations.md:29` | `when register diversity is non-trivial` | → `when writing-style diversity is non-trivial` |
| E-4 | `docs/RESULTS.md:476` | H3 `### 6.4.4 Names register control` | → `### 6.4.4 Names writing-style control` |
| E-5 | `docs/RESULTS.md:696` | H3 `### 8.1 Names register control` | → `### 8.1 Names writing-style control` |

Full hunks in [applied_fixes.md §Category 4](applied_fixes.md#category-4--terminology-drift-auto-fixed-per-phase-3-e-5-hunks-across-4-files). Verified pre-apply that no cross-doc reference points to the removed slugs.

### §3.5 §F — informational audit-file drift (NOT acted on)

`audit/committed_criteria.md` uses `seeds` (23×) where docs use `resamples`. The file's own §Reframing addendum (2026-05-07, line 6) explicitly preserves the historical text and notes the equivalence. Not a docs-side fix per the brief's scope. See [content_accuracy.md §F](content_accuracy.md).

---

## §4 — Citation-format drift (Phase 3 §D)

2 findings; **both flagged, neither auto-fixed**. Routed to `project_plan/M6_plan.md` M1 / M7 steps per user decision 2026-05-11.

### CITE-1 (D-1) — Unused bibkey in `methods.md`

`docs/manuscript/methods.md:129` lists `zou2023repe` in the bibkey footer but the inline body has zero references to "Zou", "RepE", or "Representation Engineering". User chose: **option (a) add a §Introduction sentence citing Zou et al. (2023) for RepE positioning** (resolved per arXiv:2312.06681 author list). Codified in `M6_plan.md` M1 step as a mandatory-Zou-cite block.

### CITE-2 (D-2) — Citation-form drift (narrative vs parenthetical APA)

8 narrative-form occurrences (`Author et al. (YYYY)`) and 9 parenthetical-form occurrences (`(Author et al., YYYY)`) across the 4 manuscript files. User chose: **option (a) accept both as standard APA conventions and update the brief's rule to allow both** (narrative when author is sentence subject; parenthetical otherwise). Codified in `M6_plan.md` M7 step as the citation-form policy block.

### CITE source resolution (closed during Phase 3 follow-up)

- `panickssery2024caa` — narrative form locked to `Panickssery et al. (2024)` (verified arXiv:2312.06681 author list; no "Rimsky" present).
- `sarkar2025notfullysynthetic` — locked to `Sarkar et al. (2025)` (verified from local PDF: Sarkar, Chuang, Jiang, Mohammed).

---

## §5 — Stale numbers (Phase 3 §B)

**0 findings.** Every cited number in `docs/` resolves to its authoritative source within rounding tolerance. See §3.2 and [content_accuracy.md §B](content_accuracy.md).

---

## §6 — Manuscript internal-artefact leakage (Phase 4)

**0 prose hits across 4 files** (`methods.md`, `datasets.md`, `limitations.md`, `safety_ethics.md`).

The 8 leakage patterns scanned (tier IDs, milestone tokens, phase-step tokens, internal dates, audit-plan paths, internal codenames, status emoji, git SHAs) returned **zero prose matches**. The §Limitations restructure that completed 2026-05-11 (CHANGELOG §c-L1: stripped 35+ Tier IDs, 9 dates, 2 git SHAs, 7 audit-plan filepaths, 8 internal results-file links, 5 compute-ops phrases, status emoji; rebranded ~13 internal codenames) holds.

One backtick-quoted SHA-regex match preserved at `datasets.md:23` (`20250929` inside `` `claude-sonnet-4-5-20250929` `` — a model identifier with date suffix, not a git SHA). Verdict: false-positive on the SHA regex; correctly preserved by the backtick-context rule. See [manuscript_leakage.md](manuscript_leakage.md).

---

## §7 — Data-card schema conformance (Phase 5)

**10 cards scanned** vs `docs/data_cards/_template.md` (11 canonical H2 sections: Identity · Source · Licence · Size & composition · Schema · Splits · Quality checks · Known biases & limitations · Ethics · Reproduction · Changelog).

| Status | Count | Cards |
|---|---:|---|
| Fully conformant | 6 | `pii_addresses.md`, `pii_names.md`, `pii_phones.md`, `tone_formality.md`, `tone_politeness.md`, `tone_sentiment.md` |
| Deviation present | 4 | `contextual_pii.md`, `deidmedical.md`, `mimic_discharge.md` (each: 6 missing canonical sections) · `synthetic_clinical.md` (1 missing) |
| **Total deviations** | **19** | (6 + 6 + 6 + 1) |

The three "6 missing" cards — `contextual_pii.md`, `deidmedical.md`, `mimic_discharge.md` — share the same gap pattern (Splits, Quality checks, Known biases & limitations, Ethics, Reproduction, Changelog all absent). These are recent / OOD-corpus cards written before the schema was formalised; recommend a single PR that brings all three into template conformance. `synthetic_clinical.md` is missing only `Size & composition`.

`Size & composition` split into `## Size` + `## Composition` (in 6 cards) is recorded as an **accepted variant**, not a deviation. See [data_cards_conformance.md](data_cards_conformance.md).

**Routed to M6** as a dedicated step.

---

## §8 — TOC / anchor mismatches (Phase 6)

**7 BROKEN entries across 1 file**, all auto-fixed mechanically (single contiguous hunk in `RQ_STATUS.md:13-19`).

| File | TOC entries | OK | Broken | Fixed |
|---|---:|---:|---:|---:|
| `docs/ARCHITECTURE.md` | 13 | 13 | 0 | n/a |
| `docs/RESULTS.md` | 19 | 19 | 0 | n/a |
| `docs/RQ_STATUS.md` | 10 | 3 | 7 | 7 |

Root cause: each of the 7 RQ / Side-Effects TOC entries embedded a 5-hyphen run `-----` for the em-dash that GitHub actually strips and replaces with whitespace-collapse. Correct slug is `-` for inline `M3–M4` (no spaces) or `--` for space-flanked em-dash. All 7 close-match candidates resolve to valid H2 headings in the same file post-fix. Hunk in [applied_fixes.md §Category 3](applied_fixes.md#category-3--toc-anchor-mismatches-auto-fixed-1-hunk--rq_statusmd-toc-block).

---

## Routed to M6 (not auto-fixed)

| Item | Destination |
|---|---|
| B-1, B-2 — `notebooks/_archived/` references in `ARCHITECTURE.md` Decision Log | `project_plan/M6_plan.md` (decision needed: strike-through annotation vs delete) |
| F-1, F-2 — Bare-string `fnlp/Llama-Scope` in `LICENSES.md:32` + `RESULTS.md:165` | `project_plan/M6_plan.md` follow-on URL sweep step |
| CITE-1 — Add Zou et al. (2023) RepE citation to `methods.md` §Introduction | `M6_plan.md` M1 step (mandatory-Zou-cite block) |
| CITE-2 — Citation-form policy (allow both narrative + parenthetical APA) | `M6_plan.md` M7 step (citation-form policy block) |
| 3× 6-missing data cards (`contextual_pii.md`, `deidmedical.md`, `mimic_discharge.md`) | `M6_plan.md` data-card conformance step |
| 1× 1-missing data card (`synthetic_clinical.md` — add Size & composition H2) | Same step as above |

---

## Suggested commit

A single commit captures the 7 auto-fix hunks cleanly:

```
docs: phase-7 auto-fixes (URL move + 7 TOC slugs + 5 terminology)

Auto-fixes from audit/docs_audit_2026-05-11/:
- RESULTS.md:722  fnlp/Llama-Scope -> OpenMOSS-Team/Llama-Scope (HF org move; HTTP 200)
- RQ_STATUS.md:13-19  7 TOC anchor slugs (5-hyphen em-dash run -> canonical)
- RESULTS.md:476,696  s/Names register control/Names writing-style control/ (2x H3)
- methods.md:84       s/CAA mean-difference recipe/procedure/
- limitations.md:29   s/register diversity/writing-style diversity/
- RQ_STATUS.md:201    s/CAA recipe/CAA procedure/

Report: audit/docs_audit_2026-05-11/audit_report.md
Hunks:  audit/docs_audit_2026-05-11/applied_fixes.md
Flagged-but-not-fixed routed to project_plan/M6_plan.md.

13 insertions(+), 13 deletions(-)  across 4 files / 7 hunks
```

---

## Audit artifact index

All under `audit/docs_audit_2026-05-11/`:

| File | Phase | Purpose |
|---|---|---|
| `inventory.md` | 1 | 22 files surveyed; H1/H2 outline; per-subdir counts |
| `links.csv` | 1 | 603 link extractions with 8-category classification |
| `path_renames.csv` | 1 | 3 path-rename mappings from `committed_criteria.md §D` |
| `internal_links_status.csv` | 2 | 598 internal links: 588 OK + 7 ANCHOR_BROKEN + 3 BROKEN |
| `external_links_status.csv` | 2 | 5 external URLs: 4 OK + 1 MOVED |
| `content_accuracy.md` | 3 | §A/§B/§C/§D/§E/§F findings; 7 docs-side findings |
| `manuscript_leakage.md` | 4 | 0 prose hits across 4 manuscript files |
| `data_cards_conformance.md` | 5 | 10 cards vs template; 19 deviations across 4 cards |
| `toc_anchors.md` | 6 | 42 TOC entries scanned; 7 broken (all CLOSE → fixed) |
| `applied_fixes.md` | 7 | 7-hunk staged diff with full unified-diff hunks per fix |
| `audit_report.md` | 7 | This document |
| `progress.log` | all | One line per phase: `phaseN: <one-line summary>` |
