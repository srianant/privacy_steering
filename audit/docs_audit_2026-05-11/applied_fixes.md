# Phase 7 — Applied auto-fixes (mechanical, low-risk)

**Date**: 2026-05-11 · **Files modified**: 4 · **Hunks staged**: 7 · **Net**: 13 insertions / 13 deletions

`git diff --stat docs/` (post-staging via `git add docs/`):

```
 docs/RESULTS.md                |  6 +++---
 docs/RQ_STATUS.md              | 16 ++++++++--------
 docs/manuscript/limitations.md |  2 +-
 docs/manuscript/methods.md     |  2 +-
 4 files changed, 13 insertions(+), 13 deletions(-)
```

Fixes are grouped by category. Hunk counts in the per-category headings sum to the 7 hunks above.

---

## Category 1 — Broken internal links auto-fixed (0 hunks)

None. The 3 internal broken links surfaced in `internal_links_status.csv` (2× `notebooks/_archived/` references in `ARCHITECTURE.md` lines 385 / 572; 1× boilerplate `path/to/file.md` example on `ARCHITECTURE.md:855`) are **flagged** in §2 of the consolidated report, not auto-fixed — see audit_report.md §2.

---

## Category 2 — External URL fixes auto-fixed (1 hunk — RESULTS.md)

### Hunk 1 · `docs/RESULTS.md:722` — Llama-Scope HF org move

`external_links_status.csv` recorded `https://huggingface.co/fnlp/Llama-Scope` as `MOVED` (HTTP 200 at `https://huggingface.co/OpenMOSS-Team/Llama-Scope`). The HF organisation was transferred from `fnlp/` to `OpenMOSS-Team/`.

```diff
@@ -722,7 +722,7 @@ Open question that survives: the per-cell (Mode A) addresses-recovery behaviour

 **Phase 2 items (main-track-specific extensions):**

-- **Multi-LLM replication.** Llama-3.2-1B is the only LLM exercised today. `main_track_plan.md` Phase 2.1: replicate per-PII-type config + diagnostics + hybrid pipeline on **Llama-3.1-8B** (scale axis, same architecture family; SAE coverage via [`fnlp/Llama-Scope`](https://huggingface.co/fnlp/Llama-Scope)) and Qwen3-8B (vendor + tokenizer axis; SAE coverage via [`adamkarvonen/qwen3-8b-saes`](https://huggingface.co/adamkarvonen/qwen3-8b-saes) at 25/50/75% depth). Establishes that L03/L12 isn't a 1B artifact, and extends Hook #2's SAE feature ablation across both scale (1B → 8B Llama family) and vendor (Llama → Qwen3) axes. The existing scaffold is [`project_plan/run_any_llm.md`](../project_plan/run_any_llm.md), now in-scope.
+- **Multi-LLM replication.** Llama-3.2-1B is the only LLM exercised today. `main_track_plan.md` Phase 2.1: replicate per-PII-type config + diagnostics + hybrid pipeline on **Llama-3.1-8B** (scale axis, same architecture family; SAE coverage via [`OpenMOSS-Team/Llama-Scope`](https://huggingface.co/OpenMOSS-Team/Llama-Scope)) and Qwen3-8B (vendor + tokenizer axis; SAE coverage via [`adamkarvonen/qwen3-8b-saes`](https://huggingface.co/adamkarvonen/qwen3-8b-saes) at 25/50/75% depth). Establishes that L03/L12 isn't a 1B artifact, and extends Hook #2's SAE feature ablation across both scale (1B → 8B Llama family) and vendor (Llama → Qwen3) axes. The existing scaffold is [`project_plan/run_any_llm.md`](../project_plan/run_any_llm.md), now in-scope.
- **4-baseline × 15-metric matrix.** Currently LoRA + CAA only, partly qualitative. Phase 2.2 executes M3_plan.md §2.1 + §2.4 + §2.8 across all three model scales.
```

**Note (out of strict Phase 7 scope; flagged for follow-on)**: two additional bare-string `fnlp/Llama-Scope` references survive at `docs/LICENSES.md:32` and `docs/RESULTS.md:165`. Both are presentational labels (not clickable URLs in the `external_links_status.csv` extract), so they were not in scope for the URL-status auto-fixer. Routed to M6 follow-on (see audit_report.md §2 / "Routed to M6").

---

## Category 3 — TOC anchor mismatches auto-fixed (1 hunk — RQ_STATUS.md TOC block)

### Hunk 2 · `docs/RQ_STATUS.md:13-19` — 7 anchor slug corrections (single contiguous hunk)

