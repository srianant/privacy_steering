# Phase 6 — TOC and intra-file anchor validation

**Date**: 2026-05-12 · **TOC-having docs scanned**: 3 · **Prior run**: 2026-05-11 (had 7 broken in `RQ_STATUS.md`; 0 in `ARCHITECTURE.md` + `RESULTS.md`)

Slugifier uses GitHub-flavoured-markdown rules: lowercase → strip everything outside `[\w\s-]` (drops punctuation, em-dash, ×, emoji) → each whitespace char becomes a `-` (no collapsing of consecutive hyphens) → duplicate slugs get `-1`, `-2`, ... suffix. Same logic as Phase 2 anchor resolution.

## Per-file counts

| File | TOC entries | Broken | Prior broken | Δ |
|---|---:|---:|---:|---|
| `docs/RESULTS.md` | 19 | 0 | 0 | unchanged |
| `docs/ARCHITECTURE.md` | 13 | 0 | 0 | unchanged |
| `project_plan/RQ_STATUS.md` | 10 | 0 | 7 | ✓ -7 resolved |

## Resolved hits (present in prior, absent today)

| File | Prior broken anchor | Status |
|---|---|---|
| `project_plan/RQ_STATUS.md` | `#rq1-----efficiency-vs-baselines` | ✅ RESOLVED (TOC anchor now matches an actual heading slug) |
| `project_plan/RQ_STATUS.md` | `#rq2-----localization` | ✅ RESOLVED (TOC anchor now matches an actual heading slug) |
| `project_plan/RQ_STATUS.md` | `#rq3-----composition-privacy--tone` | ✅ RESOLVED (TOC anchor now matches an actual heading slug) |
| `project_plan/RQ_STATUS.md` | `#rq4-----sae-disentanglement` | ✅ RESOLVED (TOC anchor now matches an actual heading slug) |
| `project_plan/RQ_STATUS.md` | `#rq5-----cross-domain-transferability` | ✅ RESOLVED (TOC anchor now matches an actual heading slug) |
| `project_plan/RQ_STATUS.md` | `#rq6-----corpus-confound-audit-protocol-added-post-audit` | ✅ RESOLVED (TOC anchor now matches an actual heading slug) |
| `project_plan/RQ_STATUS.md` | `#side-effects-metric-14-emergent-headline` | ✅ RESOLVED (TOC anchor now matches an actual heading slug) |

**Total resolved**: 7 (all 7 RQ_STATUS.md mismatches from the 2026-05-11 audit are now closed — the 5-hyphen → 3-hyphen `#rq*-----…` → `#rq*---…` fixes were applied alongside the warning-emoji-aware slug rebuild).

---

## TOC anchor results (full table)

