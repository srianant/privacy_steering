# Phase 3 — Cross-doc consistency (content accuracy)

**Date**: 2026-05-11 · **Sources of truth**: [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md), [docs/manuscript/CHANGELOG.md](../../docs/manuscript/CHANGELOG.md), [docs/data_cards/_template.md](../../docs/data_cards/_template.md), [docs/RQ_STATUS.md §Terminology](../../docs/RQ_STATUS.md), [audit/committed_criteria.md §D](../committed_criteria.md)

Per the brief: every finding is **flagged**, none are **auto-fixed**.

---

## §A — Status alignment between `RQ_STATUS.md` and `RESULTS.md` (0 findings)

Compared per-RQ status symbols in the two "Status overview" / "Status summary" tables.

| RQ | `RQ_STATUS.md` row | `RESULTS.md` row | Verdict |
|---|---|---|---|
| **RQ1 — Efficiency vs baselines** | ⚠ partial | ⚠ partial | ✓ aligned |
| **RQ2 — Localization** | ✅ done | ✅ done | ✓ aligned |
| **RQ3 — Composability (privacy + tone)** | ⚠ split | ⚠ split | ✓ aligned |
| **RQ4 — SAE disentanglement** | ⚠ split | ⚠ split | ✓ aligned |
| **RQ5 — Cross-domain transfer** | ✅ done | ✅ done | ✓ aligned |
| **RQ6 — Corpus-confound audit protocol** | ✅ done | ✅ done | ✓ aligned |
| **Side-Effects #14 — Toxicity dual-use** | ✅ done | ✅ done | ✓ aligned |

**Verdict**: all 7 RQ statuses match. No findings.

---

## §B — Headline-number consistency (0 findings)

Identified shared numerical claims across multiple docs and verified each against the linked authoritative source. All checks pass with rounding-only variation (no `STALE` cases).

| Number | Citing docs | Authoritative source | Status |
|---|---|---|---|
| **n=105 phones OOD sweep, peak L08 drop = 0.365 ± 0.021** | `RQ_STATUS.md:124`, `limitations.md:37` | `results/llama-3-2-1b/layer_sweep/phones.md:29` shows `L08 \| 0.365 \| 0.021 \| ...` | ✓ verbatim match |
| **49/50 MIMIC notes injected** | `RQ_STATUS.md` (step 7a), `datasets.md:12,80`, `CHANGELOG.md`, `MODULE_MODEL_TRACKER.md` | `RQ_STATUS.md` (canonical step closure entry; consolidation matrix shows separate eval `n=30` per model × corpus, which is the *eval-sample* count distinct from the *injection-success* count) | ✓ consistent (49 = injection, 30 = eval-sample; not a contradiction) |
| **Qwen3 MIMIC regime: sem-sim 0.79 / rep 0.07 / drift 30 %** | `RESULTS.md:15,592`, `RQ_STATUS.md`, `datasets.md`, `CHANGELOG.md` | `results/analysis/clinical_corpus_consolidation.md:24` shows `qwen-3-8b \| mimic \| 30 \| 0.79 \| 0.073 \| 30.0% \| surgical ✅` | ✓ match (docs round `0.073` → `0.07`; not stale) |
| **Contextual sem-sim ranking (Qwen3 addresses, n=8): `lora` 0.497 > `instruction_prompt` 0.473 > `presidio` 0.440 > `caa_hybrid` 0.402** | `RQ_STATUS.md:123` (step 14), `RESULTS.md:11`, `limitations.md:55–57` | `results/qwen-3-8b/eval/baselines__contextual.md:44–47` shows the same 4 rows verbatim | ✓ exact match |
| **caa_hybrid rep-rate 0.237 ± 0.344** | same docs as above | same source file, line 45 | ✓ exact match |
| **cos(v_formality, v_addr) = 0.994** | `ARCHITECTURE.md:7,546,651,704,705,718,719`, `RESULTS.md:16,312`, `limitations.md:19` | self-contained (the value is a single empirical measurement quoted identically across all citing docs) | ✓ consistent |
| **Sweep cleanness 30/46 (65 %) on 1B matrix; 7–8/9 deployed cells** | `RQ_STATUS.md:83,138,156,165,173`, `RESULTS.md:12,74,378` | `RQ_STATUS.md` step 3 (`audit/committed_criteria.md §G` cited as tally source) | ✓ consistent across all citations |
| **Addresses 15–19 % depth band across 4 architectures (1B 18.8 %, 3B 17.9 %, 8B 15.6 %, Qwen3 16.7 %)** | `RQ_STATUS.md:159,166,173`, `RESULTS.md:12,74,378`, `MODULE_MODEL_TRACKER.md:141` | `RQ_STATUS.md` + per-model `layer_sweep/canonical.md`; 3B at `results/llama-3-2-3b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal.md` (peak L05 17.9 %, drop 0.497 ± 0.053) — cited consistently with the same numbers | ✓ consistent |
| **n=80 joint-subspace re-run; drop_names = 0.833 [CI 0.688, 0.958]; drop_addr = 0.456 [CI 0.216, 0.714]** | `ARCHITECTURE.md:542,561,659,718`, `RESULTS.md:16,253,326,346,406` | `ARCHITECTURE.md` `[^dl3]` footnote serves as the canonical retraction note; `RESULTS.md` repeats verbatim | ✓ consistent across all citations |
| **Side-Effects #14: 1B −80 %, 8B +8.5×, Qwen3 +1.7× / +53× threat class** | `RQ_STATUS.md` (Side-Effects #14 row), `RESULTS.md:17`, `safety_ethics.md`, `limitations.md:79` | `safety_ethics.md` is the relocated canonical writeup; `RESULTS.md` overview row uses identical numbers | ✓ consistent |

