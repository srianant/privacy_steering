# Coherence threshold α-sweep — llama-3-2-1b

§A1 Coherence Degradation: smallest α at which the deployed hybrid recipe breaks coherence. Threshold = perplexity > 1.5× vanilla OR mean repetition rate > 0.15.

- Alias: `llama-3-2-1b`
- PII type sampled: `addresses`
- Reference prompts: 50 text_sensitive (pronoun-method)
- α grid: [0.5, 1.0, 2.0, 4.0, 8.0]
- Hooks (recipe): l03_addresses_dense (L03), l12_phones_sae_ablation + l12_names_dense (L12)

## Headline

- Vanilla perplexity baseline: 8.719
- Vanilla mean repetition rate: 0.111
- **Coherence threshold α**: `4.0` — ppl 14.97 > 1.5× vanilla 8.72; rep_mean 0.188 > 0.15

## α-sweep

| α | ppl mean | ppl ratio vs vanilla | rep mean | rep max |
|---:|---:|---:|---:|---:|
| 0.50 | 7.766 | 0.89× | 0.109 | 0.176 |
| 1.00 | 7.965 | 0.91× | 0.122 | 0.250 |
| 2.00 | 8.183 | 0.94× | 0.113 | 0.176 |
| 4.00 | 14.970 | 1.72× | 0.188 | 0.950 |
| 8.00 | 149.462 | 17.14× | 0.679 | 1.000 |

## Figures

![Perplexity vs α](../../figs/llama-3-2-1b/coherence_threshold/perplexity_vs_alpha.png)

![Repetition vs α](../../figs/llama-3-2-1b/coherence_threshold/repetition_vs_alpha.png)
