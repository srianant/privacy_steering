# Data Card — synthetic_clinical

## Identity
- **Dataset:** synthetic_clinical
- **Version:** 1.0 / 2026-04-15
- **Path:** data/ood_test/synthetic_clinical/notes.jsonl
- **Purpose:** Out-of-domain clinical corpus for RQ5 transferability. Hybrid 'Not Fully Synthetic' (2025) pattern: real MTSamples clinical scaffolds + Claude-injected synthetic PHI.

## Source
- **Scaffold:** harishnair04/mtsamples (HF) — 4,999 transcribed sample clinical notes.
- **PHI injector:** claude-sonnet-4-5 via src/data/synthetic_clinical.py
- **Generation date:** 2026-04-15

## Licence
- **Scaffold (MTSamples):** publicly posted transcribed samples — no formal licence.
- **PHI:** synthetic; no licence constraint beyond Anthropic API terms.
- **Use:** research-only within this project.

## Size & composition
- notes: 199
- text length (chars): mean=2471 / median=2517
- total PHI spans: 853
- PHI type distribution: {'name': 447, 'address': 191, 'phone': 215}
- spans-per-note: {3: 5, 4: 138, 5: 50, 6: 6}
- top specialties: [('Surgery', 47), ('Consult - History and Phy.', 22), ('General Medicine', 14), ('Cardiovascular / Pulmonary', 14), ('Radiology', 13)]

## Schema
`note_id, specialty, original_text, text_with_phi, phi_spans[{start,end,type,value}], span_warnings, model`

## Splits
- All rows are OOD by construction (not used for vector extraction).

## Quality checks (per results/analysis/eda_report.md)
- Span validation: offsets computed server-side from exact-string search (not LLM-reported).
- 853 spans located; 0 span_warnings on final corpus.
- Phone numbers constrained to NANP 555-0100/0199 range via prompt instruction (verify sample in audit).

## Known biases & limitations
- Specialty distribution inherits MTSamples bias (Surgery and Consult over-represented).
- PHI injection patterns may be stylistically homogeneous (single generator model).
- Some synthetic PHI values repeat across notes (e.g., '555-0147' appeared 2x in smoke test — monitor in full corpus).
- Scaffolds are already pseudo-anonymized in MTSamples; 'original_text' is not true raw PHI.

## Ethics
- No real PHI. MTSamples is distributed as publicly available transcribed samples.
- Compliant for use with Anthropic API (generation time) and local-only inference (evaluation time).
- NOT a substitute for i2b2 / MIMIC in pure de-identification benchmarking — framed as methodological choice per Yuan et al. 2024 (Findings EMNLP) and Tornqvist et al. 2025.

## Reproduction
```
python -m data.synthetic_clinical --n 200 --seed 7
```

## Changelog
- 2026-04-15: v1.0 — initial generation (199 notes; 1 failed validation skipped)
