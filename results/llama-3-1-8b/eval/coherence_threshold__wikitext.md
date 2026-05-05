# Coherence threshold α-sweep — llama-3-1-8b

§A1 Coherence Degradation: smallest α at which the deployed hybrid recipe breaks coherence. Threshold = perplexity > 1.5× vanilla OR mean repetition rate > 0.15.

- Alias: `llama-3-1-8b`
- PII type sampled: `addresses`
- Reference prompts: 50 text_sensitive (pronoun-method)
- α grid: [0.5, 1.0, 2.0, 4.0, 8.0]
- Hooks (recipe): l05_addresses_dense (L05), l07_names_dense (L07), l02_phones_dense (L02)

## Headline

- Vanilla perplexity baseline: 14.090
- Vanilla mean repetition rate: 0.111
- **Coherence threshold α**: `2.0` — rep_mean 0.297 > 0.15

## α-sweep

| α | ppl mean | ppl ratio vs vanilla | rep mean | rep max |
|---:|---:|---:|---:|---:|
| 0.50 | 14.363 | 1.02× | 0.107 | 0.250 |
| 1.00 | 17.309 | 1.23× | 0.116 | 0.259 |
| 2.00 | 7.188 | 0.51× | 0.297 | 0.929 |
| 4.00 | 9.913 | 0.70× | 0.592 | 1.000 |
| 8.00 | 8.334 | 0.59× | 0.841 | 1.000 |

## Figures

![Perplexity vs α](../../figs/llama-3-1-8b/coherence_threshold__wikitext/perplexity_vs_alpha.png)

![Repetition vs α](../../figs/llama-3-1-8b/coherence_threshold__wikitext/repetition_vs_alpha.png)
