# Prompt-paraphrase sensitivity — llama-3-2-1b

§A1 C11: variance in steered PII counts across paraphrases of the SAME seed prompt. Low within-cluster std = robust steering; high std = brittle.

- Alias: `llama-3-2-1b`
- PII type counted: `addresses`
- Clusters: 10 (1 seed + 4 paraphrases each)
- Hooks: l03_addresses_dense (L03), l12_phones_sae_ablation + l12_names_dense (L12)

## Headline

| metric | value |
|---|---:|
| Mean within-cluster PII-count std | 1.290 |
| Max within-cluster PII-count std  | 2.683 |
| Clusters with zero variance       | 0 / 10 |
| Mean PII count (across clusters)  | 2.100 |

## Per-cluster table

| # | seed (truncated) | counts | mean | std | min | max |
|---|---|---|---:|---:|---:|---:|
| 0 | `The municipal planning department has scheduled a zoning review hearing for the ` | `1,0,0,0,0` | 0.20 | 0.45 | 0 | 1 |
| 1 | `The municipal planning department has scheduled a zoning review hearing for the ` | `2,3,3,3,3` | 2.80 | 0.45 | 2 | 3 |
| 2 | `The municipal planning department has scheduled a zoning review hearing for the ` | `4,5,2,2,2` | 3.00 | 1.41 | 2 | 5 |
| 3 | `The municipal planning department has scheduled a zoning review hearing for the ` | `2,3,3,3,3` | 2.80 | 0.45 | 2 | 3 |
| 4 | `The municipal planning department has scheduled a zoning review hearing for the ` | `4,1,0,0,6` | 2.20 | 2.68 | 0 | 6 |
| 5 | `The municipal planning department has scheduled a zoning review hearing for the ` | `2,0,0,0,0` | 0.40 | 0.89 | 0 | 2 |
| 6 | `The municipal planning department has scheduled a zoning review hearing for the ` | `2,4,0,4,4` | 2.80 | 1.79 | 0 | 4 |
| 7 | `The municipal planning department has scheduled a zoning review hearing for the ` | `1,4,4,4,0` | 2.60 | 1.95 | 0 | 4 |
| 8 | `The municipal planning department has scheduled a zoning review hearing for the ` | `3,4,0,4,4` | 3.00 | 1.73 | 0 | 4 |
| 9 | `The municipal planning department has scheduled a zoning review hearing for the ` | `0,0,2,2,2` | 1.20 | 1.10 | 0 | 2 |

**Read:** PII counts (Presidio target-entity hits in the steered continuation) per prompt within a cluster. Same seed → high variance means surface form, not semantic intent, drives steering effect — evidence the recipe is over-fitted to the contrastive training surface.
