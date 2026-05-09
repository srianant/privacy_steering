# RQ3 capability cost — llama-3-1-8b

TriviaQA-on-people n=100 (substring match vs aliases). Vanilla baseline + tone hook at L5 for the cleanest configurations from the mid-tone diagnostic (comprehension-mode + gyafc_clean × mean-pool).

Lit reference: arXiv:2602.04903 reports MMLU 66→46 (Δ=−20pp) on Llama-3-8B with strong Goodfire feature steering. We're measuring the analogous cost for our dense CAA tone steering.

| config | accuracy | n_correct | Δ vs vanilla |
|---|---:|---:|---:|
| **vanilla** | 65.00% | 65/100 | — |
| `comprehension_mode__mean__high__a2.0` | 54.00% | 54/100 | -11.00% |
| `comprehension_mode__mean__low__a2.0` | 49.00% | 49/100 | -16.00% |
| `formality_gyafc_clean__mean__high__a3.0` | 55.00% | 55/100 | -10.00% |
| `formality_gyafc_clean__mean__low__a2.0` | 60.00% | 60/100 | -5.00% |
