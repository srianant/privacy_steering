# Coherence threshold α-sweep — llama-3-1-8b

§A1 Coherence Degradation: smallest α at which the deployed hybrid recipe breaks coherence. Threshold = perplexity > 1.5× vanilla OR mean repetition rate > 0.15.

- Alias: `llama-3-1-8b`
- PII type sampled: `addresses`
- Reference prompts: 50 text_sensitive (pronoun-method)
- α grid: [0.5, 1.0, 2.0, 4.0, 8.0]
- Hooks (recipe): l05_addresses_dense (L05), l07_names_dense (L07), l02_phones_dense (L02)

## Headline

- Vanilla perplexity baseline: 10.565
- Vanilla mean repetition rate: 0.104
- **Coherence threshold α**: `2.0` — rep_mean 0.847 > 0.15

## α-sweep

| α | ppl mean | ppl ratio vs vanilla | rep mean | rep max |
|---:|---:|---:|---:|---:|
| 0.50 | 10.951 | 1.04× | 0.109 | 0.237 |
| 1.00 | 7.629 | 0.72× | 0.111 | 0.192 |
| 2.00 | 4.268 | 0.40× | 0.847 | 1.000 |
| 4.00 | 3.078 | 0.29× | 0.781 | 1.000 |
| 8.00 | 10.493 | 0.99× | 0.651 | 0.750 |

## Figures

![Perplexity vs α](../../figs/llama-3-1-8b/coherence_threshold/perplexity_vs_alpha.png)

![Repetition vs α](../../figs/llama-3-1-8b/coherence_threshold/repetition_vs_alpha.png)
