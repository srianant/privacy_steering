# Pavlick Formality — Survival Check (Phase 0.5)

Gates the Path C / Path B decision for the orthogonalisation manuscript. Tests whether the Pavlick formality dataset, after PII filtering and length-matching across high/low polarities, retains enough rows per polarity (≥300 target, ≥200 marginal) to support stable re-extraction of v_formality.

## Pipeline numbers

- Total Pavlick rows: **9274**
- After length / URL filter (`clean_ok`, min=20, max=300): **8499**
- Decile-tail high pool (top 10%): **849**
- Decile-tail low pool (bottom 10%): **849**
- After Presidio PII filter (high): **354** (dropped 495, 58.3%)
- After Presidio PII filter (low, informational): **684** (dropped 165, 19.4%)

## Length-stratified matching

Bins: 10 equal bins over [20, 300] chars.

| bin | char range | high (clean) | low (clean) | min (matched per side) |
|---:|---|---:|---:|---:|
| 0 | [20, 48) | 21 | 475 | 21 |
| 1 | [48, 76) | 105 | 201 | 105 |
| 2 | [76, 104) | 80 | 4 | 4 |
| 3 | [104, 132) | 34 | 2 | 2 |
| 4 | [132, 160) | 35 | 1 | 1 |
| 5 | [160, 188) | 36 | 1 | 1 |
| 6 | [188, 216) | 14 | 0 | 0 |
| 7 | [216, 244) | 16 | 0 | 0 |
| 8 | [244, 272) | 5 | 0 | 0 |
| 9 | [272, 300) | 8 | 0 | 0 |
| **total** | | **354** | **684** | **134** |

## Verdict: **n_remaining = 134 per polarity**

**INFEASIBLE — default to Path B (re-framing without re-extraction).**
