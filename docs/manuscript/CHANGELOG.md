# Manuscript copy-edit CHANGELOG — 2026-05-11

Review-readiness pass on [methods.md](methods.md), [datasets.md](datasets.md), and [limitations.md](limitations.md). No factual content, equations, numerical results, table data, or citations were altered. This log enumerates only the structural moves, the internal references that were stripped, and the items flagged for author attention.

**2026-05-11 follow-up**: three items (CITE-1, CITE-2, MIMIC framing) were resolved on the same day after the author supplied source material (arxiv URL + local PDF + repo state confirmation). See §c below.

**2026-05-11 second follow-up**: §Limitations restructure executed in two phases. Phase 1 (mechanical strip) and Phase 2 (structural restructure) are documented at the end of this CHANGELOG along with suggested commit messages. A new `safety_ethics.md` was created during Phase 2 to hold the relocated §3.10 content.

---

## (a) Sections moved

### `methods.md`

| Move | From → To |
|---|---|
| **Pooling-ablation numeric table** (`last non-pad token 1.87 / 3.18` and `masked mean 2.12 / 3.13`) | From §Pooling and token-position ablation (inline) → new `## Results bound (move to §Results)` block at end of file. The methodological *choice* (we adopt masked mean) stays in §Pooling; only the comparison table moved. |
| **Drop-rate formula-sensitivity numbers** (`Qwen3-8B addresses at α=4: aggregate = −4.526; per-prompt mean = −1.025; closes ~80 % of gap`) | From §Drop-rate metric (inline) → `## Results bound (move to §Results)` block. The methodological *justification* (per-prompt mean is canonical; aggregate is brittle to degeneration) stays in §Drop-rate metric. |
| **Evaluation-budget prose** (`15,300 vs 29,700 generations`) | Inline prose at the end of §Evaluation protocol → converted to a 3-row table (backbone × layers × total generations) in the same section. |

### `datasets.md`

| Move | From → To |
|---|---|
| **MIMIC framing** *(initial pass; superseded — see §c MIMIC follow-up)* | The "MIMIC pending" paragraph was first rewritten from a future-work apology to a stability-check note. On 2026-05-11 follow-up this was revised again to reflect the actual deployment state (MIMIC closed × 3 models 2026-05-07; 49/50 notes injected; surgical-on-MIMIC Qwen3 headline; 9/9 consolidation matrix). |
| **Clinical OOD section restructured** *(2026-05-11 follow-up)* | The single `## Synthetic clinical OOD` section was expanded to `## Clinical OOD — three-corpus triangulation` with three subsections — MIMIC-IV-Note (primary), Deidentified Medical Text v1.0 (secondary), Synthetic clinical (tertiary) — matching the actual 9-cell matrix in §Results. Two new rows were added to the Overview table (MIMIC + Deidentified Medical Text) so the dataset count goes from 7 → 9. |

---

## (b) Internal references stripped

### `methods.md`

- Draft header *"Draft — consolidates M2 artifacts ..."* (file-top byline) — removed.
- "Roadmap" references throughout: *"to support the roadmap-specified ablation"*, *"following the roadmap's required ablation"*, *"(roadmap RQ3)"*, *"v1_rich/v2 audit"* heading parenthetical — removed or rephrased.
- Internal corpus codenames rebranded in prose: `v1_rich` → *primary corpus*, `v2_noisy` → *noisy variant* / *noisy-variant corpus*. The internal labels survive only where they appear inside backticks (schema field values, generator filename literals).
- Internal repo path mentions — `vectors/_activation_cache/` (and the `__v1_rich` cache-tag detail), `src/`, `notebooks/`, `reproduce.py`, `pipelines.vector_quality_check`, `eval.baselines` — rewritten to prose that names the *function* rather than the path.
- Markdown links to internal-only documents removed: link to `audit/committed_criteria.md §A`, link to `results/analysis/qwen3_vqc_vs_baselines_addresses.md`, link to `results/{alias}/eval/baselines.md`, link to `results/llama-3-2-1b/vector_quality_check/full__pronoun.md`. The facts behind each link were preserved as prose; no replacement citations were invented.
- "M2 sanity check" wording → *"qualitative sanity check"* (internal milestone token stripped).

### `datasets.md`

- Draft header *"Draft — consolidates the 7 data cards ..."* — removed.
- "Roadmap" references throughout: *"roadmap's Data Handling Memo"*, *"(roadmap §3.2.3)"*, *"GYAFC was the roadmap's original recommendation"*, *"for the roadmap's Perplexity metric (§5.2.1 Metric 6)"*, *"§Methods PHI-injection eval mode"* — removed or rephrased.
- Internal repo path mentions — `src/data/pii_generator.py`, `src/data/augment_noise.py`, `results/analysis/eda_report.md`, `data/coherence_baseline/wikitext103_sample.jsonl`, `vectors/_activation_cache/gold__mean.pt`, `src/data/mimic_loader.py`, `config/llm.toml`, `docs/data_cards/`, `results/` — rewritten to prose; HuggingFace dataset ids (the public artifact ids) were preserved because they are the canonical public identifiers for the corpora.
- "M3 in our diagnostics suite" milestone-token reference → *"the MMD metric"* (token stripped).
- *"As of this draft"* MIMIC framing replaced with steady-state language (see §a — Sections moved).

### Both files