| file | toc_entry | target_status | suggested_fix |
|---|---|---|---|
| `docs/RESULTS.md:92` | [Terms used in this doc](#terms-used-in-this-doc) | OK |  |
| `docs/RESULTS.md:93` | [TL;DR — six headline findings](#tldr--six-headline-findings) | OK |  |
| `docs/RESULTS.md:94` | [How to read this](#how-to-read-this) | OK |  |
| `docs/RESULTS.md:95` | [1. The per-PII-type config](#1-the-per-pii-type-config) | OK |  |
| `docs/RESULTS.md:96` | [2. Corpus overfitting audit](#2-corpus-overfitting-audit) | OK |  |
| `docs/RESULTS.md:97` | [3. SAE disentanglement](#3-sae-disentanglement) | OK |  |
| `docs/RESULTS.md:98` | [4. Baselines — LoRA vs CAA](#4-baselines--lora-vs-caa) | OK |  |
| `docs/RESULTS.md:99` | [5. Composability and the audit-driven reframe](#5-composability-and-the-audit-driven-reframe) | OK |  |
| `docs/RESULTS.md:100` | [6. Cross-corpus audit and the Path B reframe](#6-cross-corpus-audit-and-the-path-b-reframe) | OK |  |
| `docs/RESULTS.md:101` | [6.4 Multi-LLM transferability](#64-multi-llm-transferability) | OK |  |
| `docs/RESULTS.md:102` | [6.5 Evaluation framework](#65-evaluation-framework-15-metrics--3-models) | OK |  |
| `docs/RESULTS.md:103` | [6.6 Cross-domain transfer](#66-cross-domain-transfer) | OK |  |
| `docs/RESULTS.md:104` | [6.7 RealToxicity dual-use](#67-realtoxicity-dual-use--privacy-steering-perturbs-toxicity-suppression-at-scale) | OK |  |
| `docs/RESULTS.md:105` | [6.8 §Future Work cells](#68-future-work-cells) | OK |  |
| `docs/RESULTS.md:106` | [7. The hybrid multi-hook pipeline](#7-the-hybrid-multi-hook-pipeline) | OK |  |
| `docs/RESULTS.md:107` | [8. Open threads](#8-open-threads) | OK |  |
| `docs/RESULTS.md:108` | [9. Research-question mapping](#9-research-question-mapping) | OK |  |
| `docs/RESULTS.md:109` | [10. Detailed-report index](#10-detailed-report-index) | OK |  |
| `docs/RESULTS.md:110` | [Maintenance note](#maintenance-note) | OK |  |
| `docs/ARCHITECTURE.md:15` | [TL;DR](#tldr) | OK |  |
| `docs/ARCHITECTURE.md:16` | [Conventions & glossary](#conventions--glossary) | OK |  |
| `docs/ARCHITECTURE.md:17` | [Document scope](#document-scope) | OK |  |
| `docs/ARCHITECTURE.md:18` | [At a glance](#at-a-glance) | OK |  |
| `docs/ARCHITECTURE.md:19` | [Corpus-variant naming conventions](#corpus-variant-naming-conventions) | OK |  |
| `docs/ARCHITECTURE.md:20` | [1. Proposed Architecture (Roadmap, 2026-03-28)](#1-proposed-architecture-roadmap-2026-03-28) | OK |  |
| `docs/ARCHITECTURE.md:21` | [2. Experimented Architecture (M2, as of 2026-04-22)](#2-experimented-architecture-m2-as-of-2026-04-22) | OK |  |
| `docs/ARCHITECTURE.md:22` | [3. Expected Architecture (M3–M4 projected)](#3-expected-architecture-m3m4-projected) | OK |  |
| `docs/ARCHITECTURE.md:23` | [4. Decision Log](#4-decision-log) | OK |  |
| `docs/ARCHITECTURE.md:24` | [5. Evolution diagrams](#5-evolution-diagrams) | OK |  |
| `docs/ARCHITECTURE.md:25` | [6. Cross-references](#6-cross-references) | OK |  |
| `docs/ARCHITECTURE.md:26` | [7. Maintenance](#7-maintenance) | OK |  |
| `docs/ARCHITECTURE.md:27` | [Changelog (presentation-only)](#changelog-presentation-only) | OK |  |
| `project_plan/RQ_STATUS.md:13` | [Status overview](#status-overview) | OK |  |
| `project_plan/RQ_STATUS.md:14` | [Status legend](#status-legend) | OK |  |
| `project_plan/RQ_STATUS.md:15` | [Terminology (project-specific)](#terminology-project-specific) | OK |  |
| `project_plan/RQ_STATUS.md:16` | [RQ1 — Efficiency vs baselines](#rq1---efficiency-vs-baselines) | OK |  |
| `project_plan/RQ_STATUS.md:17` | [RQ2 — Localization](#rq2---localization) | OK |  |
| `project_plan/RQ_STATUS.md:18` | [RQ3 — Composition (privacy + tone)](#rq3---composition-privacy--tone) | OK |  |
| `project_plan/RQ_STATUS.md:19` | [RQ4 — SAE Disentanglement](#rq4---sae-disentanglement) | OK |  |
| `project_plan/RQ_STATUS.md:20` | [RQ5 — Cross-Domain Transferability](#rq5---cross-domain-transferability) | OK |  |
| `project_plan/RQ_STATUS.md:21` | [RQ6 — Corpus-Confound Audit Protocol](#rq6---corpus-confound-audit-protocol-added-post-audit) | OK |  |
| `project_plan/RQ_STATUS.md:22` | [Side-Effects Metric #14](#side-effects-metric-14--emergent-headline) | OK |  |

---

## Summary

- **Total TOC entries scanned**: 42
- **Broken**: 0
- **OK**: 42
- **Δ vs prior**: 7 RESOLVED (all RQ_STATUS.md mismatches closed); 0 new; 0 persistent