**Verdict**: every multi-doc number resolves to the same value (within rounding) and matches the authoritative source file where one is linked. No `STALE` cases.

---

## §C — Date consistency (0 findings)

| Doc | Top-of-doc date marker | Max date inside doc | Inversion? |
|---|---|---|---|
| `docs/RESULTS.md` | *"Per-RQ status as of 2026-05-09"* | 2026-05-09 | No |
| `docs/RQ_STATUS.md` | *"Date: 2026-05-06 · Last refresh: 2026-05-11"* | 2026-05-11 | No (matches `Last refresh`) |
| `docs/ARCHITECTURE.md` | no top-of-doc date marker | 2026-05-09 (presentation-only Changelog footer) | No |
| `docs/MODULE_MODEL_TRACKER.md` | no top-of-doc date marker | 2026-05-11 | No |
| `docs/manuscript/CHANGELOG.md` | *"2026-05-11"* (in H1) | 2026-05-11 | No |
| `docs/manuscript/datasets.md` | no top-of-doc date marker | n/a | No |
| `docs/manuscript/limitations.md` | no top-of-doc date marker | n/a | No |
| `docs/manuscript/methods.md` | no top-of-doc date marker | n/a | No |
| `docs/manuscript/safety_ethics.md` | no top-of-doc date marker | n/a | No |
| `docs/LICENSES.md` | no top-of-doc date marker | n/a | No |
| `docs/data_cards/*.md` | per-card version line | varies (per-card; not audited cross-card) | No |

**Verdict**: every doc with a top-of-doc date marker is internally consistent — no later date inside contradicts the stated last-refresh value. `RESULTS.md` was modified during the recent session (its on-disk mtime is newer than 2026-05-09) but no in-doc date is later than the stated cutoff, so the brief's check passes.

---

## §D — Citation format across the 4 manuscript files (2 findings)

### §D.1 — Unused bibkey in `methods.md`

**FINDING D-1** — `docs/manuscript/methods.md` lists `zou2023repe` in its bibkey footer (line 129) but the inline body has **zero** references to "Zou", "RepE", or "Representation Engineering". The author should either (a) add a §Introduction sentence citing Zou et al. (2023) for RepE positioning, or (b) remove the unused bibkey from the footer.

