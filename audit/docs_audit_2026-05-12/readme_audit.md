# Phase 11 — README audit

**Date**: 2026-05-12 · **Target**: repo-root `README.md` (118 lines) · **Prior run**: none in `audit/docs_audit_2026-05-11/` (this is the first README-focused pass)

## Δ from prior audit

No prior `readme_audit.md` exists in the 2026-05-11 audit folder. All findings below are **first-pass** (NEW). Future re-runs should classify per the brief's ✅ Closures / ❌ Regressions / ⏳ Persistent buckets against this report as the new baseline.

**Severity note from the brief**: a public-facing README left stale across two audit cycles is worse than one stale point-in-time. With no prior baseline, today's findings are not yet eligible for the "⏳ Persistent" elevation — but most of them have been latent for ≥ 19 days (since the 2026-04-23 status timestamp), spanning M3 → M6 milestone closures.

---

## §A — Status freshness  (**2 findings**)

### `STALE_STATUS_DATE`

`README.md:9` reads `## Status (2026-04-23)`. Today is **2026-05-12** — **19 days** since the status was last refreshed (≥ 14-day staleness threshold tripped).

### `STALE_STATUS_NARRATIVE`

`README.md:11` reads *"**M2 complete · recipe-lockin work complete.**"* Per `project_plan/RQ_STATUS.md` and the M6 plan, the project is now post-M6 with the full milestone chain **M2 → M3 → M4 → M5 → M6** closed:

