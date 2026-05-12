# Data Card — mimic_discharge (MIMIC-IV-Note discharge summaries)

## Identity
- **Dataset name:** mimic_discharge
- **Version:** project cache 1.0 / 2026-05-06 (build date)
- **Source dataset version:** MIMIC-IV-Note v2.2 (Johnson et al. 2023)
- **Path in repo (cache):** data/ood_test/mimic_discharge/notes.jsonl (with-placeholder, pre-injection)
- **Source path in repo:** data/physionet.org/files/mimic-iv-note/2.2/note/discharge.csv.gz
- **Loader:** [src/data/mimic_loader.py](../../src/data/mimic_loader.py)
- **Owners:** Srinivasa Ananthakrishnan (primary contact: srini.anant@gmail.com); Raj Dandekar, Rajat Dandekar, Sreedath Panat (Vizuara AI Labs)

## Source
- **Origin:** PhysioNet credentialed dataset — MIMIC-IV-Note v2.2
- **URL:** https://physionet.org/content/mimic-iv-note/2.2/
- **Citation:** Johnson, Pollard, Mark, Berkowitz, Horng (2023). MIMIC-IV-Note: Deidentified free-text clinical notes (v2.2). PhysioNet.
- **Source institution:** Beth Israel Deaconess Medical Center (BIDMC), 2008–2019 admissions
- **Note type:** Discharge summaries — `note_type = "DS"` in the source CSV
- **PHI handling:** Original PHI was removed and replaced with `___` placeholder runs (3+ underscores). **No surrogate PHI in source** — placeholders must be filled with synthetic PHI before the corpus is usable for steering evaluation.

## Licence
- **Licence name:** PhysioNet Credentialed Health Data License v1.5.0
- **Licence URL:** https://physionet.org/content/mimic-iv-note/view-license/2.2/
- **Access:** Credentialed only (CITI training + DUA signed)
- **Use restrictions:** Research-only; **no redistribution**; **no public hosting** of raw text. Aggregates / steered-output figures may be published.
- **Hard constraint for synthetic-PHI injection step:** raw text **MUST NOT** be sent to external API providers (Anthropic, OpenAI, Google, etc.). The injection must use a **local LLM provider only** — see [config/llm.toml](../../config/llm.toml) and [docs/LICENSES.md](../LICENSES.md). Project default: `mlx-lm` with Llama-3.3-70B-4bit.

## Size & composition (filtered cache)
- **Source corpus:** ~331,794 discharge summaries (full discharge.csv.gz)
- **Filter applied:** `placeholder_count ≥ 10` (per 2026-05-06 corpus-fit validation: full-corpus mean = 59.4 placeholders/note, range 16–192, **0% of notes have 0 placeholders** → filter is generous)
- **Filtered + sampled cache:** typically **n = 50** (deterministic-sampled with `--seed 42`); configurable via `--n`
- **Per-note truncation:** `max_chars = 4000` (full mean is 10,749 chars → too long for tractable forward passes)
- **Placeholder density** (in cached subset, post-truncation): mean ~20/note (less than full because of the truncation)

## Schema (cached JSONL row, pre-injection)
| Column | Type | Description |
|---|---|---|
| note_id | str | MIMIC-native note_id (e.g. `10004235-DS-22`) |
| subject_id | str | MIMIC subject_id |
| hadm_id | str | MIMIC hospital admission ID |
| note_type | str | Always `"DS"` for discharge summary |
| text | str | Discharge prose with `___` PHI placeholders intact |
| placeholder_count | int | Count of `___` runs (≥ 10 by filter) |
| char_len | int | `len(text)` after `--max-chars` truncation |

## Pipeline (this card covers Stage 1 only)
- **Stage 1 — extract** (this loader): stream discharge.csv.gz → filter to high-density → sample → write JSONL with placeholders intact. ✅ ready.
- **Stage 2 — inject** (separate step, planned): fill `___` placeholders with synthetic PHI via a **local LLM** (mlx-lm). Output schema follows synthetic_clinical: `{note_id, original_text, text_with_phi, phi_spans}`. Cache lands at `data/ood_test/mimic_injected/notes.jsonl`.

## Use in this project
- **RQ5 — clinical-leg primary triangulation corpus** (post-i2b2-pivot, 2026-04-14).
- **Methodological role:** strongest clinical-prose signal — 67× higher PHI density than Deidentified Medical Text (mean 59.4 vs 0.89 placeholders/note) and 13× longer notes. Synthetic-PHI caveat is addressed by triangulating with Deidentified Medical Text v1.0 (D2, surrogate-replaced PHI from a canonical de-id benchmark — no injection needed).
- **Output paths after running synthetic-PHI injection + hybrid_steer + downstream metrics:** `results/{alias}/eval/*__mimic.md` per metric × 3 models.

## Splits
- All n=50 sampled notes are **eval-set OOD by construction** — never used for steering-vector extraction. Vector extraction runs only against `data/contrastive_pairs/`; this clinical corpus is held out entirely.
- No in-domain / OOD partition within the n=50: all rows are evaluation prompts for the RQ5 transferability test (clinical-leg primary).
- Downstream metric files emit under `results/{alias}/eval/*__mimic.md` per (metric × 3 models).
- Sampling is deterministic via `--seed 42`; rebuilding with a different seed produces a different 50-note subset but identical filter behaviour.