| File | Bibkeys listed | Inline-used | Unused |
|---|---|---|---|
| `methods.md` | 5 (`panickssery2024caa`, `turner2023actadd`, **`zou2023repe`**, `faria2025privacyscalpel`, `wang2020alignment`) | 4 | 1 (`zou2023repe`) |
| `datasets.md` | 5 (`pilan2022tab`, `pavlick2016formality`, `sarkar2025notfullysynthetic`, `johnson2023mimic`, `douglass2007deidmedical`) | 5 | 0 |
| `limitations.md` | 0 (no bibkey footer; 2 inline cites) | 2 inline cites with no listed bibkeys | n/a — footer absent |
| `safety_ethics.md` | 0 (no inline cites, no bibkey footer) | 0 | 0 |

### §D.2 — Citation-form drift (aggregate)

**FINDING D-2** — The brief's canonical form is `Author et al. (YYYY)`. Across the 4 manuscript files, citation forms are inconsistent: roughly half use the **narrative form** (`Author et al. (YYYY)`) and half use the **parenthetical form** (`(Author et al., YYYY)`). These are both standard APA conventions used in different contexts (narrative when the author-citation is the subject of the sentence; parenthetical when the citation attributes a fact in passing), but per the brief's literal rule any deviation from `Author et al. (YYYY)` is drift.

Narrative-form occurrences (8):
- `methods.md:5`, `methods.md:11`, `methods.md:66`, `methods.md:68`, `methods.md:70` (× 2 cites)
- `datasets.md:88` (Sarkar et al. (2025))
- `limitations.md:47` (Panickssery et al. (2024))

Parenthetical-form occurrences (~9):
- `methods.md:93` — `(Wang & Isola, 2020)`
- `datasets.md:12,80` — `(Johnson et al., 2023)` (twice)
- `datasets.md:13,84` — `(Douglass, 2007)` (twice)
- `datasets.md:15,94` — `(Pilán & Lison, 2022)` (twice)
- `datasets.md:69` — `(Pavlick & Tetreault, 2016 derivative)`
- `limitations.md:17` — `(Pavlick & Tetreault, 2016)`

**Suggested resolution**: either (a) accept both as standard APA conventions and update the brief's rule to allow both (narrative when author is the subject; parenthetical otherwise), or (b) globally convert to one form. The parenthetical form is grammatically required for sentences like *"The Pavlick formality dataset (Pavlick & Tetreault, 2016) is structurally length-bimodal"* — rewriting to narrative form (*"The Pavlick formality dataset, described by Pavlick & Tetreault (2016), is structurally length-bimodal"*) would be awkward. The pragmatic call is (a). Either way, the inconsistency is flagged per the brief.

---

## §E — Terminology consistency: prose drift in `docs/` (5 findings)

The `docs/RQ_STATUS.md` Terminology table is authoritative. Three renames are codified there:

- `recipe` → **steering profile** (renamed per the §Terminology row at line 45)
- `pre-registered` → **committed** (renamed per the §Terminology row at line 51)
- `register` (sociolinguistic sense) → **writing style** (renamed per `ARCHITECTURE.md` Decision Log row 711, footnote `[^dl9]`)

Prose drift across `docs/` (excluding code identifiers, schema fields, and the terminology-rename rows themselves, which mention the deprecated terms verbatim by design):

### §E.1 — `recipe` (deprecated → `steering profile`)

**FINDING E-1** — `docs/RQ_STATUS.md:201` (step 1 description for RQ3) contains: *"CAA recipe identical to privacy extraction"*. Should be *"CAA pipeline identical to privacy extraction"* or *"the same CAA mean-difference procedure"*.

**FINDING E-2** — `docs/manuscript/methods.md:84` (§Tone vectors for composability) contains: *"using the same CAA mean-difference recipe"*. Should be *"using the same CAA mean-difference procedure"* or *"using the same CAA mean-difference pipeline"*.

(Note: `docs/RQ_STATUS.md:45` contains `(replaces the previously-used term "recipe")` — this is the definition row and intentionally quotes the deprecated term as part of its replacement-rule statement. Not flagged.)

### §E.2 — `pre-registered` (deprecated → `committed`)

No prose drift found. The only occurrence is in `docs/RQ_STATUS.md:51`: *"(replaces 'pre-registered')"* — the definition row itself, intentional. Clean.