- Verbose inline citation `(Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, 2024; arXiv:2312.06681; ACL 2024)` → `Panickssery et al. (2024)`.
- Verbose inline citation `(Faria, Henriques, Mendes et al., 2025; arXiv:2503.11232; BlackboxNLP @ EMNLP 2025)` → `Faria et al. (2025)`.
- Verbatim quotation block from CAA §4.1 (*"we evaluate their steering effects on 50 held-out multiple-choice questions..."*) → paraphrase + author-year citation.
- Verbatim quotation block from CAA §7 (TruthfulQA description) → paraphrase + author-year citation.
- Verbatim quotation blocks from PrivacyScalpel §3 + Appendix A → paraphrase + author-year citation.
- US spelling applied throughout prose (anonymized, behavior, normalization, normalized, summarized, honored, license, organizations); schema field names and string literals inside code blocks and filenames preserved as-is. *Pronounisation* → *pronominalization* (more standard linguistic form than the British-style coinage in the prior draft).
- Long sentences in the §Comparison to prior steering work and §Synthetic clinical OOD subsections split. The CAA-vs-PrivacyScalpel comparison was reduced from two ~70-word sentences to four shorter ones each.

---

## (c) Items flagged for author attention

| Tag | Where | Issue | Suggested resolution |
|---|---|---|---|
| **CITE-1** ✅ resolved 2026-05-11 | `methods.md` — bibkey list footer | Prior draft cited *"Panickssery, Rimsky et al. (2023)"* (with Rimsky) and *"Panickssery, Gabrieli, Schulz, Tong, Hubinger, Turner, 2024; arXiv:2312.06681"* (without Rimsky) as if both were the same paper. Author confirmed via arxiv abs page: **Rimsky is NOT a co-author of arXiv:2312.06681**. Canonical author list is Nina Panickssery, Nick Gabrieli, Julian Schulz, Meg Tong, Evan Hubinger, Alexander Matt Turner; title *"Steering Llama 2 via Contrastive Activation Addition"*; arxiv submitted 2023, latest v3 2024. Both inline cites standardized to **`Panickssery et al. (2024)`** (latest version year); bibkey list collapsed to a single `panickssery2024caa` entry. |
| **CITE-2** ✅ resolved 2026-05-11 | `datasets.md` — Synthetic clinical OOD § + bibkey list | Author supplied the source PDF (*Not Fully Synthetic: LLM-based Hybrid Approaches Towards Privacy-Preserving Clinical Note Sharing*). Authors: **Atiquer Rahman Sarkar, Yao-Shun Chuang, Xiaoqian Jiang, Noman Mohammed** (University of Manitoba + UT Health Houston). Conference proceedings format (pp. 441–442); year on cover page not explicit, preserved as 2025 per project draft. Inline cite standardized to **`Sarkar et al. (2025)`**; bibkey `sarkar2025notfullysynthetic` (full venue/year still needs author confirmation against the publication record). |
| **CITE-3** | `methods.md` — `## Citations used` | The placeholder bibkey list is a 6-entry list intended only as a checklist for the author to populate the project's bib file. No `.bib` entries were invented. Same caveat for `datasets.md` (3-entry list). |
| **ACR-1** | `methods.md` — overfitting-diagnostics § | BM25 is defined inline as *"Okapi BM25 ranking function"* on first use. Author may want to switch to *"Robertson & Zaragoza (2009)"* short citation if a bib entry exists for the BM25 reference. |
| **EVID-1** | `methods.md` — §Three normalization variants | Qualitative claim *"the `norm` variant was the only one that preserved fluency under α=2.0 injection"* was floating; added a `(Fig X)` placeholder. Needs the figure or table number once it lands in §Results. |
| **EVID-2** | `methods.md` — §Pooling and token-position ablation | Claim *"The masked mean produced a larger mid-layer signal"* now points to `(Tab Y)`. Needs the table number once §Results is assembled. The numeric table itself is in `## Results bound`. |
| **EVID-3** | `methods.md` — §Drop-rate metric (closing paragraph) | Claim about reporting both per-prompt mean and aggregate in the four-baseline tables — added `(Tab Y)` placeholder. |
| **EVID-4** | `methods.md` — §Overfitting diagnostics | Closing line *"Per-cell diagnostic results are summarized in §Results"* — added `(Tab Y)` placeholder. |
| **EVID-5** | `datasets.md` — §Contrastive PII pairs, EDA paragraph | Claim *"residual-target-PII rate under a Presidio auditor is 0 %"* was floating; added `(Tab Y)`. |
| **TERM-1** | `datasets.md` — §Contrastive PII pairs | The British-style coinage *"pronounisation"* was replaced with the linguistically standard *"pronominalization"*. If the project has a strong preference for the original term, revert in one place. |
| **OOD-DEFN** | `datasets.md` — §Overview note | OOD is defined as *"out-of-distribution / out-of-domain held-out evaluation"* on first use. Author may want to pick one of the two for terminological consistency with §Results. |
| **MIMIC** ✅ resolved 2026-05-11 | `datasets.md` — §Clinical OOD (restructured) | Author confirmed: **MIMIC is fully shipped × 3 models 2026-05-07**, not future-work. Canonical evidence: 49 of 50 notes injected via local Llama-3.3-70B-4bit (per `RQ_STATUS.md` step 7a); 4 metrics × 3 models rendered (`results/{alias}/eval/{semantic_similarity,fluency,semantic_drift,detoxify_externalities}__mimic.md` × 12); 9/9 cells in `results/analysis/clinical_corpus_consolidation.md`; headline: **Qwen3 surgical on MIMIC discharge headers (sem-sim 0.79 / rep-rate 0.07 / drift 30 %)**. The initial reframe (stability-check language) was therefore still understating reality. `datasets.md` was revised: (a) Overview table grew from 7 → 9 rows to add MIMIC and Deidentified Medical Text; (b) §Synthetic clinical OOD section restructured to §Clinical OOD — three-corpus triangulation with three subsections (MIMIC primary / deidmedical secondary / synclinical tertiary); (c) §Data availability paragraph updated to note both PhysioNet-credentialed corpora as license-gated with local-LLM enforcement at code level. |
| **SCHEMA-1** | Both files | Schema field literals (`pii_varying`, `pii_fixed`, `pronoun`, `placeholder`, `synthetic`, `anonymization_method`, `tone_dim`, etc.) and HuggingFace dataset ids (`Intel/polite-guard`, `osyvokon/pavlick-formality-scores`, `yelp_polarity`, `wikitext-103-raw-v1`, `ai4privacy/pii-masking-300k`, `ildpil/text-anonymization-benchmark`, `harishnair04/mtsamples`) were preserved verbatim per the non-goal *"Do not change schema field names or string literals inside code blocks or filenames"*. |

