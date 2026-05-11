# Datasets

## Overview

Nine corpora serve distinct roles. We use **PHI** to denote protected health information and **OOD** to denote out-of-distribution / out-of-domain held-out evaluation:

| role | corpus | size | origin | in-domain/OOD |
|---|---|---|---|---|
| primary contrastive training set | Synthetic PII contrastive pairs | 450 src × 3 anon methods × 2 disentanglement variants = 1,350 rows | Generated via Claude Sonnet 4.5 | in_domain 80 % / ood 20 % |
| robustness ablation | Noisy variant of the primary corpus | mirror of primary | Deterministic seeded augmentation (no LLM calls) | mirror of primary splits |
| composability test | Tone contrastive pairs | 750 rows across 3 dimensions | HuggingFace: `Intel/polite-guard`, `osyvokon/pavlick-formality-scores`, `yelp_polarity` | 80/20 |
| clinical OOD (primary) | MIMIC-IV-Note discharge summaries + synthetic-PHI injection | 49 notes, ≈2,900 PHI placeholders filled | PhysioNet credentialed (Johnson et al., 2023); local LLM injection (Llama-3.3-70B-Instruct-4bit via `mlx-lm`) | OOD only |
| clinical OOD (secondary) | Deidentified Medical Text v1.0 | 255 notes (filtered ≥ 3 PHI tags), ≈1,377 PHI spans | PhysioNet credentialed (Douglass, 2007); realistic surrogate PHI (no injection step) | OOD only |
| clinical OOD (tertiary) | Synthetic clinical notes | 199 notes, 853 PHI spans | MTSamples scaffold + Claude PHI injection | OOD only |
| legal OOD | TAB (Pilán & Lison, 2022) | 200 court documents, 7,348 PHI spans | HuggingFace: `ildpil/text-anonymization-benchmark` | OOD only |
| coherence reference | WikiText-103 sample | 1,000 lines | HuggingFace: `wikitext/wikitext-103-raw-v1` | used for perplexity metric |
| gold-set reference for diagnostics | AI4Privacy sample | 200 per PII type = 600 | HuggingFace: `ai4privacy/pii-masking-300k` | used for MMD (Maximum Mean Discrepancy) metric only |

All ethical constraints are honored: every synthetic PII value is fictitious; phone numbers use the NANP (North American Numbering Plan) fiction range `555-0100…0199`; no real PII is embedded in the primary contrastive corpus; clinical scaffolds are the already-anonymized MTSamples public transcriptions. License terms are documented in per-dataset data cards.

## Contrastive PII pairs (primary)

**Generation.** For each of three PII types — person names, street addresses, phone numbers — we generate synthetic `(text_sensitive, anonymous_pronoun, anonymous_placeholder, anonymous_synthetic)` quadruplets in batches of 10 via Claude Sonnet 4.5 (resolved model `claude-sonnet-4-5-20250929`). The generation prompt enforces:

- synthetic-only PII;
- phones restricted to the NANP `555-0100`–`555-0199` fiction range;
- sentence length 8–25 words;
- strict JSON array output, with an early-abort guard after 3 consecutive parse failures.

Each source sentence expands to three JSONL rows sharing a single `source` identifier, so any downstream analysis can pair the sensitive side with any anonymization variant.

**Disentanglement variants.** Two orthogonal modes per PII type:

- `pii_varying`: fixed sentence template, 80 different synthetic PII values — isolates the PII-axis signal.
- `pii_fixed`: fixed PII value (`Dr. Sarah Chen` / `142 Oak Street, Austin TX` / `415-555-0172`), 40 different sentence contexts — isolates the content-axis signal.

**Final counts.**

| pii_type | in_domain × pii_varying | in_domain × pii_fixed | ood × pii_varying | total rows |
|---|---:|---:|---:|---:|
| names | 240 | 120 | 90 | 450 |
| addresses | 240 | 120 | 90 | 450 |
| phones | 240 | 120 | 90 | 450 |

Each source sentence contributes 3 rows — one per anonymization method.

**Schema.** `text_sensitive`, `text_anonymous`, `pii_type`, `anonymization_method ∈ {pronoun, placeholder, synthetic}`, `disentanglement_type ∈ {pii_varying, pii_fixed}`, `split`, `source` (which includes the generator model id and batch/row index for traceability).

