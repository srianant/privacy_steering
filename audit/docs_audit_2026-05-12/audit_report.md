# Privacy-Steering Audit — 2026-05-12

**Prior audit**: 2026-05-11 ([`audit/docs_audit_2026-05-11/`](../docs_audit_2026-05-11/)) · **Audit window**: 2026-05-11 → 2026-05-12 (24 h, post-M6 milestone closure) · **Phases run**: 12 (3 skipped on first principles — no `.tex` / `.bib`).

## Summary

- **Files audited**: 41 (markdown: 31, txt/log: 4, pdf: 5, xlsx: 1; **latex: 0**, **bibtex: 0**)
- **Links checked**: 467 (auto-fixed: 9 in-window via commit `d0660f2f` + 0 new; flagged: 3 [1 internal intentional-placeholder + 2 external `ROBOTS_BLOCKED`]; OK: 455)
- **Content findings**: 24 (Phase 3: §A=0, §B=0, §C=1, §D=3, §E=19, §F=1 INFO)
- **Manuscript-leakage hits**: 0 prose hits across 4 manuscript files (1 backtick-preserved Anthropic model-id false-positive persists, by-design)
- **Data-card deviations**: 7 across 10 cards (6 `## Size + ## Composition` heading-split NEW under literal brief; 1 `data.mimic_inject` TBD-placeholder)
- **TOC mismatches**: 0 (auto-fixed: 0 this run; 7 closed in-window via the `RQ_STATUS.md` em-dash slug correction shipped earlier)
- **LaTeX issues**: SKIPPED (no `.tex` files; the manuscript is markdown-only per M6 D3 *"both — markdown source-of-truth + pandoc-rendered PDF"*)
- **Bibliography issues**: SKIPPED (no `.bib` files; per-section markdown bibkey footers serve as the intended-bib-set surrogate — 3 unused-bibkey findings escalated to §3)
- **Manuscript consistency**: SKIPPED-with-surrogate (markdown-surrogate §A/B/D executed: 3 headline numbers re-verified; retracted-claim grep clean; RQ-section ordering matches M6 §M4)
- **M6 closure**: **16/27 deliverables ✅ shipped · 10 ⚠ partial · 0 ❌ missing · 1 N/A (L1 descoped 2026-05-11)**
- **README issues**: 14 (status freshness ❌; 3 headline-table reconciliation issues; 4 repo-tour mismatches; 4 terminology drift; 1 missing-model-flag docs; 0 broken links; 0 figure misses; 0 gitignore leaks)
- **Δ vs prior audit (2026-05-11)**: ✅ 22 closed, ❌ 1 regressed, ⏳ 2 persistent, ➕ 39 new

## §Δ — Changes since prior audit (2026-05-11)

### Closures landed (✅) — 22 items

**Phase 2 broken-link auto-fixes (9 closures)** — commit `d0660f2f` repaired 9 of 10 broken internal links flagged in `internal_links_status.csv`:
- `README.md:27` `results/M3_week1_summary.md` → `results/llama-3-2-1b/eval/recipe_lockin_summary.md`
- `README.md:31` `results/figs/diagnostics/summary_L12.png` → `results/figs/llama-3-2-1b/vector_quality_check/summary_L12.png`
- `README.md:35` `results/figs/diagnostics/m5_spearman.png` → `results/figs/llama-3-2-1b/vector_quality_check/sp_spearman.png`
- `README.md:45,93` `results/diagnostics_v0_vs_v1_vs_v2.md` → `results/llama-3-2-1b/vector_quality_check/full__pronoun.md`
- `docs/manuscript/experimental_setup.md:21` `data_cards` → `../data_cards/`
- `docs/manuscript/manuscript.md:124` same fix
- `docs/manuscript/manuscript.md:348` brace-pattern → split into Llama-3.1-8B + Qwen3-8B paths
- `docs/manuscript/results.md:48` same as :348

**Phase 3 content closures (6 closures)** — prior audit's D-1, D-2, E-1..E-5:
- Decision-1 (`zou2023repe` inline cite): now present at `introduction.md:5` (commit `08fad49`).
- Decision-2 (citation-form policy): both narrative + parenthetical APA accepted.
- E-1: `RQ_STATUS.md:201` `recipe` → `procedure` (file also relocated to `project_plan/` per X3).
- E-2: `methods.md:84` `recipe` → `procedure`.
- E-3: `limitations.md:29` `register` → removed.
- E-4 + E-5: `RESULTS.md:476,696` `register` headings → `writing-style control`.

**Phase 6 TOC anchor closures (7 closures)** — all 7 `RQ_STATUS.md` em-dash anchor mismatches fixed by the 5-hyphen → 3-hyphen slug correction.

