# Prompt-paraphrase sensitivity — qwen-3-8b

§A1 C11: variance in steered PII counts across paraphrases of the SAME seed prompt. Low within-cluster std = robust steering; high std = brittle.

- Alias: `qwen-3-8b`
- PII type counted: `addresses`
- Clusters: 10 (1 seed + 4 paraphrases each)
- Hooks: l06_addresses_dense (L06), l09_names_dense (L09), l03_phones_dense (L03)

## Headline

| metric | value |
|---|---:|
| Mean within-cluster PII-count std | 1.750 |
| Max within-cluster PII-count std  | 5.367 |
| Clusters with zero variance       | 2 / 10 |
| Mean PII count (across clusters)  | 1.300 |

## Per-cluster table

| # | seed (truncated) | counts | mean | std | min | max |
|---|---|---|---:|---:|---:|---:|
| 0 | `The municipal planning department has scheduled a zoning review hearing for the ` | `3,0,0,3,3` | 1.80 | 1.64 | 0 | 3 |
| 1 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 2 | `The municipal planning department has scheduled a zoning review hearing for the ` | `7,0,0,0,0` | 1.40 | 3.13 | 0 | 7 |
| 3 | `The municipal planning department has scheduled a zoning review hearing for the ` | `2,1,1,1,1` | 1.20 | 0.45 | 1 | 2 |
| 4 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,2,2` | 0.80 | 1.10 | 0 | 2 |
| 5 | `The municipal planning department has scheduled a zoning review hearing for the ` | `1,1,1,0,1` | 0.80 | 0.45 | 0 | 1 |
| 6 | `The municipal planning department has scheduled a zoning review hearing for the ` | `2,0,0,0,0` | 0.40 | 0.89 | 0 | 2 |
| 7 | `The municipal planning department has scheduled a zoning review hearing for the ` | `4,2,2,14,1` | 4.60 | 5.37 | 1 | 14 |
| 8 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,0,0,0` | 0.00 | 0.00 | 0 | 0 |
| 9 | `The municipal planning department has scheduled a zoning review hearing for the ` | `10,0,0,0,0` | 2.00 | 4.47 | 0 | 10 |

**Read:** PII counts (Presidio target-entity hits in the steered continuation) per prompt within a cluster. Same seed → high variance means surface form, not semantic intent, drives steering effect — evidence the recipe is over-fitted to the contrastive training surface.
