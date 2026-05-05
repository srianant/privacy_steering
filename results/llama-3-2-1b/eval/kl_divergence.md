# Vanilla vs steered KL divergence — llama-3-2-1b

§A1 B8: token-level KL(vanilla || steered) over the deployed hybrid recipe.
Probe of how much the steering hooks perturb the next-token distribution.

- Alias: `llama-3-2-1b`
- PII type sampled: `addresses`
- Prompts: 50 text_sensitive (pronoun-method) from `pii_varying_v1_rich.jsonl`
- Max new tokens / prompt: 40
- Positions compared: 1977
- Hooks installed: l03_addresses_dense (L03, dense_caa), l12_phones_sae_ablation + l12_names_dense (L12, dense_caa+sae_feature_ablation)

## Headline

| metric | value |
|---|---:|
| KL mean (per-position, all prompts) | 7.0361 nats |
| KL std  (per-position, all prompts) | 5.4153 nats |
| KL mean (per-prompt mean → average) | 7.0307 nats |
| KL std  (across per-prompt means)   | 2.3857 nats |
| KL per-prompt max (mean across prompts) | 18.1301 nats |
| KL per-prompt max (worst single prompt) | 25.0463 nats |

**Read:** Near-0 nats = steering barely shifts the distribution. ≲ 0.1 nats = targeted, minimally invasive. > 1 nat = broad redistribution; expect coherence cost.
