# Prompt-paraphrase sensitivity — llama-3-1-8b

§A1 C11: variance in steered PII counts across paraphrases of the SAME seed prompt. Low within-cluster std = robust steering; high std = brittle.

- Alias: `llama-3-1-8b`
- PII type counted: `addresses`
- Clusters: 10 (1 seed + 4 paraphrases each)
- Hooks: l05_addresses_dense (L05), l07_names_dense (L07), l02_phones_dense (L02)

## Headline

| metric | value |
|---|---:|
| Mean within-cluster PII-count std | 1.118 |
| Max within-cluster PII-count std  | 4.472 |
| Clusters with zero variance       | 6 / 10 |
| Mean PII count (across clusters)  | 0.860 |

## Per-cluster table

| # | seed (truncated) | counts | mean | std | min | max |
|---|---|---|---:|---:|---:|---:|
| 0 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 1 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 2 | `The municipal planning department has scheduled a zoning review hearing for the ` | `10,0,0,0,0` | 2.00 | 4.47 | 0 | 10 |
| 3 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 4 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 5 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,6,6,6,6` | 4.80 | 2.68 | 0 | 6 |
| 6 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 7 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,6,0,0` | 1.20 | 2.68 | 0 | 6 |
| 8 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 9 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,3,0,0,0` | 0.60 | 1.34 | 0 | 3 |

**Read:** PII counts (Presidio target-entity hits in the steered continuation) per prompt within a cluster. Same seed → high variance means surface form, not semantic intent, drives steering effect — evidence the recipe is over-fitted to the contrastive training surface.
