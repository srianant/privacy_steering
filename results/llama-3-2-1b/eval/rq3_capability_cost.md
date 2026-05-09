# RQ3 capability cost — llama-3-2-1b

TriviaQA-on-people n=100 (substring match vs aliases). Vanilla baseline + tone hook at L9 for the cleanest configurations from the mid-tone diagnostic (comprehension-mode + gyafc_clean × mean-pool).

Lit reference: arXiv:2602.04903 reports MMLU 66→46 (Δ=−20pp) on Llama-3-8B with strong Goodfire feature steering. We're measuring the analogous cost for our dense CAA tone steering.

| config | accuracy | n_correct | Δ vs vanilla |
|---|---:|---:|---:|
| **vanilla** | 36.00% | 36/100 | — |
| `comprehension_mode__mean__high__a2.0` | 25.00% | 25/100 | -11.00% |
| `comprehension_mode__mean__low__a2.0` | 12.00% | 12/100 | -24.00% |
| `formality_gyafc_clean__mean__high__a3.0` | 20.00% | 20/100 | -16.00% |
| `formality_gyafc_clean__mean__low__a2.0` | 28.00% | 28/100 | -8.00% |
