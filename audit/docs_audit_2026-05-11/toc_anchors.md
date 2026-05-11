# Phase 6 — TOC and intra-file anchor validation

**Date**: 2026-05-11 · **TOC-having docs scanned**: 3 (`docs/ARCHITECTURE.md`, `docs/RESULTS.md`, `docs/RQ_STATUS.md`)

Per-file counts:

| File | TOC entries | Broken |
|---|---:|---:|
| `docs/ARCHITECTURE.md` | 13 | 0 |
| `docs/RESULTS.md` | 19 | 0 |
| `docs/RQ_STATUS.md` | 10 | 7 |

---

## TOC anchor results

| file | toc_entry | target_status | suggested_fix |
|---|---|---|---|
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
| `docs/RQ_STATUS.md:13` | [Status overview](#status-overview) | OK |  |
| `docs/RQ_STATUS.md:14` | [Status legend](#status-legend) | OK |  |
| `docs/RQ_STATUS.md:15` | [Terminology (project-specific)](#terminology-project-specific) | OK |  |
| `docs/RQ_STATUS.md:16` | [RQ1 — Efficiency vs baselines](#rq1-----efficiency-vs-baselines) | BROKEN (CLOSE) | #rq1---efficiency-vs-baselines |
| `docs/RQ_STATUS.md:17` | [RQ2 — Localization](#rq2-----localization) | BROKEN (CLOSE) | #rq2---localization |
| `docs/RQ_STATUS.md:18` | [RQ3 — Composition (privacy + tone)](#rq3-----composition-privacy--tone) | BROKEN (CLOSE) | #rq3---composition-privacy--tone |
| `docs/RQ_STATUS.md:19` | [RQ4 — SAE Disentanglement](#rq4-----sae-disentanglement) | BROKEN (CLOSE) | #rq4---sae-disentanglement |
| `docs/RQ_STATUS.md:20` | [RQ5 — Cross-Domain Transferability](#rq5-----cross-domain-transferability) | BROKEN (CLOSE) | #rq5---cross-domain-transferability |
| `docs/RQ_STATUS.md:21` | [RQ6 — Corpus-Confound Audit Protocol](#rq6-----corpus-confound-audit-protocol-added-post-audit) | BROKEN (CLOSE) | #rq6---corpus-confound-audit-protocol-added-post-audit |
| `docs/RQ_STATUS.md:22` | [Side-Effects Metric #14](#side-effects-metric-14-emergent-headline) | BROKEN (CLOSE) | #side-effects-metric-14--emergent-headline |

---

## Matched-heading column (for OK rows) — for cross-reference

All 35 OK rows resolve to an existing heading in the same file. Suppressed for brevity; the heading text for each OK row can be derived from the anchor by matching against the file's H1–H6.

## Summary

- **Total TOC entries scanned**: 42
- **Broken**: 7
- **OK**: 35
