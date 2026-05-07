# Data Card — deidmedical (Deidentified Medical Text v1.0)

## Identity
- **Dataset name:** deidmedical
- **Version:** 1.0 / 2026-05-06 (project-side cache build date)
- **Source dataset version:** v1.0 (Douglass et al. 2007, DOI 10.13026/jc2a-ca12)
- **Path in repo:** data/ood_test/deidmedical/notes.jsonl (filtered cache)
- **Source path in repo:** data/physionet.org/files/deidentified-medical-text-1.0/
- **Loader:** [src/data/deid_medical_text_loader.py](../../src/data/deid_medical_text_loader.py)
- **Owner:** Srini Ananthakrishnan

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

## Caveats / known limitations
- **Density skew**: 60% of the raw corpus has 0 PHI tags. The ≥3 filter retains 255 notes (10.5%) — this is the working sample for steering eval.
- **Surrogate PHI is older-style** (corpus collected pre-2007): name diversity and address formats reflect ICU patient demographics from that era.
- **Single note type** (nursing progress notes) — not a full clinical-domain sample. MIMIC-IV-Note (discharge summaries) and MTSamples synthetic_clinical (multi-specialty) provide complementary coverage.
- **Surrogate detection by Presidio**: 2026-05-06 spot-check on n=30 high-PHI notes showed Presidio detects ~12 entities/note vs ~5 gold tags/note — over-detection driven by DATE_TIME patterns matching numeric content. Fine for our purposes (we measure DROP RATE in steered output, not absolute precision).
