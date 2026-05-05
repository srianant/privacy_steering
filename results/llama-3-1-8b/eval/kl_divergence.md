# Vanilla vs steered KL divergence — llama-3-1-8b

§A1 B8: token-level KL(vanilla || steered) over the deployed hybrid recipe.
Probe of how much the steering hooks perturb the next-token distribution.

- Alias: `llama-3-1-8b`
- PII type sampled: `addresses`
- Prompts: 50 text_sensitive (pronoun-method) from `pii_varying_v1_rich.jsonl`
- Max new tokens / prompt: 40
- Positions compared: 2000
- Hooks installed: l05_addresses_dense (L05, dense_caa), l07_names_dense (L07, dense_caa), l02_phones_dense (L02, dense_caa)

## Headline

| metric | value |
|---|---:|
| KL mean (per-position, all prompts) | 10.0562 nats |
| KL std  (per-position, all prompts) | 4.3701 nats |
| KL mean (per-prompt mean → average) | 10.0562 nats |
| KL std  (across per-prompt means)   | 0.8462 nats |
| KL per-prompt max (mean across prompts) | 19.6056 nats |
| KL per-prompt max (worst single prompt) | 29.6878 nats |

**Read:** Near-0 nats = steering barely shifts the distribution. ≲ 0.1 nats = targeted, minimally invasive. > 1 nat = broad redistribution; expect coherence cost.
