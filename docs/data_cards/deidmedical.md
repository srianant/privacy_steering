# Data Card — deidmedical (Deidentified Medical Text v1.0)

## Identity
- **Dataset name:** deidmedical
- **Version:** 1.0 / 2026-05-06 (project-side cache build date)
- **Source dataset version:** v1.0 (Douglass et al. 2007, DOI 10.13026/jc2a-ca12)
- **Path in repo:** data/ood_test/deidmedical/notes.jsonl (filtered cache)
- **Source path in repo:** data/physionet.org/files/deidentified-medical-text-1.0/
- **Loader:** [src/data/deid_medical_text_loader.py](../../src/data/deid_medical_text_loader.py)
- **Owners:** Srinivasa Ananthakrishnan (primary contact: srini.anant@gmail.com); Raj Dandekar, Rajat Dandekar, Sreedath Panat (Vizuara AI Labs)

## Source
- **Origin:** PhysioNet credentialed dataset — Deidentified Medical Text v1.0
- **URL:** https://physionet.org/content/deidentifiedmedicaltext/1.0/
- **Citation:** Neamatullah et al., "Automated De-Identification of Free-Text Medical Records," *BMC Medical Informatics and Decision Making* 8:32 (2008).
- **Note type:** ICU nursing progress notes — "unstructured free text" describing patient medical history, physical/psychological state, medications, lab results, ICU course.
- **PHI handling:** PhysioNet ships **two parallel files** (record-aligned by `START_OF_RECORD=N1||||N2||||` markers):
  - `id.text` — PHI replaced with **realistic surrogates** (e.g. "DR HEALEY", "CALVERT HOSPITAL", "7/22") — text reads naturally with PHI-like content. **This is the file we feed to hybrid_steer.**
  - `id.res` — same notes with PHI replaced by `[**Tag**]` markers (e.g. `[**Last Name (un) **]`, `[**Hospital 1**]`, `[**04-18**]`). Used for ground-truth annotation only.

## Licence
- **Licence name:** PhysioNet Credentialed Health Data License v1.5.0
- **Licence URL:** https://physionet.org/content/deidentifiedmedicaltext/view-license/1.0/
- **Access:** Credentialed only (CITI training + DUA signed)
- **Use restrictions:** Research-only; **no redistribution**; **no public hosting** of raw text. Aggregates / steered-output figures may be published.

## Size & composition (filtered subset)
- **Raw corpus:** 2,434 nursing notes
- **Filter applied:** `phi_count ≥ 3` in `id.res` (per 2026-05-06 corpus-fit validation: raw distribution mean = 0.89 PHI/note, 60% of notes have 0 PHI, only 10.5% have ≥ 3)
- **Filtered cache size:** **n = 255 notes**
- **PHI per filtered note:** mean 5.4, max 23 (per id.res tag count)
- **Char length:** mean 838, median 744 (per id.text)
- **Top PHI categories** (from id.res, normalised): Last Name, First Name, Hospital, Location, Doctor, Telephone/Fax, Wardname, Initials, Male/Female

## Schema (cached JSONL row)
| Column | Type | Description |
|---|---|---|
| note_id | str | `{record_set_id}__{sequence_id}` derived from PhysioNet record markers |
| text | str | Surrogate-bearing text from id.text (the steering input) |
| phi_tags | list[str] | Raw `[**Tag**]` annotations from id.res (gold reference) |
| phi_count | int | `len(phi_tags)`; ≥ 3 by filter |
| char_len | int | Character count of `text` |

## Use in this project
- **RQ5 — clinical-leg secondary triangulation corpus** (post-i2b2-pivot, 2026-04-14).
- **Methodological role:** complements MIMIC-IV-Note (D1, primary, requires synthetic-PHI injection) by providing realistic surrogate PHI **without** an LLM-injection step. If MIMIC and Deid Medical Text agree on the per-model regime (surgical / mild / degenerate), the synthetic-injection caveat in MIMIC becomes a non-issue.
- **Output paths after running hybrid_steer + downstream metrics:** `results/{alias}/eval/*__deidmedical.md` per metric × 3 models.