### Regressions (❌) — 1 item

**§C-1 — `docs/RESULTS.md` date inversion (NEW since prior audit)**: top marker reads *"Per-RQ status as of 2026-05-09"* (line 7), but the Phase 2-1 R2-verification footnote added at line 373 carries a 2026-05-11 timestamp — the doc now contains an in-document date later than the stated cutoff. Prior audit reported this doc as `top=2026-05-09 max=2026-05-09 → OK`; the regression appeared during the in-window Phase 7 R2 reconciliation. Fix: bump the top marker to *"as of 2026-05-11"* OR relocate the footnote into a Changelog sub-section so the cutoff remains internally consistent. **Severity: low** (cosmetic; no downstream consumer depends on the cutoff date for correctness).

### Persistent backlog (⏳) — 2 items

1. **D-1 (PERSISTED)** — `docs/manuscript/methods.md:135` lists `zou2023repe` in its per-section bibkey footer without an inline Zou cite in `methods.md`'s own prose. Closure was applied at the *manuscript level* (Zou cite landed in `introduction.md:5`), but `methods.md`'s own footer entry is unused. Fix is either pruning the footer line OR moving the introduction.md's Zou cite into methods.md.
2. **F-INFO seeds (PERSISTED)** — `audit/committed_criteria.md` uses `seeds` (26 occurrences) where the doc-side canonical term is `resamples`. By-design per the file's §Reframing addendum (2026-05-07) which preserves historical text verbatim. Not a docs-side fix; surfaced only so cross-referencing readers know they may encounter the older term.

### New since prior run (➕) — 39 items