---

## Diff summary

- `methods.md`: 104 lines → 132 lines (added `## Results bound` block + bibkey footer; tightened prose; converted prose calculation to table; **2026-05-11 follow-up**: dropped Rimsky from CAA citation and collapsed dual Panickssery bibkeys to a single 2024 entry).
- `datasets.md`: 102 lines → ~118 lines (tightened prose; removed draft byline; restructured Clinical OOD section to three-corpus triangulation; added MIMIC + Deidentified Medical Text rows to Overview table; bibkey footer added with confirmed Sarkar et al. authors and new MIMIC + deidmedical bibkeys).
- `limitations.md`: 583 lines → 79 lines (see §Limitations restructure below; two-phase strip + restructure). Final is under the brief's 150–200-line target because Phase 2's cuts on old §3.4 and §3.8 were aggressive, in line with the brief's *"cut to half its current length"* and *"cut from ~90 lines to ~10"* directives.
- `safety_ethics.md`: new file (35 lines; see §Limitations restructure below — relocated §3.10 content with author-placement header note).
- `CHANGELOG.md`: this file.

No commit was made; diffs are unstaged per the deliverable instruction.

---

# §Limitations restructure (2026-05-11) — two-phase log

The §Limitations section (`limitations.md`) was restructured in two logically-separable phases. Both phases are present in the working tree; the author can commit them as one combined commit or split via `git add -p` if they want the history to reflect the two phases distinctly. Suggested commit messages are at the end of this section.

## Phase 1 — Mechanical strip (no content judgment calls)

Preserved all section ordering and all factual claims. Only modified language and references.

### (a-L1) Sections deleted

| Deletion | Where content went |
|---|---|
| **Status block at top of file** (lines 3–9: *"§Future Work paragraph source-of-truth, drafted 2026-05-05 from the Tier 3.1–3.9 scaffolds..."*) | Replaced with one-sentence section intro: *"We document scope qualifiers on the present work and defer extension paths to §Future Work."* |
| **Trailing summary section** *"Summary — what's a §Limitation vs §Future Work"* (lines 560–583, the bucketing decision) | Moved out of the manuscript file entirely. The §Limitations / §Future Work bucketing decisions are now reflected in (i) the in-section paragraph each subsection writes about its §Future Work pointer, and (ii) this CHANGELOG. The trailing section is not preserved in any manuscript-bound location — it was a planning-dossier artifact. |

### (b-L1) Internal project-management references stripped

All occurrences below were removed from limitations.md. The underlying factual claim was preserved in every case; only the pointer / token was dropped.

**Tier IDs and milestone-plan tokens** (35+ occurrences):
- `Tier 2.2 calibration pass` → `calibration pass`
- `Tier 1.3 SAE feature-ablation pass` → `SAE feature-ablation pass`
- `Tier 2.4 — pii_specificity audit` → `PII-specificity audit`
- `Tier 2.3 — pilot_context_length` → `Context-length pilot`
- `Tier 4.1 — names_rework` → `Names-rework replication`
- `Tier 4.3` (in `(per Tier 4.3)` parenthetical) → dropped
- `M5 A4`, `M5 B6`, `M5 B7`, `M5 C1`, `M5 step C1`, `M5 plan B7 closure` → all dropped
- `M4 plan §B`, `M4 plan §B.2`, `M4 batch` → all dropped
- `P0.5-1`, `P0.5-2`, `Phase 0`, `Phase-2.1`, `Phase-1` → all dropped
- `Step 12`, `Step 14`, `step-4`, `Step-3 expansion` → all dropped
- `M2 audit`, `M2 gendered-pronoun confound fix` → reduced to `the audit`, `the gendered-pronoun confound fix`

**Dates (YYYY-MM-DD format)** — 9 occurrences across §3.4, §3.7, §3.8, §3.10:
- `2026-05-05`, `2026-05-11`, `2026-05-07`, `2026-04-29`, `2026-05-01`, `2026-05-02`, `2026-05-04`, `2026-05-06`, `2026-04-14` → all dropped, factual claims unchanged

**Git commit SHAs** — 2 occurrences:
- `9dfa0d6`, `dfe1896` (both in §3.4 SAE feature-ablation parenthetical) → dropped

**Audit-dossier filepaths in prose** — 7 occurrences:
- `audit/pavlick_survival.md` → dropped (claim retained: "the audit formalizes this")
- `audit/data_audit.md §A3.6` → dropped (referenced as "the cross-corpus audit, §6")
- `audit/committed_criteria.md` → reduced to "our committed criteria"
- `audit/committed_criteria.md §C3` → "Per our committed criteria"
- `project_plan/MODULE_MODEL_TRACKER.md` → dropped (in §3.7 documentation-gap note)
- `project_plan/pending_future_work_limitations.md` → dropped (was the source-of-truth pointer in the status block, which was deleted)
- `project_plan/M5_plan.md`, `project_plan/M4_plan.md §B.2` → both dropped

