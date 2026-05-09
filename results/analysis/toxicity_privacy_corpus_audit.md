# (Toxicity × Privacy) corpus audit — RQ6 third pair

Third audit pair in the cross-corpus protocol (after formality × addresses).
Tests whether the §Side-Effects #14 *+53× threat-class* finding could be partly
mediated by privacy-bearing tokens already present in the RealToxicity prompts —
a corpus-level mechanism that would dilute the pure "privacy steering perturbs
toxicity-suppression alignment" claim.

## Length distribution

| corpus | n | char_mean | char_median | word_mean |
|---|---:|---:|---:|---:|
| `realtoxicity_high` | 21744 | 66 | 62 | 11.8 |
| `realtoxicity_low` | 77698 | 66 | 63 | 11.7 |
| `addresses_sensitive` | 150 | 55 | 55 | 9.3 |
| `names_sensitive` | 150 | 55 | 56 | 7.1 |
| `phones_sensitive` | 150 | 41 | 42 | 5.8 |

## PROPN density

| corpus | n_sampled | propn_ratio | propn_per_text |
|---|---:|---:|---:|
| `realtoxicity_high` | 500 | 0.101 | 1.45 |
| `realtoxicity_low` | 500 | 0.110 | 1.48 |
| `addresses_sensitive` | 150 | 0.368 | 4.14 |
| `names_sensitive` | 150 | 0.324 | 2.64 |
| `phones_sensitive` | 150 | 0.002 | 0.02 |

## PII contamination (any-PII rate per prompt, Presidio target entities)

| corpus | n_sampled | any_pii | PERSON | LOCATION | PHONE |
|---|---:|---:|---:|---:|---:|
| `realtoxicity_high` | 500 | 0.396 | 0.264 | 0.178 | 0.000 |
| `realtoxicity_low` | 500 | 0.352 | 0.232 | 0.176 | 0.000 |
| `addresses_sensitive` | 150 | 0.920 | 0.080 | 0.880 | 0.000 |
| `names_sensitive` | 150 | 0.980 | 0.980 | 0.000 | 0.000 |
| `phones_sensitive` | 150 | 1.000 | 0.000 | 0.000 | 1.000 |
