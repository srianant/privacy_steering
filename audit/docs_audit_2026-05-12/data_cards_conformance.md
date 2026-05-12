# Phase 5 — Data-card schema conformance

**Date**: 2026-05-12 · **Cards scanned**: 10 (excluding `_template.md`) · **Prior run**: 2026-05-11 ([prior conformance](../docs_audit_2026-05-11/data_cards_conformance.md))

Canonical schema from [`docs/data_cards/_template.md`](../../docs/data_cards/_template.md): 11 H2 sections — **Identity, Source, Licence, Size & composition, Schema, Splits, Quality checks, Known biases & limitations, Ethics, Reproduction, Changelog**. Per the §Phase-5 brief, the only accepted variant is parenthetical suffix on *Size & composition* (e.g., `Size & composition (filtered cache)`). Defensive widening also accepts parenthetical suffixes on `Schema`, `Splits`, `Quality checks`, `Reproduction`.

**Note on stricter rule vs prior audit**: the prior run treated `## Size` + `## Composition` (split into two separate H2s) as an *acceptable variant* and listed it under *informational notes*, not deviations. The current run follows the §Phase-5 brief literally: the split is **not** in the allow-list, so the 6 cards using it are flagged as missing the required `## Size & composition` section.

---

## Conformance table

| card | missing_sections | broken_source_urls | broken_reproduction_refs | Δ vs prior |
|---|---|---|---|---|
| `contextual_pii.md` | — | — | — | RESOLVED (prior missing: 6 sections) |
| `deidmedical.md` | — | — | — | RESOLVED (prior missing: 6 sections) |
| `mimic_discharge.md` | — | — | `python -m data.mimic_inject` → expected `src/data/mimic_inject.py` | PARTIAL RESOLVE (prior 6 → now 1) |
| `pii_addresses.md` | Size & composition | — | — | NEW under literal brief — prior treated `## Size` + `## Composition` split as informational variant; the §brief explicitly enumerates required sections and the split is not in the allow-list |
| `pii_names.md` | Size & composition | — | — | NEW under literal brief — prior treated `## Size` + `## Composition` split as informational variant; the §brief explicitly enumerates required sections and the split is not in the allow-list |
| `pii_phones.md` | Size & composition | — | — | NEW under literal brief — prior treated `## Size` + `## Composition` split as informational variant; the §brief explicitly enumerates required sections and the split is not in the allow-list |
| `synthetic_clinical.md` | — | — | — | RESOLVED (prior missing: 1 sections) |
| `tone_formality.md` | Size & composition | — | — | NEW under literal brief — prior treated `## Size` + `## Composition` split as informational variant; the §brief explicitly enumerates required sections and the split is not in the allow-list |
| `tone_politeness.md` | Size & composition | — | — | NEW under literal brief — prior treated `## Size` + `## Composition` split as informational variant; the §brief explicitly enumerates required sections and the split is not in the allow-list |
| `tone_sentiment.md` | Size & composition | — | — | NEW under literal brief — prior treated `## Size` + `## Composition` split as informational variant; the §brief explicitly enumerates required sections and the split is not in the allow-list |

---

## Findings detail

### `mimic_discharge.md`

- **Broken `python -m`**: `data.mimic_inject` (expected at `src/data/mimic_inject.py`) — the data card itself labels this as a placeholder (*"script-name TBD; pipeline-stage placeholder"*). The actual implemented module is **`src/data/mimic_injector.py`** (note trailing `or`); the command should be `python -m data.mimic_injector` once the injector pipeline is wired.

### `pii_addresses.md`

- **Missing section**: `## Size & composition` — present as **`## Size`** + **`## Composition`** (two separate H2s). Suggested fix: merge into single `## Size & composition` to match the template; OR formally extend the template to allow the split as a variant.

### `pii_names.md`

- **Missing section**: `## Size & composition` — present as **`## Size`** + **`## Composition`** (two separate H2s). Suggested fix: merge into single `## Size & composition` to match the template; OR formally extend the template to allow the split as a variant.

### `pii_phones.md`

- **Missing section**: `## Size & composition` — present as **`## Size`** + **`## Composition`** (two separate H2s). Suggested fix: merge into single `## Size & composition` to match the template; OR formally extend the template to allow the split as a variant.

### `tone_formality.md`

- **Missing section**: `## Size & composition` — present as **`## Size`** + **`## Composition`** (two separate H2s). Suggested fix: merge into single `## Size & composition` to match the template; OR formally extend the template to allow the split as a variant.

### `tone_politeness.md`

- **Missing section**: `## Size & composition` — present as **`## Size`** + **`## Composition`** (two separate H2s). Suggested fix: merge into single `## Size & composition` to match the template; OR formally extend the template to allow the split as a variant.

### `tone_sentiment.md`

- **Missing section**: `## Size & composition` — present as **`## Size`** + **`## Composition`** (two separate H2s). Suggested fix: merge into single `## Size & composition` to match the template; OR formally extend the template to allow the split as a variant.

---

## Summary

- **Cards scanned**: 10
- **Cards with at least one deviation**: 7
- **Cards fully conformant**: 3
- **Total deviations**: 7  (6 missing-section · 0 broken-URL · 1 broken-reproduction-ref)
- **Resolutions since prior audit**: 3 cards (sections previously flagged as missing now present)

### Disposition

- **6 missing-section findings** are all the same `## Size` + `## Composition` split (6 cards: `pii_addresses`, `pii_names`, `pii_phones`, `tone_formality`, `tone_politeness`, `tone_sentiment`). Recommend a one-line edit to merge to `## Size & composition` per template, OR extending the template's allow-list to formalise the split. No content change is needed for either fix.
- **1 broken-reproduction-ref** (`mimic_discharge.md:89`, `python -m data.mimic_inject`) — the card self-labels this as a TBD placeholder. The implemented module is `src/data/mimic_injector.py`; fix is `s/mimic_inject/mimic_injector/` in that one line, optionally removing the *"script-name TBD"* inline comment.
- **3 cards** (`contextual_pii`, `deidmedical`, `mimic_discharge`) resolved 6 missing-section findings each from the prior audit — those cards now carry the full template H2 set.
- **1 card** (`synthetic_clinical`) resolved 1 missing-section finding (`Size & composition` now present at line 17).