### §E.3 — `register` (sociolinguistic sense, deprecated → `writing style`)

**FINDING E-3** — `docs/manuscript/limitations.md:29` contains: *"...the names hook on architecturally diverse models requires a domain-matched re-extraction when register diversity is non-trivial."* Should be *"...when writing-style diversity is non-trivial"*.

**FINDING E-4** — `docs/RESULTS.md:476` has the section heading: *"### 6.4.4 Names register control (closed; collapse retracted 2026-05-09)"*. Should be *"### 6.4.4 Names writing-style control"*.

**FINDING E-5** — `docs/RESULTS.md:696` has the section heading: *"### 8.1 Names register control (closed; collapse claim retracted)"*. Same rename: *"### 8.1 Names writing-style control"*.

(Note: `docs/ARCHITECTURE.md:711` + footnote `[^dl9]:724` contain the Decision-Log entry that documents the `register` → `writing style` rename and intentionally quote the deprecated term as part of the rename rationale. Not flagged.)

(Note: `docs/manuscript/methods.md:48` contains *"We register a forward hook on `model.model.layers[l-1]`..."*. This is the verb *"to register"* (install a hook), not the sociolinguistic noun. Not flagged.)

---

## §E summary

| Term | Locations to fix | Count |
|---|---|---:|
| `recipe` (sociolinguistic-of-pipeline) → `steering profile` / `pipeline` / `procedure` | `RQ_STATUS.md:201`, `methods.md:84` | 2 |
| `register` (sociolinguistic) → `writing style` | `limitations.md:29`, `RESULTS.md:476`, `RESULTS.md:696` | 3 |
| `pre-registered` → `committed` | (none found in prose) | 0 |
| **Total §E findings** | | **5** |

---

## §F — Informational: audit-file terminology drift (1 item, NOT auto-fixed)

Same deprecated-term scan applied to the two audit dossiers — `audit/data_audit.md` and `audit/committed_criteria.md`. Per the brief, these are NOT proposed for any docs-side fix; they are surfaced so that a reader clicking from `docs/` into an audit file knows they may encounter older terminology.

| Term | audit/data_audit.md | audit/committed_criteria.md |
|---|---:|---:|
| `recipe` | 0 occurrences | 0 occurrences |
| `pre-registered` / `pre-register` | 0 | 0 |
| `register` (sociolinguistic) | 0 | 0 |
| `seeds` (vs canonical `resamples`) | 0 | **23 occurrences** |

### `INFO_AUDIT_TERM_DRIFT` — `audit/committed_criteria.md` uses `seeds` (23×) vs the doc-side canonical `resamples`

The `audit/committed_criteria.md` body uses `seeds` throughout (e.g., line 43: *"≥2 of 3 seeds agree on the peak layer within ±1 layer"*; line 287–290: *"Per-seed mean drop ... N_PROMPTS_PER_SEED = 100 ... Multi-seed peak"*). This is by-design — the file's own **§Reframing addendum (2026-05-07)** at line 6 explicitly preserves the historical text *verbatim as part of the historical record* and notes: *"In the historical text below, 'seeds' means the same thing as 'resamples' above."* The drift is **acknowledged and explained inline** within the same file; it survives because of the file's locked-historical-text rule (per Procedural rule 1 cited in §D).

**Implication for cross-referencing reader**: when a `docs/` reader clicks from a `resamples`-using citation (e.g., `RQ_STATUS.md` Terminology table → `audit/committed_criteria.md`), they will encounter `seeds` in the linked file and need to consult the reframing addendum to confirm equivalence. This is not flagged as a `docs/` fix because the rename memory rule applies only to `docs/` and the audit file's reframing addendum already mediates the terminology gap.

Not proposed for docs-side fix.

---

## Summary tally

| Section | Findings |
|---|---:|
| §A Status alignment | 0 |
| §B Headline numbers | 0 |
| §C Date consistency | 0 |
| §D Citation format | 2 |
| §E Terminology consistency | 5 |
| **Total `docs/` findings** | **7** |
| §F Informational (audit-file drift; NOT auto-fixed) | 1 |