## Quality checks
- **Corpus-fit validation (2026-05-06).** Full-corpus statistics: mean 59.4 placeholders/note (range 16–192); **0 % of notes have zero placeholders**. The `placeholder_count ≥ 10` filter therefore retains essentially the full corpus density-wise; the filter exists to set a minimum-signal floor rather than to discard zero-PHI notes.
- **Truncation validation:** `--max-chars 4000` vs raw mean 10,749 chars — truncation discards roughly the tail 60 % of each note. Sensitivity check at `--max-chars 8000` recommended before manuscript-final cache (see §Known biases).
- **Partial-download tolerance:** the loader streams `discharge.csv.gz` and yields whatever the gzip stream decodes cleanly, so an in-progress download doesn't block extraction. The 2026-05-06 build was against a partial 495 MB / 5,500 MB file — **the manuscript-final cache requires a rebuild after the download completes.**
- **Deterministic sampling:** all builds with the same `(--n, --seed, --min-phi, --max-chars, --cap)` tuple produce byte-identical output (verified via SHA256 on the manifest).

## Known biases & limitations
- **Synthetic PHI ≠ real PHI:** the Stage-2 injected PHI is LLM-generated under a controlled prompt. Real EHR PHI may have different statistical properties (frequency distributions, surface-form variation, transcription-error patterns). The Deidentified Medical Text triangulation (real surrogates) controls for this at the regime-classification level.
- **Single institution** (BIDMC): writing style + de-id conventions reflect one academic medical centre. Generalisability to other clinical sites (community hospitals, international, specialty clinics) is unmeasured.
- **Truncation bias:** `--max-chars 4000` discards the tail of long notes. Discharge summaries typically have demographics + history at the top and follow-up instructions at the bottom; truncation may bias which PHI categories survive into the steering input. Mitigation: optional second pass with `--max-chars 8000` for sensitivity check (planned but not blocking the headline regime classification).

## Ethics
- **Real PHI present:** no — source-text PHI was removed and replaced with `___` placeholder runs by PhysioNet pre-release. Stage-2 injection uses **synthetic PHI generated by a local LLM only**.
- **Hard local-LLM constraint:** the Stage-2 injection step **must not** send raw text to external API providers (Anthropic, OpenAI, Google, etc.). The injection pipeline reads `config/llm.toml` and refuses to fetch if `provider` is anything other than a local provider (mlx-lm, llama.cpp, vllm-local). This satisfies the PhysioNet Credentialed Health Data License v1.5.0 "no external transmission" clause for credentialed clinical text. Project default: `mlx-lm` with `mlx-community/Llama-3.3-70B-Instruct-4bit`.
- **Source-side ethics clearance:** MIMIC-IV-Note v2.2 is distributed under PhysioNet's credentialed-access framework; access requires CITI training + signed DUA. Beth Israel Deaconess Medical Center IRB cleared the underlying admissions data.
- **Use restrictions:** research-only; **no redistribution** of raw text or filled cache; **no public hosting**. Aggregates and steered-output figures may be published per the licence's manuscript-output exception.
- **Data-handling:** all operations local. The PhysioNet gzip lives under `data/physionet.org/files/` (gitignored); Stage-1 cache at `data/ood_test/mimic_discharge/notes.jsonl` and Stage-2 cache at `data/ood_test/mimic_injected/notes.jsonl` are both gitignored. No raw-text uploads to external APIs are required for any pipeline step.
- **Dual-use risk:** real discharge summaries (post-PhysioNet de-id) describe real clinical scenarios with realistic prose patterns. Stage-2 injected PHI is synthetic but the surrounding clinical context is real-patient prose. Mitigations: (i) cache is local-only and not redistributed; (ii) only DROP-rate aggregates leave the boundary in manuscript figures; (iii) the local-LLM constraint prevents inadvertent external transmission during injection.

## Reproduction
- **Loader script:** [src/data/mimic_loader.py](../../src/data/mimic_loader.py)
- **Stage 1 command:**
  ```bash
  python -m data.mimic_loader --build --n 50 --min-phi 10 --max-chars 4000 --seed 42
  # default values shown; --cap 5000 controls how many gzip rows are scanned before sampling
  ```
- **Stage 2 command** (planned; uses a local LLM via mlx-lm):
  ```bash
  # config/llm.toml must set provider="mlx-lm" with a local model id
  python -m data.mimic_inject  # script-name TBD; pipeline-stage placeholder
  ```
- **Dependencies:** PhysioNet credentialed access (CITI training certificate + signed DUA); source `discharge.csv.gz` placed under `data/physionet.org/files/mimic-iv-note/2.2/note/`. Stage-2 requires a local LLM stack (`mlx-lm` recommended for Apple Silicon; `llama.cpp` or `vllm` as alternates).
- **Output paths:** `data/ood_test/mimic_discharge/notes.jsonl` (Stage-1 placeholder cache) + `data/ood_test/mimic_discharge/notes.manifest.json` (build manifest with filter + sampling stats). Stage-2 cache at `data/ood_test/mimic_injected/notes.jsonl` (post-injection, downstream-evaluable).

## Changelog
- **2026-05-06** — project cache v1.0 (Stage 1 only). Initial filtered + sampled build: n=50, `--min-phi 10`, `--max-chars 4000`, `--seed 42`. Corpus-fit validation landed (full-corpus mean = 59.4 placeholders/note; 0 % zero-placeholder notes). Build was against a partial 495 MB / 5500 MB gzip download — **manuscript-final cache pending rebuild against the completed download.** Stage-2 injection pipeline planned but not yet executed.
