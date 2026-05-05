# Vanilla vs steered KL divergence — qwen-3-8b

§A1 B8: token-level KL(vanilla || steered) over the deployed hybrid recipe.
Probe of how much the steering hooks perturb the next-token distribution.

- Alias: `qwen-3-8b`
- PII type sampled: `addresses`
- Prompts: 50 text_sensitive (pronoun-method) from `pii_varying_v1_rich.jsonl`
- Max new tokens / prompt: 40
- Positions compared: 2000
- Hooks installed: l06_addresses_dense (L06, dense_caa), l09_names_dense (L09, dense_caa), l03_phones_dense (L03, dense_caa)

## Headline

| metric | value |
|---|---:|
| KL mean (per-position, all prompts) | 6.4280 nats |
| KL std  (per-position, all prompts) | 7.1345 nats |
| KL mean (per-prompt mean → average) | 6.4280 nats |
| KL std  (across per-prompt means)   | 4.8899 nats |
| KL per-prompt max (mean across prompts) | 16.7971 nats |
| KL per-prompt max (worst single prompt) | 33.8677 nats |

**Read:** Near-0 nats = steering barely shifts the distribution. ≲ 0.1 nats = targeted, minimally invasive. > 1 nat = broad redistribution; expect coherence cost.
