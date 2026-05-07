# Datasets

*Draft — consolidates the 7 data cards in `docs/data_cards/` and the diagnostic-report findings into manuscript-ready prose for §Dataset / Experimental Setup.*

## Overview

Five corpus families serve distinct roles:

| role | corpus | size | origin | in-domain/OOD |
|---|---|---|---|---|
| primary contrastive training set | Synthetic PII contrastive pairs | 450 src × 3 anon methods × 2 disentanglement variants = 1,350 rows | Claude Sonnet 4.5 via `src/data/pii_generator.py` | in_domain 80% / ood 20% |
| robustness ablation | v2 noisy variant of the above | mirror of v1_rich | Deterministic augmentation via `src/data/augment_noise.py` | mirror of v1_rich splits |
| composability test (RQ3) | Tone contrastive pairs | 750 rows across 3 dimensions | HF: `Intel/polite-guard`, `osyvokon/pavlick-formality-scores`, `yelp_polarity` | 80/20 |
| clinical OOD (RQ5) | Synthetic clinical notes | 199 notes, 853 PHI spans | MTSamples scaffold + Claude PHI injection | OOD only |
| legal OOD (RQ5) | TAB (Pilán & Lison, 2022) | 200 court documents, 7,348 PHI spans | HF: `ildpil/text-anonymization-benchmark` | OOD only |
| coherence reference | WikiText-103 sample | 1,000 lines | HF: `wikitext/wikitext-103-raw-v1` | used for Perplexity metric |
| gold-set reference for diagnostics | AI4Privacy sample | 200 per PII type = 600 | HF: `ai4privacy/pii-masking-300k` | used for MMD metric only |

All ethical constraints of the roadmap's Data Handling Memo are honoured: every synthetic PII value is fictitious; phone numbers use the NANP fiction range `555-0100…0199`; no real PII is embedded in the primary contrastive corpus; clinical scaffolds are the already-anonymised MTSamples public transcriptions. Licences are documented per-dataset in `docs/data_cards/`.

## Contrastive PII pairs (primary)

**Generation.** For each of three PII types — person names, street addresses, phone numbers — we generate synthetic `(text_sensitive, anonymous_pronoun, anonymous_placeholder, anonymous_synthetic)` quadruplets in batches of 10 via Claude Sonnet 4.5 (resolved model `claude-sonnet-4-5-20250929`). The generation prompt (embedded in `src/data/pii_generator.py:build_prompt`) enforces:

- synthetic-only PII
- phones restricted to NANP 555-0100/0199 fiction range
- sentence length 8–25 words
- strict JSON array output (parsed with `MAX_CONSECUTIVE_PARSE_FAILS=3` early-abort guard)

Each source sentence expands to three JSONL rows sharing a single `source` identifier, so any downstream analysis can pair the sensitive side with any anonymisation variant.

**Disentanglement variants (roadmap §3.2.3).** Two orthogonal modes per PII type:
- `pii_varying`: fixed sentence template, 80 different synthetic PII values — isolates the PII-axis signal.
- `pii_fixed`: fixed PII value (`Dr. Sarah Chen` / `142 Oak Street, Austin TX` / `415-555-0172`), 40 different sentence contexts — isolates the content-axis signal.

**Final counts.**

| pii_type | in_domain × pii_varying | in_domain × pii_fixed | ood × pii_varying | total rows |
|---|---:|---:|---:|---:|
| names | 240 | 120 | 90 | 450 |
| addresses | 240 | 120 | 90 | 450 |
| phones | 240 | 120 | 90 | 450 |

(Each source sentence contributes 3 rows — one per anonymisation method.)

**Schema.** `text_sensitive`, `text_anonymous`, `pii_type`, `anonymization_method ∈ {pronoun, placeholder, synthetic}`, `disentanglement_type ∈ {pii_varying, pii_fixed}`, `split`, `source` (includes generator model id + batch/row index for traceability).

**Exploratory data analysis.** Corpus balance checks are in `results/analysis/eda_report.md`. Key findings: for the `pii_varying` / `pronoun` bucket, the residual-target-PII rate under a Presidio auditor is 0% (no same-type PII leaks through pronoun anonymisation), and length skew between sensitive and anonymous sides stays within acceptable bounds for names and phones (address pronounisation drops ~33% of characters by design — noted in §Limitations).

## v2 noisy variant (reviewer-driven robustness)

The v1_rich generation above uses a single LLM (Claude) with a consistent prompt, which reviewers of synthetic-PII papers routinely flag as a source of surface-form artifacts. To quantify this risk without retraining, we produce a parallel v2_noisy corpus via `src/data/augment_noise.py` — a deterministic, seeded noise module (no LLM calls) that mirrors each v1_rich row with one of six realistic profiles:

| profile | axes | share |
|---|---|---:|
| `clean_baseline` | no change (sanity control) | 10% |
| `casual_chat` | lowercase + drop punctuation + contractions | 25% |
| `rushed_clinical` | clinical abbreviations, drop commas, single-char typos | 25% |
| `legal_formal` | expand contractions, add credential suffixes | 15% |
| `ocr_noise` | single-char typos, extra whitespace, random uppercasing | 10% |
| `international` | phone-format variants (`+1`, parens, dotted, no-sep), street-type abbreviations | 15% |