- M3 recipe-lockin shipped (per the README's own embedded narrative — but framed as "Week-1 also shipped").
- M4 layer-finding + clinical pivot shipped 2026-05-06 / 2026-05-07.
- M5 contextual-PII + 3-corpus clinical matrix shipped 2026-05-09 / 2026-05-11.
- M6 packaging milestone shipped 2026-05-11 (16/27 deliverables ✅ shipped + 10 ⚠ partial per Phase 10).

Canonical milestone state to restore: *"M6 packaging milestone complete · cross-model deliverables shipped across 3 backbones (Llama-3.2-1B / Llama-3.1-8B / Qwen3-8B). Headline numbers locked in RQ_STATUS.md."* See `project_plan/RQ_STATUS.md` for the per-RQ verdicts.

---

## §B — Headline-table reconciliation  (**3 findings — one per row**)

`README.md:15–19` carries the *"Per-PII-type recipe locked"* table; each row disagrees with the canonical post-band-falsification `audit/committed_criteria.md §G` (2026-05-01) and/or the actual deployed steering profile (`config/profiles/llama-3-2-1b.toml`).

| README row | Canonical source (§G or deployed profile) | Disagreement |
|---|---|---|
| `names \| v1_multipronoun \| multi_pronoun \| L12 \| 0.717 \| +0.03` | §G row 2: `pii_varying/pronoun/v1_rich \| L08 (50%) \| drop=1.000 \| 3/3` | corpus (`v1_multipronoun` vs `v1_rich`), anonymisation (`multi_pronoun` vs `pronoun`), layer (L12 vs L08), drop (0.717 vs 1.000) — README reflects the pre-§G state on the multi-pronoun ablation; canonical §G is the dense-CAA 1B-matrix winner under `pii_varying/pronoun` |
| `addresses \| v0_minimal \| pronoun \| **L03** \| **0.821** \| **+0.51** ← project headline` | §G row 1: `pii_varying/pronoun/v0_minimal \| L16 (100%) \| drop=0.806 \| std=0.028 \| 3/3` | corpus + anonymisation match; layer (L03 vs L16), drop (0.821 vs 0.806). README's L03 is the *deployed-profile* layer (`config/profiles/llama-3-2-1b.toml` ships `addresses` at L03 α=2 per Phase 10 ✅ F5); §G's L16 is the dense-CAA 1B-matrix peak. The README mixes the matrix-peak corpus with the deployed-layer number — both numbers are real, the row description conflates them. |
| `phones \| v0_minimal \| pronoun \| L12 \| 0.133 \| −0.07 (Week-2 priority)` | §G row 3: `pii_fixed/synthetic/v2_noisy \| L09 (56%) \| drop=0.802 \| 3/3` AND deployed profile: SAE feature ablation on `chanind/sae-llama-3.2-1b-topk-res` at L12 (per `experimental_setup.md §Deployed steering profiles`) | doubly stale: (a) the dense-CAA 1B-matrix winner under `pii_fixed/synthetic/v2_noisy` ships at L09 / drop=0.802 — the *"Week-2 priority"* label is closed; (b) the actual deployed 1B phones path is SAE feature ablation (different mechanism entirely), not dense CAA. |

The headline-table block needs a full rewrite to reflect the §G post-band-falsification matrix outcomes **AND** the deployed-profile mechanism per `config/profiles/llama-3-2-1b.toml`. Suggested replacement structure: separate rows for *"1B-matrix dense-CAA peak (§G)"* vs *"deployed steering profile (`config/profiles/llama-3-2-1b.toml`)"*.

---

## §C — Embedded-figure verification  (**0 findings**)

The README embeds 2 figures (both at `results/figs/llama-3-2-1b/vector_quality_check/`):

| Line | Alt | Path | Status |
|---|---|---|:---:|
| 31 | Headline diagnostic summary | `results/figs/llama-3-2-1b/vector_quality_check/summary_L12.png` | ✓ |
| 35 | Surface-form coupling per PII type | `results/figs/llama-3-2-1b/vector_quality_check/sp_spearman.png` | ✓ |

Both files exist on disk. No renamed-candidate search needed.

---

## §D — Link resolution  (**0 findings**)

15 internal links across the README. Inline test-f resolution: **15 / 15 OK**, **0 broken**. No external `https://` links in the README body.

---

## §E — Terminology drift  (**6 findings — duplicates of Phase 3 §E**)

| Line | Context | Suggested replacement |
|---|---|---|
| 11 | `**M2 complete · recipe-lockin work complete.**` | `steering-profile-lockin work` or `pipeline-lockin work` |
| 13 | `Per-PII-type recipe locked (see [docs/ARCHITECTURE.md §2.10](docs/ARCHITECTURE.md)):` | `Per-PII-type steering profile locked` |
| 26 | `wiring the recipe above into one forward pass.` | `wiring the steering profile above into one forward pass` |
| 73 | `reproduce.py end-to-end harness (smoke / recipe / hybrid / full scopes)` | **CODE-IDENT** — `recipe` here refers to the `--scope recipe` CLI flag literal in `reproduce.py:33,36` and `SCOPE_CHAIN["recipe"]:173`. Allow-listed; do NOT replace — would break the user's mental model of the CLI. |
| 97 | `For the staged reproduction harness (smoke / recipe / hybrid / full scopes)` | same as line 73 — code identifier; allow-listed |
| 103 | `architecture, corpus variants, 6-metric audit, recipe-lockin work updates, decision log` | `steering-profile-lockin work updates` |

**Net flag-able findings: 4** (lines 11, 13, 26, 103). 2 occurrences (lines 73, 97) refer to the `--scope recipe` CLI flag literal in `reproduce.py` and are allow-listed as code identifiers per Phase 3 §E rules. If the project also decides to rename the `recipe` CLI flag to `profile` for terminological consistency, those 2 lines become flag-able too — but until the CLI changes, replacing `recipe` in the README docs prose alongside an unchanged CLI flag would create a docs-vs-code drift. Flagged for joint resolution.

---

## §F — Repo tour vs filesystem  (**4 findings**)

### `MISSING_FROM_README` — 3 top-level dirs added since the README was written

The README's repo tour at lines 49–74 lists `src, cli, notebooks, config, results, docs, data, vectors, baselines, tests, project_plan, reports` + `reproduce.py`. The current top-level directories include three that the README never mentions:

- **`audit/`** — load-bearing: `audit/data_audit.md` + `audit/committed_criteria.md` are the §G band-falsification authority and are heavily cross-referenced from `docs/` (per Phase 1 inventory, the audit/ subtree contains ≥ 4 markdown docs).
- **`logs/`** — gitignored output sink for reproduce.py runs.
- **`scripts/`** — figure-rendering scripts referenced by `MODULE_MODEL_TRACKER.md` (`scripts/render_layer_alpha_decomp.py`, `scripts/render_baselines_bar_chart.py`, etc. per Phase 10 X4).

Suggested fix: add three lines to the repo-tour block:
```
audit/                       data audit + committed criteria (cross-corpus audit dossier)
logs/                        gitignored output of reproduce.py runs
scripts/                     figure-rendering scripts (render_layer_alpha_decomp, render_baselines_bar_chart, ...)
```

### `STALE_PATH` — `config/recipes/<alias>.toml` → `config/profiles/<alias>.toml`

`README.md:63` reads `config/ model.toml + llm.toml + recipes/<alias>.toml`. The directory `config/recipes/` does NOT exist; the actual directory is `config/profiles/` (per the project-wide `recipe → steering profile` terminology rename in `RQ_STATUS.md §Terminology` line 45 + memory `feedback_steering_profile_terminology.md`). The 3 profile TOMLs (`llama-3-2-1b.toml`, `llama-3-1-8b.toml`, `qwen-3-8b.toml`) ship under `config/profiles/`. Suggested fix: rewrite to `config/ model.toml + llm.toml + profiles/<alias>.toml`.

---

## §G — Gitignore leak check  (**0 findings**)

The README mentions `project_plan/` and `reports/` at lines 71–72, both with explicit *"(local-only; gitignored)"* annotation. Neither line contains a markdown link **into** the gitignored tree — they are descriptive prose only. `.gitignore` was verified to gitignore `project_plan/`, `reports/`, `logs/`, `vectors/_activation_cache/`, `results/outputs/`, `data/physionet.org/`, etc. — no README link targets any of these gitignored subpaths.

---

## §H — Reproduce.py scope alignment  (**1 finding**)

### `MISSING_MODEL_FLAG_DOCS`

The README documents `--scope SCOPE` at lines 73 + 97 with the literal scope list `(smoke / recipe / hybrid / full scopes)` — this **matches** the actual `SCOPE_CHAIN` keys in `reproduce.py:172–177` (`smoke`, `recipe`, `hybrid`, `full`). ✓

The README does **NOT** document the M6-R1 `--model` extension. `grep -niE "\-\-model|multi.{0,1}llm|llama-3-1-8b|qwen-3-8b" README.md` returns **zero** hits. After the M6 R1 deliverable (Phase 10 ✅ R1 shipped — `reproduce.py:185` adds `ap.add_argument("--model", choices=ALL_MODELS + ["all"], default="llama-3-2-1b")`), the README's reproduction snippet (line 98: *"run `python reproduce.py --scope hybrid`"*) silently ships only the 1B headline — readers must inspect the source to discover that `--model llama-3-1-8b`, `--model qwen-3-8b`, and `--model all` are also supported.

Suggested fix: add a one-line addendum after line 98:
```
For the 8B and Qwen3 backbones, append `--model llama-3-1-8b`, `--model qwen-3-8b`, or `--model all` (sequential across all three; ~45 min on Apple M4 Max).
```

---

## Summary

| Section | Findings |
|---|---:|
| §A Status freshness | 2 |
| §B Headline-table reconciliation | 3 |
| §C Embedded-figure verification | 0 |
| §D Link resolution | 0 |
| §E Terminology drift | 4 (+ 2 allow-listed code idents) |
| §F Repo tour vs filesystem | 4 |
| §G Gitignore leak check | 0 |
| §H Reproduce.py scope alignment | 1 |
| **Total README findings** | **14** |

**Priority order** for fixes:
1. **§A status block** — single most-read region of the repo; 19-day stale date + obsolete M2-complete narrative misrepresents project state by 4 milestones (M3 → M6).
2. **§B headline table** — 3 stale rows on the README's headline artefact; each disagrees with `committed_criteria.md §G`. The phones row is doubly stale (matrix outcome + deployed mechanism).
3. **§F.2 `config/recipes/` → `config/profiles/`** — points the reader at a non-existent directory.
4. **§H reproduce.py model flag** — silent reproducibility gap; readers don't discover the multi-LLM extension without reading source.
5. **§F.1 add audit / logs / scripts** — three top-level dirs missing from the repo tour.
6. **§E terminology** — 4 prose drift fixes (recipe → steering profile / pipeline / procedure).