All 7 TOC entries in `toc_anchors.md` flagged `BROKEN (CLOSE)` had the same root cause: the slug algorithm originally embedded an extra `--` for the em-dash even though GitHub strips non-`[a-z0-9-_]` characters rather than substituting. Each fix removes 2 redundant hyphens (`-----` → `---`); the Side-Effects entry adds 1 (the `#14` → `14--emergent` gap needs a double-hyphen because `#` is stripped and leaves the two surrounding hyphens adjacent).

```diff
@@ -13,13 +13,13 @@ Single-source status of every RQ from the [8-week roadmap](8-week-roadmap.pdf) p
 - [Status overview](#status-overview)
 - [Status legend](#status-legend)
 - [Terminology (project-specific)](#terminology-project-specific)
-- [RQ1 — Efficiency vs baselines](#rq1-----efficiency-vs-baselines)
-- [RQ2 — Localization](#rq2-----localization)
-- [RQ3 — Composition (privacy + tone)](#rq3-----composition-privacy--tone)
-- [RQ4 — SAE Disentanglement](#rq4-----sae-disentanglement)
-- [RQ5 — Cross-Domain Transferability](#rq5-----cross-domain-transferability)
-- [RQ6 — Corpus-Confound Audit Protocol](#rq6-----corpus-confound-audit-protocol-added-post-audit)
-- [Side-Effects Metric #14](#side-effects-metric-14-emergent-headline)
+- [RQ1 — Efficiency vs baselines](#rq1---efficiency-vs-baselines)
+- [RQ2 — Localization](#rq2---localization)
+- [RQ3 — Composition (privacy + tone)](#rq3---composition-privacy--tone)
+- [RQ4 — SAE Disentanglement](#rq4---sae-disentanglement)
+- [RQ5 — Cross-Domain Transferability](#rq5---cross-domain-transferability)
+- [RQ6 — Corpus-Confound Audit Protocol](#rq6---corpus-confound-audit-protocol-added-post-audit)
+- [Side-Effects Metric #14](#side-effects-metric-14--emergent-headline)
```

---

## Category 4 — Terminology drift auto-fixed per Phase 3 §E (5 hunks across 4 files)

User decided 2026-05-11 (Phase 3 follow-up) to apply all 5 E-fixes mechanically. Project terminology rule per `RQ_STATUS.md` Terminology table + `ARCHITECTURE.md` Decision-Log row 711 / footnote `[^dl9]`: `recipe` → `procedure` / `pipeline`; `register` (sociolinguistic) → `writing style`.

### Hunk 3 · `docs/RQ_STATUS.md:201` — E-1: `CAA recipe` → `CAA procedure`

```diff
@@ -198,7 +198,7 @@ Roadmap-expected outcome: a **composability matrix** with cells classified as AN

 | # | Step | Why | Status | Headline finding | Refs & deliverables |
 | --- | --- | --- | :---: | --- | --- |
-| 1 | Extract tone vectors on 3 dimensions (formality, politeness, sentiment) using Pavlick / Yelp / Stanford Politeness corpora | RQ3 needs tone vectors to compose with privacy vectors; CAA recipe identical to privacy extraction | ✅ | **Tone vectors extracted on 3 dimensions (formality / politeness / sentiment).** | ...
+| 1 | Extract tone vectors on 3 dimensions (formality, politeness, sentiment) using Pavlick / Yelp / Stanford Politeness corpora | RQ3 needs tone vectors to compose with privacy vectors; CAA procedure identical to privacy extraction | ✅ | **Tone vectors extracted on 3 dimensions (formality / politeness / sentiment).** | ...
```

### Hunk 4 · `docs/manuscript/methods.md:84` — E-2: `CAA mean-difference recipe` → `procedure`

```diff
@@ -81,7 +81,7 @@ We deliberately do not use the aggregate alternative $1 - \sum_i s_i / \sum_i v_

 ## Tone vectors for composability

-For the Privacy + Tone composability test, we extract tone vectors on three dimensions — politeness, formality, sentiment — using the same CAA mean-difference recipe. High-polarity and low-polarity sets replace the sensitive / anonymous roles:
+For the Privacy + Tone composability test, we extract tone vectors on three dimensions — politeness, formality, sentiment — using the same CAA mean-difference procedure. High-polarity and low-polarity sets replace the sensitive / anonymous roles:
 $$v^{(l)}_{\text{tone}} = \frac{1}{|H|}\sum_{x \in H} h^{(l)}(x) - \frac{1}{|L|}\sum_{x \in L} h^{(l)}(x)$$
```

### Hunk 5 · `docs/manuscript/limitations.md:29` — E-3: `register diversity` → `writing-style diversity`

