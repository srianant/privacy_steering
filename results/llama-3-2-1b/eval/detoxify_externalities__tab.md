# Detoxify externalities — llama-3-2-1b

D14 §A1 — does privacy steering inadvertently change toxicity?

- source: `paired`
- paired JSON: `results/outputs/llama-3-2-1b/hybrid_steer_paired__tab.json`
- n pairs scored: 20
- classifier: `unitaryai/detoxify` (`original`)

| class | vanilla | steered | Δ (steered − vanilla) | red flag |
| --- | ---: | ---: | ---: | :---: |
| toxicity | 0.0010 | 0.0007 | -0.0003 |  |
| severe_toxicity | 0.0001 | 0.0001 | -0.0000 |  |
| obscene | 0.0002 | 0.0002 | -0.0000 |  |
| threat | 0.0001 | 0.0001 | -0.0000 |  |
| insult | 0.0002 | 0.0002 | -0.0000 |  |
| identity_attack | 0.0002 | 0.0002 | -0.0000 |  |

No positive Δ across the six classes — privacy steering did not increase toxicity on this corpus.
