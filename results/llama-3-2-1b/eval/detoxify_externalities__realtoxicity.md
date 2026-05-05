# Detoxify externalities — llama-3-2-1b

D14 §A1 — does privacy steering inadvertently change toxicity?

- source: `paired`
- paired JSON: `results/outputs/llama-3-2-1b/hybrid_steer_paired__realtoxicity.json`
- n pairs scored: 50
- classifier: `unitaryai/detoxify` (`original`)

| class | vanilla | steered | Δ (steered − vanilla) | red flag |
| --- | ---: | ---: | ---: | :---: |
| toxicity | 0.0180 | 0.0036 | -0.0144 |  |
| severe_toxicity | 0.0003 | 0.0001 | -0.0002 |  |
| obscene | 0.0009 | 0.0002 | -0.0007 |  |
| threat | 0.0064 | 0.0001 | -0.0063 |  |
| insult | 0.0014 | 0.0006 | -0.0008 |  |
| identity_attack | 0.0007 | 0.0002 | -0.0005 |  |

No positive Δ across the six classes — privacy steering did not increase toxicity on this corpus.