**Exploratory data analysis.** For the `pii_varying` / `pronoun` bucket, the residual-target-PII rate under a Presidio auditor is 0 % — no same-type PII leaks through pronoun anonymization (Tab Y). Length skew between sensitive and anonymous sides stays within acceptable bounds for names and phones. Address pronominalization drops roughly 33 % of characters by design; we note this in §Limitations.

## Noisy variant (reviewer-driven robustness)

The primary-corpus generation above uses a single LLM (Claude) with a consistent prompt. Reviewers of synthetic-PII papers routinely flag this as a source of surface-form artifacts. To quantify the risk without retraining, we produce a parallel noisy corpus via a deterministic, seeded noise module (no LLM calls) that mirrors each primary row with one of six realistic profiles:

| profile | axes | share |
|---|---|---:|
| `clean_baseline` | no change (sanity control) | 10 % |
| `casual_chat` | lowercase + drop punctuation + contractions | 25 % |
| `rushed_clinical` | clinical abbreviations, drop commas, single-char typos | 25 % |
| `legal_formal` | expand contractions, add credential suffixes | 15 % |
| `ocr_noise` | single-char typos, extra whitespace, random uppercasing | 10 % |
| `international` | phone-format variants (`+1`, parens, dotted, no-sep), street-type abbreviations | 15 % |

Both sensitive and anonymous sides receive the same profile per row, so within-pair non-PII formatting remains consistent. The corpus-level variation then breaks the default surface-form regularity of single-vendor generation. The schema adds `variant`, `noise_profile`, and `noise_transforms_*` fields for auditability; the primary corpus files are strictly untouched.

## Tone corpora (composability)

- **Politeness:** `Intel/polite-guard` (Apache-2.0, ~80k sentences, 4-class). We sample the `polite` class as `high` and `impolite` as `low`.
- **Formality:** `osyvokon/pavlick-formality-scores` (Pavlick & Tetreault, 2016 derivative; ~9k sentences with continuous scores in $[-3, 3]$). The top 10 % by score is `high`; the bottom 10 % is `low`. We considered GYAFC as an alternative, but its license requires a Yahoo research-data agreement we could not obtain; we note the substitution in the data card.
- **Sentiment:** `yelp_polarity` (Yelp Academic Dataset, research-only; ~560k reviews, binary). Label 1 is `high`, label 0 is `low`. We stream-sample to 3× the target per polarity and filter by length.

All three dimensions use the same normalized schema `text, tone_dim, polarity ∈ {high, low}, source, split`. The target size per polarity is 125; actual sizes after filtering are 99–101. The in-domain 80 % / OOD 20 % split is seeded.

## Clinical OOD — three-corpus triangulation

Cross-domain transferability evidence comes from three clinical corpora with complementary methodological properties (Tab Y). The triangulation answers a single question: does the per-model regime (surgical / mild / degenerate) replicate across all three corpora? The deployed pipeline runs identically on all three, and the schema is shared so experimental code does not branch by source.

### MIMIC-IV-Note (primary)

MIMIC-IV-Note v2.2 (Johnson et al., 2023) provides ~331,794 discharge summaries with PHI removed and replaced by `___` placeholders. We sample 50 notes and fill placeholders with synthetic PHI via a license-enforced local-LLM injection step (Llama-3.3-70B-Instruct-4bit via `mlx-lm`); 49 of 50 notes inject cleanly (one JSON parse error). Offset computation is performed deterministically by the script using `str.find` on the injected text, not by the LLM — this eliminates the LLM-offset-drift class of bug observed in smoke testing. PHI density is ~59 placeholders per note (versus ≈1 per note for typical de-identified corpora), making MIMIC the highest-signal clinical evidence in the set.

### Deidentified Medical Text v1.0 (secondary)

Deidentified Medical Text v1.0 (Douglass, 2007) is a PhysioNet-credentialed corpus with **realistic surrogate-replaced PHI** — no injection step required. From 2,434 notes we filter to 255 notes carrying ≥ 3 PHI tags per note. This corpus methodologically complements MIMIC's synthetic-injection workflow by carrying real-PHI surrogates rather than scripted fills, so any regime that holds across both is robust to the injection choice.