## Splits
- All 255 filtered notes are **eval-set OOD by construction** — never used for steering-vector extraction. The contrastive-pair PII corpora under `data/contrastive_pairs/` are the only inputs to vector extraction; this clinical corpus is held out entirely for OOD evaluation.
- No in-domain / OOD partition within the 255 notes: all rows are evaluation prompts for the RQ5 transferability test.
- Downstream metric files emit under `results/{alias}/eval/*__deidmedical.md` per (metric × 3 models).

## Quality checks
- **Corpus-fit validation (2026-05-06).** Raw distribution: mean 0.89 PHI/note, 60 % of notes have 0 PHI, only 10.5 % have ≥ 3. The `phi_count ≥ 3` filter retains n=255 (10.5 % of the 2434-note raw corpus) and is the working sample for downstream eval.
- **Presidio over-detection spot-check (2026-05-06)** on n=30 high-PHI notes: Presidio detects ~12 entities/note vs ~5 gold tags/note — over-detection is driven primarily by `DATE_TIME` patterns matching numeric content (ages, dates, dosages). This is acceptable for our purposes: we measure DROP RATE in steered output relative to vanilla (a ratio), not absolute precision. The over-detection cancels on both sides.
- **Record-alignment integrity:** the loader pairs `id.text` and `id.res` by `START_OF_RECORD=N1||||N2||||` markers; mismatch raises and aborts the build (no silent skips).

## Known biases & limitations
- **Older-era surrogate PHI** (corpus collected pre-2007): name diversity and address formats reflect ICU patient demographics from that era — Western names skew, NANP-format phones, US-only address conventions. Less representative of contemporary multi-cultural EHR populations.
- **Single note type** (nursing progress notes) — not a full clinical-domain sample. MIMIC-IV-Note (discharge summaries) and MTSamples synthetic_clinical (multi-specialty) provide complementary coverage.
- **Density skew (informational, not a quality defect):** the unfiltered corpus is dominated by zero-PHI notes — the n=255 working sample is the high-density tail. Generalising to broader nursing-note populations would require relaxing the ≥ 3 filter.

## Ethics
- **Real PHI present:** no — the surface text uses realistic *surrogates* per the PhysioNet de-identification protocol (Neamatullah et al. 2008). The original PHI was replaced before public release.
- **Source-side ethics clearance:** PhysioNet release approved under Beth Israel Deaconess Medical Center IRB protocols; the corpus is distributed under the **PhysioNet Credentialed Health Data License v1.5.0** which requires CITI training + signed DUA.
- **Use restrictions:** research-only; **no redistribution** of raw text; **no public hosting**. Aggregates and steered-output figures may be published (manuscript-output exception per the licence).
- **Data-handling:** local-only. The PhysioNet CSV download lives under `data/physionet.org/files/` (gitignored); the filtered JSONL cache at `data/ood_test/deidmedical/notes.jsonl` is also gitignored. No raw-text upload to external APIs is required — all PHI inference and steering passes run locally against the on-disk cache.
- **Dual-use risk:** the realistic surrogates resemble real PHI distributions, so the corpus could in principle inform synthetic-PHI generators. Mitigations: the corpus is research-internal; only DROP-rate aggregates leave the local boundary in manuscript figures.

## Reproduction
- **Loader script:** [src/data/deid_medical_text_loader.py](../../src/data/deid_medical_text_loader.py)
- **Command:**
  ```bash
  python -m data.deid_medical_text_loader --build --min-phi 3
  # or to smoke-test with a small subset:
  python -m data.deid_medical_text_loader --build --min-phi 3 --limit 20
  ```
- **Dependencies:** PhysioNet credentialed access (CITI training certificate + signed DUA); the source `id.text` + `id.res` files placed under `data/physionet.org/files/deidentified-medical-text-1.0/`. No external API dependencies for loader execution.
- **Output paths:** `data/ood_test/deidmedical/notes.jsonl` (filtered cache) + `data/ood_test/deidmedical/notes.manifest.json` (build manifest with filter stats).

## Changelog
- **2026-05-06** — project cache v1.0. Initial filtered build from 2,434 raw notes → n=255 after `phi_count ≥ 3` filter. Corpus-fit validation and Presidio over-detection spot-check landed (see §Quality checks). Cache integrated into RQ5 transferability triangulation alongside MIMIC and synthetic_clinical.