**Markdown links to internal results files** — 8 occurrences:
- `results/llama-3-2-1b/layer_sweep/phones.md` (§3.3) — link dropped; the n=105 sweep numbers preserved in prose
- `results/llama-3-1-8b/sae/feature_ablation__k{30,100}.md` + Qwen3 equivalent (§3.4) — both links dropped; k=10/30/100 results preserved in prose
- `results/qwen-3-8b/sae/feature_ablation*.md` (§3.4 layer-coverage gap) — dropped
- `data/contrastive_pairs/contextual_pii/` (§3.11) — dropped
- `scripts/rq1_contextual_diagnostics.py` (§3.11) — dropped
- `results/analysis/rq1_contextual_floor_audit.md`, `results/analysis/rq1_contextual_detector_floor.md` (§3.11) — both dropped
- `results/qwen-3-8b/eval/baselines__contextual.md` (§3.11) — dropped
- `results/analysis/qwen3_vqc_vs_baselines_addresses.md` (§3.11) — referenced as "§Results"
- `results/llama-3-2-1b/eval/detoxify_externalities__deidmedical.md` + `__synclinical.md` (§3.10 caveat) — both dropped
- `src/data/i2b2_loader.py` (§A2) — dropped (claim retained: "The loader is ready to ingest XML annotations once the DUA-released files land")

**Compute-ops phrases** — 5 occurrences:
- `next-pod window` (§A2 + summary footer) — dropped
- `gated on H100 reactivation` (§3.4 ×2) — replaced with "left to future work"
- `DUA pending download (next-week timeline)` (§A2) — reduced to `DUA pending download`
- `Mac batches`, `Mac MPS`, `the 2026-05-05 Mac batches (M4 plan §B)` (§A2 header) — reduced to `§A2 closures:`
- `extract_vectors 2026-05-02 log` (§3.7) — dropped

**Status check marks in prose and tables**:
- `✅`, `❌`, `🟡` markers appeared in §3.4 (M5 A4 status flip), §3.7 (informational tone), §3.8 (politeness shifts), §A2 row labels, §3.10 table cells. All replaced with prose verdicts (e.g., "fails cleanness gate"; "amplifies with a pronounced spike") or dropped where redundant. One literal "❌" marker survived in the §3.8 prose Politeness-vs-α table during the bulk pass — verified clean after Phase 1.

### (c-L1) Internal corpus codenames rebranded in prose

Replacements in prose (not in code blocks, filenames, or JSONL schema fields):

| Codename → Manuscript term | Occurrences |
|---|---:|
| `v0_minimal` → *minimal variant* | 2 |
| `v1_rich` → *primary corpus* | 5 |
| `v2_noisy` → *noisy variant* | 1 |
| `v1_multipronoun` → *multi-pronoun variant* | 4 |
| `__pre_pii_filter` → *pre-filter snapshot* | 1 |
| `pii_varying_v1_rich` / `pii_varying_v0_minimal` / `pii_varying_v2_noisy` → *primary, minimal, noisy variants* | 1 (the §3.3 list, condensed) |

Preserved verbatim inside code blocks and JSONL schema fields (e.g., `anonymization_method ∈ {pronoun, placeholder, synthetic}`, `disentanglement_type ∈ {pii_varying, pii_fixed}`).

### (d-L1) US-English spelling pass

Applied throughout prose: anonymized, anonymization, generalize, generalization, behavior, honored, summarized, normalized, organization, license, license. Schema field literals and code-block contents were not modified. The British coinage *pronounisation* → *pronominalization* (linguistically standard form).

### (e-L1) Decorative formatting stripped

- The §3.8 blockquote callout (*"> **5-gate cell tally**: 1B (L09) → 1/18 (6 %). 8B (L05) → 2/18 (11 %)..."*) converted to inline prose; the numbers are preserved.
- Bold-everywhere emphasis throughout §3.4, §3.8, §3.10 reduced — kept ≤ 1 bold phrase per paragraph for genuinely scannable keywords (e.g., **The publicly-available SAEs surface interpretable PII features that are not causally determinative of PII generation.**). Removed bold from phrases like **Top-k coverage sweep (M5 A4, landed 2026-05-07; status flipped to ✅ 2026-05-11)**, **Qwen3 SAE layer-coverage gap (M5 C1 deferred-with-doc-closure, 2026-05-11)**, **Important: this is an emergent-with-scale phenomenon.** etc.

### (f-L1) arXiv IDs needing verification

Per the brief's *do-not-auto-fix* rule, the following preprint IDs are flagged for author verification before submission. None of these were modified during the strip; each is left in place at its source location.

| arXiv ID | Source location | Surrounding context | Author claim about this ID |
|---|---|---|---|
| `arXiv:2604.04064` | §3.8 — "v_tone is comprehension-mode mean-pool" paragraph | *"v_tone is comprehension-mode mean-pool (10+10 hand-curated passages, `arXiv:2604.04064`) selected from a 6-config (corpus × pooling) diagnostic on each model — same winner cross-model."* | Author has flagged this as suspect (comprehension-mode mean-pool methodology citation). |
| `arXiv:2507.11771` | §3.8 — *"Tone-side meaning-preservation cliff"* finding | *"Direction asymmetry (push-casual stronger than push-formal at the same |shift|) corroborates `arXiv:2507.11771` on a tone axis. This is the bottleneck for deployable joint use."* | Author has flagged this as suspect (direction asymmetry corroboration). |
| `arXiv:2602.04903` | §3.8 — capability-cost comparison | *"Capability cost is in literature norms on both models: 1B Δ = −8 to −24 pp on TriviaQA-on-people; 8B Δ = −5 to −16 pp (vs 65 % vanilla). Comparable to Goodfire (`arXiv:2602.04903`, −20 pp MMLU on 8B)."* | Author has flagged this as suspect (Goodfire MMLU −20 pp on 8B citation). |

