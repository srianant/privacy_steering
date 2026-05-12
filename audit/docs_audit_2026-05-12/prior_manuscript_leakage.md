# Phase 4 — Internal-artefact leakage in docs/manuscript/

**Date**: 2026-05-11 · **Files scanned**: 4 (methods.md, datasets.md, limitations.md, safety_ethics.md)

**Total prose hits**: 0 across 0 files.

Per-file counts:

| File | Prose hits | Total matches (incl. code/backtick — preserved) |
|---|---:|---:|
| `docs/manuscript/datasets.md` | 0 | 1 |
| `docs/manuscript/limitations.md` | 0 | 0 |
| `docs/manuscript/methods.md` | 0 | 0 |
| `docs/manuscript/safety_ethics.md` | 0 | 0 |

---

## Flagged prose hits (per CHANGELOG c-L1 replacement rules)

**No prose hits flagged.** All 8 leakage patterns return zero matches outside fenced code blocks and backtick-quoted spans in the 4 manuscript files. The §Limitations restructure that completed on 2026-05-11 (per CHANGELOG c-L1) holds; no regressions introduced.

---

## Notes on preserved (code-block / backtick) hits

Across all 4 files, 1 pattern match was detected inside a backtick-quoted span. Per the brief's classification rule ("Inside fenced code block / JSONL schema field literal: preserve, no flag"), this is preserved and not flagged.

### The 1 preserved hit — hand-inspected

| File | Line | Pattern | Hit | Context | Verdict |
|---|---:|---|---|---|---|
| `docs/manuscript/datasets.md` | 23 | `git_sha` (regex `\b[0-9a-f]{7,}\b`) | `20250929` | `Claude Sonnet 4.5 (resolved model `claude-sonnet-4-5-20250929`)` | **False-positive on SHA regex**: the 8-digit string is a date suffix (2025-09-29) embedded in the Anthropic model identifier `claude-sonnet-4-5-20250929`, inside backticks. It's a code identifier (model id literal), not a git SHA, and is correctly preserved by the backtick-context rule. No flag, no action. |

### Patterns producing zero matches anywhere (prose or code) in all 4 files

The other 7 patterns (`tier_id`, `milestone_token`, `phase_step_token`, `internal_date`, `audit_plan_path`, `internal_codename`, `status_emoji`) return zero hits across all 4 manuscript files — not in prose, not in code, not in backticks. The §Limitations restructure that completed on 2026-05-11 (CHANGELOG §c-L1 stripped 35+ Tier IDs, 9 dates, 2 git SHAs, 7 audit-plan filepaths, 8 internal results-file links, 5 compute-ops phrases, status emoji, and rebranded ~13 internal codenames in prose) holds. No regressions detected on `limitations.md`, and the parallel state on `methods.md`, `datasets.md`, and `safety_ethics.md` is clean by the same standard.
