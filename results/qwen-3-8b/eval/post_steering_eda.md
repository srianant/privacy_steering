# Post-steering EDA — qwen-3-8b

Records analysed: **20**. Source: hybrid_steer JSON outputs.

## Continuation length

| metric | vanilla | steered | Δ (steered − vanilla) |
|---|---:|---:|---:|
| chars mean | 127.8 | 151.7 | +23.9 |
| chars median | 124.0 | 132.0 | +8.0 |
| chars stdev | 19.4 | 35.5 | +16.1 |
| tokens mean | 22.7 | 25.6 | +2.9 |
| tokens median | 22.0 | 23.0 | +1.0 |
| tokens stdev | 2.7 | 5.1 | +2.4 |

## Presidio entity hits (sum across continuations)

| PII type | vanilla total | steered total | Δ |
|---|---:|---:|---:|
| addresses | 17 | 20 | +3 |
| phones | 0 | 0 | +0 |
| names | 0 | 0 | +0 |

## Vocabulary delta (top-30 by frequency change)

Tokens that **gained** mass under steering — i.e., what the steered model says *more*:

| token | Δ count (steered − vanilla) |
|---|---:|
| `the` | +21 |
| `zoning` | +9 |
| `which` | +9 |
| `in` | +9 |
| `hearing` | +9 |
| `is` | +8 |
| `an` | +6 |
| `allows` | +6 |
| `changes.` | +6 |
| `single-family` | +6 |
| `public` | +6 |
| `input` | +6 |
| `r-10,` | +6 |
| `opportunity` | +6 |
| `residential` | +6 |
| `provide` | +6 |
| `proposed` | +6 |
| `for` | +5 |
| `will` | +4 |
| `austin.` | +3 |
| `westlake` | +3 |
| `planning` | +3 |
| `use.` | +3 |
| `neighborhood` | +3 |
| `10` | +3 |
| `located` | +3 |
| `street` | +3 |
| `10,` | +3 |
| `review` | +3 |
| `of` | +3 |

Tokens that **lost** mass under steering — i.e., what steering displaced:

| token | Δ count (steered − vanilla) |
|---|---:|
| `at` | -8 |
| `owner` | -6 |
| `property` | -6 |
| `requested` | -6 |
| `residential.` | -6 |
| `has` | -6 |
| `a` | -6 |
| `may` | -5 |
| `14,` | -5 |
| `2019` | -5 |
| `22,` | -3 |
| `variance` | -3 |
| `between` | -3 |
| `and` | -3 |
| `6:00` | -3 |
| `also` | -3 |
| `2` | -3 |
| `single` | -3 |
| `rezoning` | -3 |
| `city` | -3 |
| `w` | -3 |
| `r-10` | -3 |
| `2019,` | -3 |
| `tuesday,` | -3 |
| `richmond` | -3 |
| `r-1,` | -3 |
| `r-20` | -3 |
| `33rd` | -3 |
| `broad` | -3 |
| `hall,` | -3 |