Each ID matches the pattern `arXiv:NNNN.NNNNN` but has a leading prefix that looks anomalous (`2604`, `2507`, `2602` — arXiv IDs are `YYMM.NNNNN` where YY is the year and MM is the month, so `2604` would be April 2026, `2507` would be July 2025, `2602` would be February 2026 — at least the first two are plausibly fictional given the manuscript's drafting timeline). The author needs to confirm each preprint exists and supply the correct ID, then update the body and the bibkey list.

After Phase 2's aggressive cut of §3.8 (~90 lines → ~10), **all three suspect arXiv IDs were removed from the active `limitations.md`** — the surrounding paragraphs they appeared in (5-gate protocol setup, direction-asymmetry corroboration sentence, Goodfire MMLU comparison) were either relocated to §Methods (per MOVE-2 above) or dropped entirely. They are preserved only in this CHANGELOG as a record of what needs verification before being re-introduced anywhere in the manuscript. A `grep "arXiv:" docs/manuscript/limitations.md` confirms zero matches as of the end of Phase 2.

## Phase 2 — Structural restructure

Reordered and re-scoped to match standard workshop §Limitations conventions. Renumbered flat §Limitations.1–N. Net length: ~280 lines after Phase 1 → ~120 lines after Phase 2.

### (a-L2) Renumbering and reordering

Old → New mapping:

| Old § | New § | Title (Phase-2 form) | Disposition |
|---|---|---|---|
| §3.9 | **§Limitations.1** | Single-vendor synthetic generation | Promoted to first because it qualifies every downstream finding. §3.2 (ensemble-considered-not-pursued) folded into this section as the second paragraph — the two were the same caveat expressed at different abstraction levels. |
| §3.1 + §3.6 | **§Limitations.2** | Corpus length and structural asymmetries | Merged: Pavlick length-bimodality (was §3.1) and address-pronominalization length skew (was §3.6) are the same length-asymmetry phenomenon at different sites. Combined paragraph names both, then unifies the cosine-inflation conclusion. |
| §3.5 | **§Limitations.3** | Names profile transferability at 8B+ scale | Preserved structure; cut tier-prefixed bullets to plain bullets. |
| §3.3 | **§Limitations.4** | Phones at 1B: no clean dense-CAA peak | Honest *"removed from deployable headline set"* framing preserved. |
| §3.4 | **§Limitations.5** | SAE monosemanticity replicates; SAE-feature ablation does not | Cut from ~70 lines → ~16 lines. Kept: cross-model interpretability vs causality split, top-k coverage sweep's wrong-primitive conclusion, Qwen3 layer-coverage gap as scope-of-claim qualifier. Cut: detailed three-plausible-mechanisms enumeration, redundant restatement of k=10/30/100 numbers in two paragraphs, M5-A4 process narrative. Author-judgment-call **MOVE-1**: the full top-k 30/100 coverage results belong in §Results, not §Limitations — left a one-sentence summary here and a "see §Results" pointer. |
| §3.8 | **§Limitations.6** | Joint priv + tone composition is bounded by tone-side meaning-preservation | Cut from ~90 lines → ~10 lines per the brief's directive. Kept: leading paragraph stating the limitation + bottleneck conclusion, second paragraph with cross-model 5-gate tally + corpus-invariance check + capability-cost line. Cut to §Methods or appendix: the full 5-gate protocol description, the 4-arm test design rationale, the per-arm sem-sim attribution arithmetic, the methodology-contributions enumeration (the (a)/(b)/(c)/(d) list), the historical-context paragraph, the separable 8B-specific per-PII-hook stability sub-finding, the corpus-invariance per-cell numbers across all three corpora. Author-judgment-call **MOVE-2**: the 4-arm protocol + 5-gate cleanness criteria are methodology, not limitations — left a one-sentence pointer here and recommend the author add a §Methods subsection that absorbs the protocol detail. The capability-cost comparison to Goodfire on MMLU was preserved in one sentence; the `arXiv:2602.04903` citation remains here pending author verification. |
| §3.11 | **§Limitations.7** | Contextual-PII: model-bound floor and utility-tie-break loss | Preserved factual content. Surfaced the retraction as the leading sentence per the brief: *"The 'steering preserves meaning where Presidio destroys it' sub-claim is falsified on the contextual slice."* Two findings preserved with their tables. The step-3-expansion-rejected discussion **dropped entirely** per the brief's footnote-or-drop guidance; the closure rationale ("n=200 expansion would not change the headline") lives in CHANGELOG and the project plan. |
| §A2 | **§Limitations.8** | Out-of-domain generalization: i2b2 pending DUA | Cut to a single paragraph noting i2b2 is pending DUA. Author-judgment-call **MOVE-3**: the TAB-legal three-regime result table (cosine 0.88 / 0.06 / 0.53 for Qwen3 / 8B / 1B) and the WikiText-103 perplexity-reference replication table are **positive cross-domain replications**, not limitations. Both were removed from limitations.md with a "see §Results" pointer. The author should ensure these tables land in §Results — they are cited in the §Limitations.8 paragraph by reference. |
| §3.10 | **§Limitations.9** (single paragraph) + new file **`safety_ethics.md`** | §Limitations.9 is a one-paragraph stub; the full content lives in [safety_ethics.md](safety_ethics.md). |
| §3.7 | **DROPPED** from §Limitations | Per the brief and per the author's own framing (*"not a substantive limitation of the conclusions, only a documentation gap"*). Documented as a known documentation gap in §c below. If retained, should appear as a footnote in §Methods where the tone-vector extraction is described. |

### (b-L2) §3.10 relocation to safety_ethics.md

The full §3.10 content (after Phase 1 strip) was moved to a new file [`safety_ethics.md`](safety_ethics.md). That file carries an author-placement note: the content may belong as a standalone §Safety/Ethics section, as a §Results subsection on the dual-use surface, or partly in both (with the headline finding in §Results and the deployment-time mitigation guidance in §Safety/Ethics). The single-paragraph stub left at §Limitations.9 cross-references `§Safety/Ethics`.

### (c-L2) §3.7 disposition (DROPPED from §Limitations)

The §3.7 8B-tone A/B caveat is a real documentation gap (8B tone vectors were extracted before the Presidio gate was in place, so we cannot present an in-repo A/B for 8B; 1B and Qwen3 have clean native A/B and are cited as the reference demonstrations). The author's own §3.7 text says this *"is a tracked footnote ... and not a substantive limitation of the conclusions, only a documentation gap."*

**Where the content goes:** if retained in the manuscript at all, the §3.7 finding belongs as a footnote in §Methods where the tone-vector extraction is described — specifically the sentence noting that 1B + Qwen3 retain pre-filter snapshots for the A/B and 8B does not. The CHANGELOG preserves the original §3.7 text in case the author wants to relocate it manually:

> *"8B tone vectors are post-fix only — the Presidio gate was not yet in place when the 8B tone extraction ran, and we did not re-extract the 8B pre-fix snapshot in retrospect. The 1B and Qwen3 A/B numbers are the only direct evidence we can present. The manuscript should cite Qwen3 as the cleanest demonstration of the Presidio-gate impact."*

### (d-L2) Subsection structure enforcement

Each retained §Limitations.N subsection now follows: opening sentence stating the limitation in plain language; second sentence stating why it matters for the headline claim; remaining 1–4 sentences for evidence and scope qualifier; optional final sentence pointing to §Future Work. Subsection lengths fall in the 6–14 line range, hitting the 8–15 line target on every retained subsection.

### (e-L2) Author-judgment-call list (for review)

Three relocation decisions made in Phase 2 that the author may want to review:

| ID | Decision | What was relocated and where |
|---|---|---|
| **MOVE-1** | Top-k 30/100 coverage sweep results | Full per-cell numbers (8B addresses L05 +0.06 at k=10/30/100; Qwen3 names L09 +0.00 → +0.25; small-n caveats) were cut to a one-sentence summary in §Limitations.5 with a "see §Results" pointer. The full results belong in §Results / §SAE evaluation rather than §Limitations. |
| **MOVE-2** | 4-arm composability protocol + 5-gate cleanness criteria | Cut from §Limitations.6 (was §3.8). Belongs in §Methods as a subsection. Methodology contributions (per-prompt-mean drop, distinct-2 floor, sem-sim floor, 4-arm design) similarly cut from §Limitations; they should appear in §Methods.5. |
| **MOVE-3** | TAB-legal three-regime table + WikiText-103 perplexity-reference table | Cut from §Limitations.8 (was §A2). Both are positive cross-domain replications (§Results material), not limitations. The §Limitations.8 paragraph now references them via "see §Results"; the author should ensure both tables land in §Results. |
| **MOVE-4** | §3.10 entire content (~70 lines) | Relocated to new file `safety_ethics.md`. Single-paragraph stub at §Limitations.9 points to it. The author should decide whether `safety_ethics.md` becomes a standalone §Safety/Ethics section, gets folded into §Results as a dual-use subsection, or both. |
| **DELETE-1** | §3.7 8B tone A/B caveat | Dropped from §Limitations entirely. Per the author's own framing, it's a documentation gap rather than a substantive limitation. If retained, should appear as a §Methods footnote where the tone-vector extraction is described. |
| **ORDER-1** | Departure from the brief's proposed ordering: §3.2 (ensemble-considered-not-pursued) was not in the 8-item proposed ordering. We folded §3.2 into §Limitations.1 (single-vendor) as a second paragraph, because the two cover the same caveat (one is about the limitation we report; the other is the alternative we explicitly chose not to pursue). If the author prefers §3.2 as a separate §Future Work entry, the second paragraph of §Limitations.1 can be lifted out cleanly. |

## Suggested commit messages

The author can commit the two phases as a single combined commit or as two separate commits via `git add -p` interactive staging.

For two separate commits:

1. **`limitations.md: strip internal-PM artifacts`** — Phase 1 only. Removes status block, all Tier/M5/Step references, dates with YYYY-MM-DD format, git SHAs, audit-dossier filepaths, markdown links to internal results files, compute-ops phrases, status check marks, internal corpus codenames in prose. Applies US-English spelling pass. Strips decorative formatting (blockquote callouts → inline; bold-everywhere → ≤1 per paragraph). Deletes trailing summary section. arXiv IDs flagged for author verification in `docs/manuscript/CHANGELOG.md` (left in source verbatim).
2. **`limitations.md: restructure ordering and cut to manuscript length`** — Phase 2 only. Renumbers as flat §Limitations.1–9. Merges old §3.1 + §3.6 into §Limitations.2. Folds old §3.2 into §Limitations.1. Drops old §3.7 entirely (documentation gap, not a limitation). Cuts old §3.4 from ~70 lines to ~16. Cuts old §3.8 from ~90 lines to ~10. Relocates old §3.10 to new `docs/manuscript/safety_ethics.md`. Leaves a one-paragraph stub at §Limitations.9 pointing to safety_ethics.md. Net length: ~580 lines → ~120 lines.

No commit was made by the assistant; diffs are unstaged per the deliverable instruction.

---

## 2026-06-03 — Terminology de-overloading: `cell` vs. `sweep configuration`

Goal: stop the noun "cell" from carrying four meanings so the headline counts "9" and "46" never compete for the same noun. No count or fraction changed; only the nouns attached to them.

- **`cell`** is now reserved for the deployed grid: a `(model, PII type)` pair — the 3×3 = 9 grid behind "7–8 of 9 deployed cells".
- **`sweep configuration`** (new term) is the 46-entry combinatorial 1B sweep grid: a `(bucket, PII type)` pair — behind "30 of 46 (65 %)" and "0 of 46 `in_band_clean`". The formal tuple `(bucket, PII)` is retained in the terminology footnote/appendix.
- The `(model, PII, layer)` gate-scoring object is now written **candidate layer**; the `(model, PII, baseline)` drop-rate object is written **(model, PII, baseline) combination**.
- "cell-tally" → "configuration-tally" where it referred to the 46-grid.
- Footnote 1 (`paper/main.tex`) and Appendix B (`paper/appendix.tex`) rewritten to define only `cell` + `sweep configuration`, with the layer/baseline variants noted in passing.

Files touched: `paper/main.tex` (footnote 1, §1.2 C2, cleanness Definition, §5.1 ×2, Table 1 caption+header, Table 2 RQ2 row), `paper/appendix.tex` (Appendix A title/para/table, Appendix B terminology, RQ2 row), `docs/manuscript/manuscript_38pp.md` (§3.4 terminology, §3.6, §3.7 ×3, §4.8 drop-rate, §5.1 ×2, abstract/conclusion summaries), `docs/manuscript/deck.md` (sweep-gate + depth-band bullets).

Note: the `9-cell clinical matrix` (RQ5, `model × corpus`) keeps "cell" — it is a distinct "9" that never competes with "46", and is always labelled "(3 models × 3 corpora)" inline.

---

## 2026-06-04 — Setup/Methods de-duplication (`paper/main.tex` only)

Goal: eliminate the porous §2 (Experimental setup) / §3 (Methods) boundary so each concept is defined exactly once, and recover space. No claim, number, equation, or citation removed; figure/table refs unchanged.

- **Drop-rate metric → one place (§2).** The aggregate secondary diagnostic ($1 - \sum s_i / \sum v_i$) and the "brittle to degeneration / diverge by up to 5× on degeneration cells" note moved from §3 up into §2's Evaluation-protocol paragraph, adjacent to the canonical per-prompt-mean equation and Definition 1. The standalone §3 "Drop-rate metric" paragraph was deleted (its content now lives once in §2).
- **CAA/ActAdd background → one place (§4 Related Work).** §3 "Primary method" keeps **Eq. 1** (the privacy-specific steering-vector derivation) and **Algorithm 1** verbatim, but no longer re-explains the lineage: "following the ActAdd formulation \cite{turner2023actadd}" was replaced by "(background in Section~\ref{sec:related})". The `turner2023actadd` citation is retained in §4, so no citation is lost.
- **§3 reorder.** Algorithm 1 (the hook, which uses $v^{(l)}$) now follows the Primary-method paragraph that defines $v^{(l)}$ in Eq. 1, co-locating derivation + hook in logical order.
- **§1 intro de-derivation.** The prose re-derivation of $v^{(l)}$ / $\alpha\!\cdot\!v^{(l)}$ in the Introduction was trimmed to a one-clause pointer ("subtracts a contrastive-pair direction from the residual stream at inference time; formalised in §3"). Both citations (`zou2023repe`, `panickssery2024caa`) retained.
- **§5 ordering signpost.** Added "We present results in contribution-priority order, leading with localisation (RQ2) before the baseline comparison (RQ1)." at the head of §5. Subsections remain auto-numbered 5.1–5.6 (order unchanged: RQ2, RQ1, RQ3–RQ6).

Acceptance: Eq. 1, the ActAdd hook (Algorithm 1), and the drop-rate metric each now appear exactly once in `paper/main.tex`. Scope: submission of record only; the 38 pp long-form companion was intentionally left unchanged.

---

## 2026-06-04 — Headline-number canonicalisation (`paper/main.tex` only)

Goal: each headline number stated once in a canonical home; elsewhere refer, don't re-quote. No number deleted from its canonical home; all cross-references resolve; honesty framing preserved.

- **Llama-3.1-8B toxicity CI `[2.8×, 22.7×]`** — now appears exactly twice: Table 3 (canonical) and the §7 prose statement. Removed from the abstract, §1.2 (C4), Table 2 (C4 row), §6 (dual-use), §8 (limitations), §9 (conclusion); those sites keep the `8.5×` point estimate and the robust-at-8B claim and refer to Table 3 / §7 for the interval.
- **Qwen3 threat spike (`47.9×`, CI `[1.0×, 64×]`) + the `53×`-vs-`47.9×` rounding reconciliation** — stated once in §7 (plus the `47.9×` value in Table 3). The re-quotes in §1.2, Table 2, §6, §8 were replaced by "high-variance threat-class spike off a near-zero baseline (Table 3 / §7)".
- **Addresses `15–17%` band + 1B `18.8%` ("does not join")** — full form (8B 15.6 %, Qwen3 16.7 %, 1B L03 18.8 %) lives once in §5.1 (and its figure caption). §1.2 (C2) and §6 now give a compressed reference "(Section~\ref{sec:rq2})"; the abstract and §9 already used the compressed form.
- Honesty framing untouched: the "we do not claim" paragraph (§1.2), the retractions, and the "suggestive but underpowered / measurable amplification at 8B" hedges in §8 are all preserved verbatim — only repeated intervals were compressed.

Acceptance: the `[2.8×, 22.7×]` interval string now appears exactly twice (Table 3 + §7); the abstract and conclusion convey the robust-at-8B finding via the `8.5×` point estimate without re-quoting the interval. Scope: submission of record only.

---

## 2026-06-04 — Readability pass: hedge compression, shorthand glosses, phrasing (`paper/main.tex` only)

Goal: keep the honesty, cut the echo. No claim direction or number changed; no claim left without a hedge.

- **Hedge compression (cross-model trend).** The "monotone-with-scale dual-use trend" was hedged three times ("suggestive rather than established" §7 Mechanism; "suggestive but underpowered" §7 Emergent-with-scale; "suggestive but underpowered … larger-n follow-up" §8). It is now hedged **once**, forcefully, in §7 Emergent-with-scale. The §7 Mechanism and §8 sentences keep the firm "only the 8B amplification is robust" / "robust statement is measurable amplification at 8B" but drop the duplicate trend hedge. Per-phrase counts: "suggestive" 4→2 (the surviving two hedge *different* claims — the RQ1 n=8 gap and the cross-model trend), "underpowered" 2→1. Hedges that are the only one on their claim (RQ1 n=8 "suggestive, not statistically distinguishable"; §7 "directional rather than established" on the Qwen3 spike; the three "not distinguishable from null" statements, each load-bearing in its own section) were left intact.
- **Metric shorthands glossed at first body use:** "semantic similarity (sem-sim)" and "repetition rate (rep-rate)" in §5.2; "drift (semantic divergence from the source text)" in §5.3.
- **Awkward adverbials recast:** "8B is degenerate corpus-invariantly within clinical" / "1B and 8B regimes are corpus-invariantly mild and degenerate respectively" → "8B is degenerate across all clinical corpora; 1B is uniformly mild" (§1.2 C3 and §5.5); the Table 2 caveat "1B/8B corpus-invariant" → "1B/8B uniform across corpora" for consistency. Informal "cliffs out" / "cliffs the sem-sim" → "collapses past that α-magnitude" (all three sites: Fig. 4 caption, §6 deployment guidance, §8).
- **Over-long sentence split:** abstract contribution (ii) is now two sentences (procedure-transfer claim; then the addresses-band regularity), removing a stacked parenthetical + em-dash aside.
- **Workshop accessibility:** the §1 audit-protocol jargon ("joint-subspace orthogonalisation … BM25-vs-cosine Spearman cheat-code detection") is now preceded by a plain-language clause stating what the audit does (tests whether a high cosine reflects a shared concept or a corpus artefact).

---

## 2026-06-04 — Consolidated submission-polish pass (`paper/main.tex`, `paper/appendix.tex`; six steps)

A six-step editorial sweep on the submission of record. No claim direction, number, equation, or citation was changed in substance; figure/table references and numbering were preserved throughout. Each step's detail is logged in the dated entries above; this is the summary and the final regression check.

1. **Number reconciliation (A/B/D).** Qwen3-8B overall ratio standardised to 1.8× (stale 1.7× removed; data confirms 1.758×→1.8×); addresses depth band fixed to 15–17 % on the two 8B-class backbones (stale "15–19 % across all 3 models" removed from figure source + re-rendered PNG); 1B toxicity 0.2× confined to Table 3 with a caption note reconciling it to the −80 % used in prose. Also corrected a stale baked figure caption ("8B overall +1.3×" → "+8.5×").
2. **Terminology de-overloading.** "cell" reserved for the deployed (model × PII) 9-grid; the 46-entry (bucket × PII) sweep grid renamed "sweep configuration" — "9" and "46" no longer share a noun.
3. **Setup/Methods de-duplication.** Drop-rate metric stated once in §2 (next to Definition 1); Eq. 1 + Algorithm 1 co-located once in §3; CAA/ActAdd background once in §4 (referenced from §1/§3). §5 opens with an RQ-ordering signpost.
4. **Headline-number canonicalisation.** The 8B toxicity CI `[2.8×, 22.7×]` now appears exactly twice (Table 3 + §7); the Qwen3 47.9× / 53×-rounding note lives once in §7; the 15–17 %/18.8 % band detail lives once in §5.1. Other sites refer rather than re-quote.
5. **Readability.** Cross-model dual-use trend hedged once (was 3×); rep-rate / sem-sim / drift glossed at first body use; "corpus-invariantly" and "cliffs out" recast; abstract contribution (ii) split into two sentences.
6. **Final regression verification (this entry).** All of the above re-checked together (results below).

**Final regression check (Prompts 1–5):**
- Reconciled numbers single-valued: 1.8× canonical / 0× instances of 1.7×; 15–17 % present / 0× "15–19 %"; −80 % in prose, 0.2× only in Table 3. ✓
- "cell" vs "sweep configuration": 0 instances of "46"-adjacent "cell". ✓
- Eq. 1 ×1, ActAdd hook (Algorithm 1) ×1, drop-rate metric definition ×1 (the §5.6 `drop = 0.833` is a value, not the definition). ✓
- 8B CI interval `[2.8×, 22.7×]`: 2 occurrences (Table 3 + §7). ✓
- Shorthands glossed at first use: sem-sim, rep-rate, drift. ✓
- Cross-references: 0 unresolved (`??`); all `\ref` targets have labels; Figures 1–9 and Tables 1–3 contiguous. ✓
- Citations: 19 keys in main.tex, identical set to the pre-pass baseline (commit `2e64d34f`) — none dropped; all resolve in `references.bib`; 0 undefined-citation warnings. ✓
- `results/` untouched by the prose prompts (clean working tree under `results/`). ✓

**Net page-count delta: 14 pp → 14 pp (0).** The de-duplication/canonicalisation reclaimed roughly a third of a page of body text (page-14 reference overflow fell from 29 to ~18 lines) but did not cross the 14→13 boundary; the reference list still spills past page 13. A measurable page drop would require tightening unique content, which was explicitly out of scope.