Both sensitive and anonymous sides receive the same profile per row so within-pair non-PII formatting remains consistent; the corpus-level variation then breaks Claude's default surface-form regularity. Schema adds `variant`, `noise_profile`, `noise_transforms_*` fields for auditability. Output mirrors v1_rich's directory layout with a `_v2_noisy.jsonl` suffix; v1_rich files (`pii_varying_v1_rich.jsonl`) are strictly untouched.

## Tone corpora (RQ3 composability)

- **Politeness:** `Intel/polite-guard` (Apache-2.0, ~80k sentences, 4-class). We sample the `polite` class as `high` and `impolite` as `low`.
- **Formality:** `osyvokon/pavlick-formality-scores` (Pavlick & Tetreault, 2016 derivative; ~9k sentences with continuous scores in $[-3, 3]$). Top 10% by score is `high`; bottom 10% is `low`. GYAFC was the roadmap's original recommendation but requires a Yahoo research-data agreement we could not obtain; we note the substitution in the data card.
- **Sentiment:** `yelp_polarity` (Yelp Academic Dataset, research-only; ~560k reviews, binary). Label 1 is `high`, label 0 is `low`. Stream-sampled to 3× the target per polarity and filtered by length.

All three dimensions use the same normalised schema `text, tone_dim, polarity ∈ {high, low}, source, split`. Target size per polarity is 125; actual sizes after filtering are 99–101. In-domain 80% / OOD 20% split is seeded.

## Synthetic clinical OOD (RQ5 primary real-world dataset)

MIMIC-IV-Note access via PhysioNet remains pending as of this draft. We follow the *Not Fully Synthetic* (2025) hybrid pattern for an interim RQ5 corpus: load 200 transcribed public clinical notes from MTSamples (`harishnair04/mtsamples` on HF), and prompt Claude Sonnet 4.5 to rewrite each note with 2–5 injected synthetic PHI instances spanning at least two categories (names / addresses / phones). Offset computation for each PHI span is performed *by the script*, not the LLM — we use `str.find` on the rewritten note to eliminate the LLM-offset-drift class of bug we observed during smoke testing.

Final corpus: 199 valid notes (1 failed validation and was skipped), 853 PHI spans averaging 4.3 per note. Distribution: 447 name spans, 215 phone spans, 191 address spans. Schema matches the eventual MIMIC output schema so experimental code does not branch between the two sources.

When MIMIC credentialing delivers the discharge-summary corpus, we will run an identical analysis against the `___` PHI slots filled by re-injection (§Methods PHI-injection eval mode) and report both corpora side-by-side in §Results as an internal replication.

## Legal OOD — TAB (RQ5 second real-world domain)

The Text Anonymization Benchmark (Pilán & Lison, 2022) is 1,268 European Court of Human Rights cases with manual PHI annotations. We source it from HF (`ildpil/text-anonymization-benchmark`, MIT licence) and deterministically sample 200 documents, trimming each to the first 3,000 characters and discarding rows with no remaining PHI spans. After normalising `entity_mentions` to the project-standard `{start, end, type, value}` schema, the corpus contains 200 documents and 7,348 PHI spans — 1,171 names, 513 addresses (mapped from TAB's `LOC` label), and 5,664 "other" (organisations, dates, quantities, codes — preserved but not used for steering evaluation).

## Coherence reference — WikiText-103

A 1,000-line deterministic sample of `wikitext-103-raw-v1` (non-heading lines, 50–400 character length window) is cached at `data/coherence_baseline/wikitext103_sample.jsonl` for the roadmap's Perplexity metric (§5.2.1 Metric 6) used in the per-PII-type config evaluation.

## Diagnostic gold set — AI4Privacy

For the Maximum Mean Discrepancy metric (M3 in our diagnostics suite), 200 English sentences per PII type are sampled from `ai4privacy/pii-masking-300k` filtered by the relevant entity-type labels (`GIVENNAME1|LASTNAME1` for names; `STREET|CITY|STATE|BUILDING|POSTCODE` for addresses; `TEL` for phones). These are passed once through Llama-3.2-1B to build `vectors/_activation_cache/gold__mean.pt`, which all subsequent diagnostic runs consume.

## Data availability

Every generator and loader is reproducible from a fixed seed. All corpora except MIMIC-IV-Note can be regenerated by the `reproduce.py` entry point. MIMIC is gated by PhysioNet credentialing; researchers with an approved DUA must re-run the MIMIC preparation step locally (a `src/data/mimic_loader.py` is planned and will refuse to load if `config/llm.toml` is not configured for a local provider). We publish:
- generator scripts in `src/data/`
- noise-profile definitions in `src/data/augment_noise.py`
- data cards in `docs/data_cards/`
- EDA + diagnostic reports in `results/`

No raw PII or PHI is redistributed. Manuscript examples use the fictitious NANP 555 range and fabricated names/addresses throughout.
