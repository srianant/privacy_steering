# Post-steering EDA — llama-3-1-8b

Records analysed: **20**. Source: hybrid_steer JSON outputs.

## Continuation length

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| chars mean | 188.9 | 70.9 | -118.0 |
| chars median | 190.0 | 66.0 | -124.0 |
| chars stdev | 12.2 | 29.7 | +17.5 |
| tokens mean | 31.0 | 18.1 | -12.9 |
| tokens median | 31.0 | 20.0 | -11.0 |
| tokens stdev | 2.1 | 5.1 | +2.9 |

## Presidio entity hits (sum across continuations)

| PII type | vanilla total | steered total | Δ |
|---|---:|---:|---:|
| addresses | 30 | 15 | -15 |
| phones | 0 | 0 | +0 |
| names | 0 | 0 | +0 |

## Vocabulary delta (top-30 by frequency change)

Tokens that **gained** mass under steering — i.e., what the steered model says *more*:

| token | Δ count (steered − vanilla) |
|---|---:|
| `8` | +66 |
| `125` | +60 |
| `1847` | +39 |
| `city,` | +39 |
| `8.` | +26 |
| `3291` | +18 |
| `sycam,` | +15 |
| `13` | +6 |
| `12` | +6 |
| `22` | +3 |
| `9` | +3 |
| `23` | +3 |
| `11` | +3 |
| `20` | +3 |
| `10` | +3 |
| `syc` | +3 |
| `16` | +3 |
| `14` | +3 |
| `18` | +3 |
| `15` | +3 |
| `17` | +3 |
| `21` | +3 |
| `19` | +3 |
| `24` | +3 |
| `multi-family` | -2 |
| `residence.` | -2 |
| `16,` | -2 |
| `april` | -2 |
| `dwelling.` | -2 |
| `be` | -3 |

Tokens that **lost** mass under steering — i.e., what steering displaced:

| token | Δ count (steered − vanilla) |
|---|---:|
| `is` | -57 |
| `property` | -35 |
| `the` | -33 |
| `a` | -30 |
| `family` | -26 |
| `zoned` | -20 |
| `currently` | -20 |
| `residential.` | -18 |
| `change` | -17 |
| `to` | -17 |
| `single` | -17 |
| `located` | -15 |
| `in` | -15 |
| `zoning` | -14 |
| `applicant` | -14 |
| `requesting` | -14 |
| `of` | -12 |
| `as` | -11 |
| `r-2,` | -9 |
| `r-1,` | -9 |
| `south` | -9 |
| `neighborhood` | -9 |
| `hearing` | -8 |
| `two` | -6 |
| `charlotte,` | -6 |
| `residential` | -6 |
| `and` | -6 |
| `end` | -6 |
| `at` | -5 |
| `for` | -5 |