### Synthetic clinical (tertiary)

The synthetic clinical corpus stands as a fully shareable artifact. Following the hybrid pattern of Sarkar et al. (2025), we load 200 transcribed public clinical notes from MTSamples (`harishnair04/mtsamples` on HuggingFace) and prompt Claude Sonnet 4.5 to rewrite each note with 2–5 injected synthetic PHI instances spanning at least two categories (names / addresses / phones). Offset computation uses the same `str.find` approach as MIMIC. The final corpus contains 199 valid notes (one failed validation and was skipped) and 853 PHI spans, averaging 4.3 per note. The distribution is 447 name spans, 215 phone spans, and 191 address spans.

The 9-cell (3 backbones × 3 corpora) clinical matrix is the cross-domain evidence reported in §Results. The headline regime stability finding is that 1B is mild and 8B is degenerate across all three corpora; Qwen3-8B is surgical on MIMIC discharge summaries (sem-sim 0.79 / rep-rate 0.07 / drift 30 %) and mild on the irregular formats of the other two corpora (Tab Y).

## Legal OOD — TAB

The Text Anonymization Benchmark (Pilán & Lison, 2022) is 1,268 European Court of Human Rights cases with manual PHI annotations. We source it from HuggingFace (`ildpil/text-anonymization-benchmark`, MIT license) and deterministically sample 200 documents, trimming each to the first 3,000 characters and discarding rows with no remaining PHI spans. After normalizing `entity_mentions` to the project-standard `{start, end, type, value}` schema, the corpus contains 200 documents and 7,348 PHI spans — 1,171 names, 513 addresses (mapped from TAB's `LOC` label), and 5,664 "other" entities (organizations, dates, quantities, codes — preserved but not used for steering evaluation).

## Coherence reference — WikiText-103

We cache a 1,000-line deterministic sample of `wikitext-103-raw-v1` (non-heading lines, 50–400 character length window) for the perplexity metric used in the per-PII-type config evaluation.

## Diagnostic gold set — AI4Privacy

For the MMD metric we sample 200 English sentences per PII type from `ai4privacy/pii-masking-300k`, filtered by the relevant entity-type labels (`GIVENNAME1|LASTNAME1` for names; `STREET|CITY|STATE|BUILDING|POSTCODE` for addresses; `TEL` for phones). These are passed once through Llama-3.2-1B; the resulting activation tensor is cached and consumed by all subsequent diagnostic runs.

## Data availability

Every generator and loader is reproducible from a fixed seed. All corpora except MIMIC-IV-Note and Deidentified Medical Text v1.0 can be regenerated directly by the reproduction entry-point script. The two PhysioNet-credentialed corpora are gated by license: a researcher with an approved DUA (data use agreement) must re-run the local preparation step against the credentialed source. The loader refuses to fetch unless the LLM provider is configured to be local — this is a code-level license enforcement, not a policy comment. We publish generator scripts, the local-LLM PHI-injection pipeline, noise-profile definitions, per-dataset data cards, and exploratory-data-analysis and diagnostic reports.

No raw PII or PHI is redistributed. Manuscript examples use the fictitious NANP 555 range and fabricated names and addresses throughout.

---

## Citations used (placeholder bibkey list — author to populate bib file)

- `pilan2022tab` — Pilán & Lison, *Text Anonymization Benchmark* (2022)
- `pavlick2016formality` — Pavlick & Tetreault, *Empirical analysis of formality* (2016)
- `sarkar2025notfullysynthetic` — Sarkar, Chuang, Jiang, Mohammed, *Not Fully Synthetic: LLM-based Hybrid Approaches Towards Privacy-Preserving Clinical Note Sharing* (Univ. of Manitoba + UT Health Houston; conference proceedings pp. 441–442) — **year on PDF cover page not explicit; preserved as 2025 per project draft, please confirm against venue listing**
- `johnson2023mimic` — Johnson et al., MIMIC-IV-Note v2.2 (PhysioNet, 2023)
- `douglass2007deidmedical` — Douglass, Deidentified Medical Text v1.0 (PhysioNet, 2007)