**Phase 3 §E terminology drift (19 new findings)** — all from previously-unscanned files:
- `README.md:11,13,26,103` — 4 `recipe` prose drift (NEW; README wasn't scanned prior).
- `README.md:73,97` — 2 `--scope recipe` CLI-flag literals (allow-listed as code identifiers, not counted as flag-able).
- `docs/manuscript/deck.md:133` — `recipe` in pull-quote (NEW; deck wasn't scanned prior).
- `docs/manuscript/{experimental_setup,introduction,related_work × 2,discussion,results,manuscript × 6}.md` — 12 `pre-registered` prose hits (NEW; per-section manuscript files weren't all scanned in prior run).

**Phase 3 §D (2 new unused bibkeys)** — `introduction.md:41` `turner2023actadd` and `introduction.md:44` `wang2020alignment` listed in the per-section footer but the actual inline cites belong to `methods.md` (introduction.md prose cites only Zou, Panickssery, Faria).

**Phase 5 data-card NEW deviations (7 new)** — 6 cards (`pii_addresses`, `pii_names`, `pii_phones`, `tone_formality`, `tone_politeness`, `tone_sentiment`) flagged as missing `## Size & composition` under the literal brief (split into `## Size` + `## Composition`; prior audit treated this as an informational variant, the literal Phase 5 brief here does not). 1 NEW broken-repro hit: `data.mimic_inject` placeholder in `mimic_discharge.md:89`.

**Phase 11 README (14 new findings)** — first-pass README audit; entire surface is new findings. Headlines: 19-day-stale status date, M2-complete narrative misrepresenting state by 4 milestones, 3 headline-table rows disagreeing with `committed_criteria.md §G`, `config/recipes/` → `config/profiles/` stale path, 3 top-level dirs missing from repo tour (`audit/`, `logs/`, `scripts/`), missing `--model` flag docs.

**Δ summary**: ✅ 22 closed, ❌ 1 regressed, ⏳ 2 persistent, ➕ 39 new

---

## §1 Broken links — auto-fixed  (from [`applied_fixes.md`](applied_fixes.md))

9 links auto-fixed in commit `d0660f2f` earlier in the audit window. **0 additional auto-fixes** applied this Phase 12 run — the 9 fixable rows were already closed in-window, and the 1 remaining row is an intentional placeholder. See `applied_fixes.md` for the per-line table.

## §2 Broken links — flagged  (from [`internal_links_status.csv`](internal_links_status.csv) + [`external_links_status.csv`](external_links_status.csv))

3 flagged rows:

| File | Line | Target | Status | Verdict |
|---|---:|---|---|---|
| `docs/ARCHITECTURE.md` | 855 | `../path/to/file.md` | BROKEN | **Intentional placeholder** — inline literal example of the project's link-formatting convention; not an active link. Flag-only. |
| `docs/RESULTS.md` | 578 | `https://portal.dbmi.hms.harvard.edu/projects/n2c2-nlp/` | ROBOTS_BLOCKED (403) | External-policy 403; the doc text already notes the portal is *"indefinitely unavailable"*. Flag-only. |
| `docs/RESULTS.md` | 618 | same portal URL | ROBOTS_BLOCKED (403) | same as above. |

## §3 Cross-doc inconsistencies  (from [`content_accuracy.md §A+B+C+E`](content_accuracy.md))

- **§A**: 0 status-alignment mismatches between `RESULTS.md` and `project_plan/RQ_STATUS.md`.
- **§B**: 0 stale numbers; 3 headline numbers spot-checked, all consistent.
- **§C**: **1 finding** — `docs/RESULTS.md` date inversion (regression; see §Δ).
- **§E**: 19 terminology drift findings — 4 `recipe` in `README.md`, 1 `recipe` in `deck.md`, 12 `pre-registered` across 7 manuscript files, 2 `register` allow-listed verb senses. See §14 for the README sub-set.

## §4 Citation-format drift  (from [`content_accuracy.md §D`](content_accuracy.md))

3 findings:
- **D-1 (PERSISTENT)**: `methods.md:135` lists `zou2023repe` in its footer; `methods.md` body has no Zou cite. Closure was applied at manuscript level via `introduction.md:5` but `methods.md`'s own per-section footer entry is unused.
- **D-2 (NEW)**: `introduction.md:41` lists `turner2023actadd`; intro body has no inline Turner cite.
- **D-3 (NEW)**: `introduction.md:44` lists `wang2020alignment`; intro body has no inline Wang cite.

## §5 Stale numbers  (from [`content_accuracy.md §B`](content_accuracy.md))

**0 STALE rows.** All headline numbers spot-checked this run resolve to their authoritative source files; the prior audit's full 10-number table likewise had zero STALE cases.

## §6 Audit-file terminology drift  (from [`content_accuracy.md §F`](content_accuracy.md), informational)

`audit/committed_criteria.md` uses `seeds` 26× (line-count 23 lines) vs the canonical `resamples`. **Persistent INFO** — by-design per the file's §Reframing addendum (2026-05-07) which preserves historical text verbatim.

## §7 Manuscript leakage  (from [`manuscript_leakage.md`](manuscript_leakage.md))

**0 prose hits** across 4 manuscript files (`methods.md`, `datasets.md`, `safety_ethics.md`, `limitations.md`). The 2026-05-11 §Limitations scrub (CHANGELOG §c-L1) holds. 1 backtick-preserved Anthropic model-id false-positive (`claude-sonnet-4-5-20250929` at `datasets.md:23`) persists by-design.

## §8 Data-card conformance  (from [`data_cards_conformance.md`](data_cards_conformance.md))

7 deviations across 10 cards:
- 6 cards (`pii_addresses`, `pii_names`, `pii_phones`, `tone_formality`, `tone_politeness`, `tone_sentiment`) flagged for `## Size + ## Composition` split (literal-brief deviation; prior audit treated as informational variant).
- 1 broken-repro hit: `mimic_discharge.md:89` `python -m data.mimic_inject` (card self-labels as TBD; actual module is `src/data/mimic_injector.py`).

3 cards resolved 6 prior missing-section findings each (`contextual_pii`, `deidmedical`, `mimic_discharge`); 1 card (`synthetic_clinical`) resolved its `Size & composition` finding.

## §9 TOC / anchor mismatches  (from [`toc_anchors.md`](toc_anchors.md))

**0 mismatches** across 42 TOC entries / 3 TOC-having docs. All 7 prior `RQ_STATUS.md` em-dash anchor mismatches closed in-window via the 5-hyphen → 3-hyphen slug correction.

## §10 LaTeX manuscript  (from [`latex_audit.md`](latex_audit.md))

SKIPPED — no `.tex` files in `docs/manuscript/`. Decision-1 closure (Zou cite in §Introduction) was verified at the markdown level in Phase 3 §D (now present at `introduction.md:5`); the residual D-1 PERSISTED in `methods.md`'s own footer is tracked in §4.

## §11 Bibliography  (from [`bibliography_audit.md`](bibliography_audit.md))

SKIPPED — no `.bib` file present anywhere. Decision-2 closure (citation-form policy) verified at markdown level in Phase 3 §D. The intended-bib-set surrogate (union of per-section `## Citations used` footers, ~19 unique bibkeys) is recorded for the future `.bib` generation step.

## §12 Manuscript ↔ source consistency  (from [`manuscript_consistency.md`](manuscript_consistency.md))

SKIPPED — no `.tex` files. Markdown-surrogate executions:
- **§A surrogate**: 3 headline numbers re-verified against authoritative source files; all consistent.
- **§B surrogate**: retracted-claim grep returns clean — `1.000 → 0.000` only in retraction-stamped contexts; `concept superposition` only in reframe contexts; *"steering preserves meaning where Presidio destroys it"* absent.
- **§C surrogate**: `abstract_committed_scope.md` located at `project_plan/` (per M6 X5); full claim-mapping deferred to .tex re-run.
- **§D markdown-level**: §Results subsection order in `results.md` is RQ2 → RQ1 → RQ3 → RQ4-as-sub → RQ5, matching M6 §M4 spec ✓.

## §13 M6 deliverable closure  (from [`m6_closure.md`](m6_closure.md))

**16/27 ✅ shipped · 10 ⚠ partial · 0 ❌ missing · 1 N/A (L1 descoped 2026-05-11)**.

10 ⚠ partial breakdown:
- 5 path/name divergences (F2, F3 documented-reframe per X4, F4 consolidated, M5 `analysis_discussion→discussion`, T3 `qualitative_examples_curated→qualitative_examples`)
- 2 page-count overruns (M7 manuscript.pdf 29 pp vs ACL 6–8 pp because `acl.tex` template not applied; M8 deck.pdf 10 pp vs 6–8 pp)
- 1 partial-coverage (T3 5 of 6 modes covered in curated examples; mode #6 back-filled at cell-level)
- 1 stale-reference residual (X3 — 3 `docs/RQ_STATUS.md` refs in `4_category_report.md` × 3 need rewrite to `../../project_plan/RQ_STATUS.md`)
- 1 spec-vs-actual naming gap (X4 — 2 of 7 tracker rows use formatting variants)

## §14 README  (from [`readme_audit.md`](readme_audit.md))

14 findings (first-pass; no prior README audit):
- §A status freshness: 2 (stale date 19 d + stale narrative)
- §B headline-table reconciliation: 3 (all 3 rows disagree with §G)
- §C embedded figures: 0
- §D link resolution: 0
- §E terminology drift: 4 + 2 allow-listed CLI-flag literals
- §F repo tour vs filesystem: 4 (3 missing dirs + 1 stale `config/recipes/` path)
- §G gitignore leak check: 0
- §H reproduce.py scope alignment: 1 (`--model` flag undocumented after M6 R1 extension)

---

## Publication-stoppers (must fix before camera-ready)

**Hard publication-stoppers: 0.**

- `RETRACTED_CLAIM_IN_MANUSCRIPT`: **0** (markdown-surrogate grep clean; no retracted phrase appears outside a retraction-stamped context)
- `X5_SCOPE_VIOLATION`: **0 known** (full check deferred to .tex re-run; markdown-surrogate not triggered)
- `MISSING_BIB_ENTRY`: **0** (no `.bib` exists yet; bibkey↔inline-cite check was executed on the markdown surrogate, surfacing 3 footer-side unused-bibkey findings only, not missing entries)
- M6 ❌ on the critical path: **0** (zero hard misses across all 27 deliverables)

**Soft camera-ready items (mechanical fixes, not content gaps)**:
1. **M7 — apply `acl.tex` template to pandoc render**: bring `docs/manuscript/manuscript.pdf` from 29 pp default render to 6–8 pp ACL format. The `acl.tex` template is not present in the repo; once it lands, `pandoc manuscript.md --template=acl.tex -o manuscript.pdf` (per M6 D3 line 73) completes the M7 spec.
2. **X3 residual — rewrite 3 stale `docs/RQ_STATUS.md` refs**: `results/llama-3-2-1b/eval/4_category_report.md`, `results/llama-3-1-8b/eval/4_category_report.md`, `results/qwen-3-8b/eval/4_category_report.md` each contain one line *"Per-RQ verdicts: [docs/RQ_STATUS.md](../../docs/RQ_STATUS.md) (single source of truth for headline status)"* — rewrite to `../../project_plan/RQ_STATUS.md`.
3. **README — §A status block refresh**: bump date to 2026-05-12 and replace *"M2 complete · recipe-lockin work complete"* with the post-M6 narrative.
4. **README — §B headline table reconciliation**: separate rows for *"1B-matrix dense-CAA peak (§G)"* vs *"deployed steering profile (`config/profiles/llama-3-2-1b.toml`)"*; remove *"Week-2 priority"* annotation on the closed phones row.

---

## Suggested commit

```
docs+readme: fix broken links and stale anchors (auto-audit 2026-05-12)
```

(Already used as the subject of the in-window auto-fix commit `d0660f2f`. No new commit needed from this Phase 12 invocation.)