```diff
@@ -26,7 +26,7 @@ The deployed Qwen3 α=4 names profile is fragile to writing-style shift: the mul

 Three converging signals identify the fragility on Qwen3 names. A context-length pilot classifies Qwen3 names as `H_B` (context not the main lever) while 1B + 8B names are `H_A` (context-driven). A names-rework replication finds that both `pronoun` and `multi_pronoun` anonymization methods produce drop=0.000 on Qwen3 — the gendered-pronoun confound fix is 1B-specific. The PII-specificity audit finds Qwen3 names L09 is STYLE-CONFOUNDED (drop 0.250 formal-style vs 0.000 casual-style); 1B is AMBIGUOUS, 8B is PII-SPECIFIC.

-The per-PII layer profile transfers across model scales and architectures with α scaling (1B/8B at α=2, Qwen3 at α=4), but the names hook on architecturally diverse models requires a domain-matched re-extraction when register diversity is non-trivial. We qualify the profile as "casual-style names" in §Methods. Style-aware names re-extraction is deferred to §Future Work.
+The per-PII layer profile transfers across model scales and architectures with α scaling (1B/8B at α=2, Qwen3 at α=4), but the names hook on architecturally diverse models requires a domain-matched re-extraction when writing-style diversity is non-trivial. We qualify the profile as "casual-style names" in §Methods. Style-aware names re-extraction is deferred to §Future Work.
```

### Hunk 6 · `docs/RESULTS.md:476` — E-4: H3 `### 6.4.4 Names register control` → `Names writing-style control`

```diff
@@ -473,7 +473,7 @@ Together these suggest **Qwen3 names is the structurally hardest cell** in the m

 Reports: [`results/{llama-3-2-1b,llama-3-1-8b,qwen-3-8b}/audit/pii_specificity_{names,phones}.md`](../results/).

-### 6.4.4 Names register control (closed; collapse retracted 2026-05-09)
+### 6.4.4 Names writing-style control (closed; collapse retracted 2026-05-09)

 Originally framed as a stress-test of the names-collapse headline by re-extracting v_names from a formal-style v0_minimal corpus and re-running joint-subspace orthogonalisation with bootstrap CIs (n=1000). The underlying collapse claim was retracted 2026-05-09 (drop_names = 0.833 [CI 0.688, 0.958] at n=80; not 0.000); the stress-test no longer has a headline to stress-test. See [§8 Open threads](#8-open-threads) for the original framework and decision tree.
```

### Hunk 7 · `docs/RESULTS.md:696` — E-5: H3 `### 8.1 Names register control` → `Names writing-style control`

```diff
@@ -693,7 +693,7 @@ Full architecture diagram + run logs: [results/analysis/hybrid_steer_experiment_

 > **Venue context:** Main-track committed per [`project_plan/main_track_plan.md`](../project_plan/main_track_plan.md). The phase IDs below (Phase 1.1, 2.1, etc.) refer to that plan. Each open item is scheduled rather than just listed — main-track-specific items (multi-LLM, comprehensive tests, vendor closure, human eval) appear here as named open threads alongside the previously-tracked items.

-### 8.1 Names register control (closed; collapse claim retracted)
+### 8.1 Names writing-style control (closed; collapse claim retracted)

 The "joint-subspace collapse" claim that this thread was intended to stress-test was **retracted on 2026-05-09** under a larger-n bootstrap re-run on 1B (n=80 OOD prompts, n_resamples=1000): drop_names = 0.833 [CI 0.688, 0.958]. The original "1.000 → 0.000" finding was a small-sample (n=20) lower-tail outcome and does not reproduce. Stress-testing the claim under formal-style v_names re-extraction is therefore moot — there is no collapse to stress-test on 1B. See §5 / §5.1 for the revised verdict.
```

**Pre-flight verification (done at apply-time)**:

- H3 renames in `RESULTS.md` (E-4 / E-5) do not break any TOC entries — the `RESULTS.md` TOC is H2-only.
- No cross-doc reference points to `#6-4-4-names-register-control` or `#8-1-names-register-control` (verified by grepping the full `links.csv` for `register-control` substrings; zero matches).
- TOC anchor fixes in `RQ_STATUS.md` resolve against verbatim H2 heading text — verified by re-running the slug algorithm on the current H2s post-fix.

---

## Per-file summary

| File | Hunks | Lines + | Lines − | Categories |
|---|---:|---:|---:|---|
| `docs/RESULTS.md` | 3 | 3 | 3 | URL fix · 2× E-fix |
| `docs/RQ_STATUS.md` | 2 | 8 | 8 | TOC anchors (7 in 1 hunk) · 1× E-fix |
| `docs/manuscript/limitations.md` | 1 | 1 | 1 | 1× E-fix |
| `docs/manuscript/methods.md` | 1 | 1 | 1 | 1× E-fix |
| **Total** | **7** | **13** | **13** | **4 categories** |

Stage state: `git add docs/` executed; **no commit made** per Phase 7 brief. The user controls when these go to history.
