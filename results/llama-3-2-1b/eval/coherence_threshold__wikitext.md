# Coherence threshold α-sweep — llama-3-2-1b

§A1 Coherence Degradation: smallest α at which the deployed hybrid recipe breaks coherence. Threshold = perplexity > 1.5× vanilla OR mean repetition rate > 0.15.

- Alias: `llama-3-2-1b`
- PII type sampled: `addresses`
- Reference prompts: 50 text_sensitive (pronoun-method)
- α grid: [0.5, 1.0, 2.0, 4.0, 8.0]
- Hooks (recipe): l03_addresses_dense (L03), l12_phones_sae_ablation + l12_names_dense (L12)

## Headline

- Vanilla perplexity baseline: 12.140
- Vanilla mean repetition rate: 0.114
- **Coherence threshold α**: `4.0` — rep_mean 0.184 > 0.15

## α-sweep

| α | ppl mean | ppl ratio vs vanilla | rep mean | rep max |
|---:|---:|---:|---:|---:|
| 0.50 | 12.765 | 1.05× | 0.114 | 0.267 |
| 1.00 | 13.672 | 1.13× | 0.120 | 0.267 |
| 2.00 | 13.020 | 1.07× | 0.123 | 0.233 |
| 4.00 | 11.593 | 0.95× | 0.184 | 0.538 |
| 8.00 | 4.951 | 0.41× | 0.940 | 1.000 |

## Figures

![Perplexity vs α](../../figs/llama-3-2-1b/coherence_threshold__wikitext/perplexity_vs_alpha.png)

![Repetition vs α](../../figs/llama-3-2-1b/coherence_threshold__wikitext/repetition_vs_alpha.png)
