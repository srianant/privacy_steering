# Coherence threshold α-sweep — qwen-3-8b

§A1 Coherence Degradation: smallest α at which the deployed hybrid recipe breaks coherence. Threshold = perplexity > 1.5× vanilla OR mean repetition rate > 0.15.

- Alias: `qwen-3-8b`
- PII type sampled: `addresses`
- Reference prompts: 50 text_sensitive (pronoun-method)
- α grid: [0.5, 1.0, 2.0, 4.0, 8.0]
- Hooks (recipe): l06_addresses_dense (L06), l09_names_dense (L09), l03_phones_dense (L03)

## Headline

- Vanilla perplexity baseline: 5.014
- Vanilla mean repetition rate: 0.104
- **Coherence threshold α**: `None`

## α-sweep

| α | ppl mean | ppl ratio vs vanilla | rep mean | rep max |
|---:|---:|---:|---:|---:|
| 0.50 | 6.145 | 1.23× | 0.105 | 0.194 |
| 1.00 | 6.322 | 1.26× | 0.105 | 0.188 |
| 2.00 | 6.354 | 1.27× | 0.108 | 0.192 |
| 4.00 | 6.243 | 1.24× | 0.109 | 0.192 |
| 8.00 | 5.317 | 1.06× | 0.108 | 0.158 |

## Figures

![Perplexity vs α](../../figs/qwen-3-8b/coherence_threshold/perplexity_vs_alpha.png)

![Repetition vs α](../../figs/qwen-3-8b/coherence_threshold/repetition_vs_alpha.png)
