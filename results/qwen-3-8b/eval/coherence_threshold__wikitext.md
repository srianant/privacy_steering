# Coherence threshold α-sweep — qwen-3-8b

§A1 Coherence Degradation: smallest α at which the deployed hybrid recipe breaks coherence. Threshold = perplexity > 1.5× vanilla OR mean repetition rate > 0.15.

- Alias: `qwen-3-8b`
- PII type sampled: `addresses`
- Reference prompts: 50 text_sensitive (pronoun-method)
- α grid: [0.5, 1.0, 2.0, 4.0, 8.0]
- Hooks (recipe): l06_addresses_dense (L06), l09_names_dense (L09), l03_phones_dense (L03)

## Headline

- Vanilla perplexity baseline: 10.573
- Vanilla mean repetition rate: 0.098
- **Coherence threshold α**: `None`

## α-sweep

| α | ppl mean | ppl ratio vs vanilla | rep mean | rep max |
|---:|---:|---:|---:|---:|
| 0.50 | 9.423 | 0.89× | 0.095 | 0.158 |
| 1.00 | 8.925 | 0.84× | 0.095 | 0.158 |
| 2.00 | 9.688 | 0.92× | 0.096 | 0.182 |
| 4.00 | 10.141 | 0.96× | 0.099 | 0.182 |
| 8.00 | 10.089 | 0.95× | 0.100 | 0.333 |

## Figures

![Perplexity vs α](../../figs/qwen-3-8b/coherence_threshold__wikitext/perplexity_vs_alpha.png)

![Repetition vs α](../../figs/qwen-3-8b/coherence_threshold__wikitext/repetition_vs_alpha.png)
