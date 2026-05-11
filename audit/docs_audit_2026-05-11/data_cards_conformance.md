# Phase 5 — Data-card schema conformance

**Date**: 2026-05-11 · **Cards scanned**: 10 (excluding `_template.md`)

Canonical schema from [`docs/data_cards/_template.md`](../../docs/data_cards/_template.md): 11 H2 sections — Identity, Source, Licence, Size & composition, Schema, Splits, Quality checks, Known biases & limitations, Ethics, Reproduction, Changelog. Fuzzy matching strips parenthetical suffixes (e.g., `Quality checks (per ...)` matches `Quality checks`) and accepts US-English `License` ↔ British `Licence` as equivalent.

---

## Conformance table

| card | missing_sections | broken_source_urls | broken_reproduction_refs |
|---|---|---|---|
| `contextual_pii.md` | Splits; Quality checks; Known biases & limitations; Ethics; Reproduction; Changelog | — | — |
| `deidmedical.md` | Splits; Quality checks; Known biases & limitations; Ethics; Reproduction; Changelog | — | — |
| `mimic_discharge.md` | Splits; Quality checks; Known biases & limitations; Ethics; Reproduction; Changelog | — | — |
| `pii_addresses.md` | — | — | — |
| `pii_names.md` | — | — | — |
| `pii_phones.md` | — | — | — |
| `synthetic_clinical.md` | Size & composition | — | — |
| `tone_formality.md` | — | — | — |
| `tone_politeness.md` | — | — | — |
| `tone_sentiment.md` | — | — | — |

---

## Accepted-variant notes (informational; not counted as deviations)

- **`pii_addresses.md`**: `Size & composition` split into `## Size` + `## Composition` (acceptable variant)
- **`pii_names.md`**: `Size & composition` split into `## Size` + `## Composition` (acceptable variant)
- **`pii_phones.md`**: `Size & composition` split into `## Size` + `## Composition` (acceptable variant)
- **`tone_formality.md`**: `Size & composition` split into `## Size` + `## Composition` (acceptable variant)
- **`tone_politeness.md`**: `Size & composition` split into `## Size` + `## Composition` (acceptable variant)
- **`tone_sentiment.md`**: `Size & composition` split into `## Size` + `## Composition` (acceptable variant)

---

## Summary

- **Cards scanned**: 10
- **Cards with at least one deviation**: 4
- **Cards fully conformant**: 6

