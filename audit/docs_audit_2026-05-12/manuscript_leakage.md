# Phase 4 — Internal-artefact leakage in docs/manuscript/

**Date**: 2026-05-12 · **Files scanned**: 4 (methods.md, datasets.md, safety_ethics.md, limitations.md) · **Prior run**: 2026-05-11 ([`prior_manuscript_leakage.md`](prior_manuscript_leakage.md))

**Total prose hits**: 0 across 0 files. **Regressions: 0. Resolutions: 0.**

Per-file counts:

| File | Prose hits | Total matches (incl. code/backtick — preserved) | Δ vs prior |
|---|---:|---:|---|
| `docs/manuscript/methods.md` | 0 | 0 | unchanged |
| `docs/manuscript/datasets.md` | 0 | 1 | unchanged (same single preserved hit) |
| `docs/manuscript/safety_ethics.md` | 0 | 0 | unchanged |
| `docs/manuscript/limitations.md` | 0 | 0 | unchanged (no regressions on the scrubbed file) |

---

## RESOLVED hits (present in prior, absent today)

**None.** Prior run had 0 flagged prose hits — there is nothing to close.

---

## Flagged prose hits

**No prose hits flagged.** All 8 leakage patterns return zero matches outside fenced code blocks and backtick-quoted spans in the 4 manuscript files. The §Limitations scrub that completed on 2026-05-11 (per `docs/manuscript/CHANGELOG.md` §c-L1) continues to hold; no regressions introduced this audit window.

---

## Δ vs prior run — classification table

| file | line | pattern | hit | suggested_replacement | prior_status |
|---|---:|---|---|---|---|
| — | — | — | — | — | — |

(Table empty by construction: zero prose hits this run, zero in prior run.)

---

## Notes on preserved (code-block / backtick) hits

The same single backtick-preserved hit from the prior audit persists. Hand-inspected, no regression:

### The 1 preserved hit — hand-inspected

| File | Line | Pattern | Hit | Context | Verdict | Δ vs prior |
|---|---:|---|---|---|---|---|
| `docs/manuscript/datasets.md` | 23 | `git_sha` (regex `\b[0-9a-f]{7,}\b`) | `20250929` | `Claude Sonnet 4.5 (resolved model \`claude-sonnet-4-5-20250929\`)` | **False-positive on SHA regex**: the 8-digit string is a date suffix (2025-09-29) embedded in the Anthropic model identifier `claude-sonnet-4-5-20250929`, inside backticks. It is a code identifier (model id literal), not a git SHA, and is correctly preserved by the backtick-context rule. No flag, no action. | PERSISTED (identical line, identical context) |

### Patterns producing zero matches anywhere in all 4 files

The other 7 patterns (`tier_id`, `milestone_token`, `phase_step_token`, `internal_date`, `audit_plan_path`, `internal_codename`, `status_emoji`) return zero hits across all 4 manuscript files — not in prose, not in code, not in backticks. The 2026-05-11 §Limitations scrub (CHANGELOG §c-L1: 35+ Tier IDs, 9 dates, 2 git SHAs, 7 audit-plan filepaths, 8 internal results-file links, 5 compute-ops phrases, status emoji, ~13 internal codename rebrands) holds. No regressions detected on `limitations.md`; parallel state on `methods.md`, `datasets.md`, and `safety_ethics.md` remains clean.

---

## Summary

- **Total prose hits**: 0
- **Regressions**: 0 (no previously-clean file went dirty)
- **Resolutions**: 0 (prior run also had 0 prose hits to close)
- **Persistent preserved (non-prose)**: 1 (`datasets.md:23` SHA-regex false-positive on Anthropic model id — by-design)
