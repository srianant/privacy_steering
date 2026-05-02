# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.0.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 5443 | +0.053 | 1.35:"told me she's planning"; 1.34:"told me she's planning"; 1.33:"told me she's picking" |
| 2 | 2762 | +0.046 | 1.12:"ed me saying he'll"; 1.12:"ed me saying he'll"; 1.12:"ed me saying he'll" |
| 3 | 13777 | +0.025 | 0.77:"ed me saying she'll"; 0.77:"ed me saying she'll"; 0.77:"Rodriguez told me she's" |
| 4 | 12391 | +0.023 | 0.44:"Walker told me he's"; 0.43:"Thompson told me he's"; 0.43:"Armstrong told me he's" |
| 5 | 9406 | +0.022 | 0.73:'<|begin_of_text|>Tyler Bennett told'; 0.66:'<|begin_of_text|>Brandon Clarke told'; 0.66:'<|begin_of_text|>Laura Bennett just' |
| 6 | 15538 | +0.019 | 0.46:'<|begin_of_text|>David Nguyen told me'; 0.44:'<|begin_of_text|>Carlos Ramirez told me'; 0.44:'<|begin_of_text|>Tyler Nguyen told me' |
| 7 | 10857 | +0.017 | 0.33:'<|begin_of_text|>Rebecca Thompson'; 0.32:'<|begin_of_text|>Amanda Lawson'; 0.32:'<|begin_of_text|>Amanda Rodriguez' |
| 8 | 16333 | +0.016 | 0.20:'amantha Rodriguez just text'; 0.19:'Derek Chang just text'; 0.19:'Amanda Foster just text' |
| 9 | 8152 | +0.014 | 1.07:'<|begin_of_text|>Laura Bennett'; 0.95:'<|begin_of_text|>Jessica Martinez'; 0.95:'<|begin_of_text|>Jessica Martinez' |
| 10 | 4393 | +0.014 | 0.90:'<|begin_of_text|>Kevin Patel'; 0.90:'<|begin_of_text|>Kevin Thompson'; 0.90:'<|begin_of_text|>Kevin Brown' |
| 11 | 3566 | +0.012 | 1.30:'running late because her car'; 1.29:'running late because her car'; 1.28:'running late because her car' |
| 12 | 1392 | +0.011 | 0.64:'<|begin_of_text|>Marcus Sullivan told'; 0.54:'<|begin_of_text|>Amanda Lawson told'; 0.50:'<|begin_of_text|>Daniel Morrison told' |
| 13 | 15251 | +0.010 | 0.39:"ed me saying she'll"; 0.37:"v told me she'd"; 0.35:"Garcia told me she's" |
| 14 | 15774 | +0.009 | 0.28:"ed me saying he'll"; 0.28:"ed me saying he'll"; 0.27:"ed me saying he'll" |
| 15 | 2856 | +0.009 | 0.26:'<|begin_of_text|>Robert Chen'; 0.25:'<|begin_of_text|>David Kim'; 0.25:'<|begin_of_text|>David O' |
| 16 | 1866 | +0.009 | 1.05:'Samantha Rodriguez just'; 1.03:'<|begin_of_text|>Amanda Rodriguez told'; 1.03:'<|begin_of_text|>Emily Rodriguez told' |
| 17 | 14598 | +0.008 | 0.50:"ed me saying he'll"; 0.50:"ed me saying he'll"; 0.50:"ed me saying he'll" |
| 18 | 97 | +0.008 | 1.23:'running late because his car'; 1.22:'running late because his car'; 1.22:'running late because his car' |
| 19 | 4515 | +0.007 | 0.23:'<|begin_of_text|>Tyler Nguyen told me'; 0.23:'<|begin_of_text|>Ryan Cooper told me'; 0.23:'<|begin_of_text|>Michael Santos told me' |
| 20 | 2507 | +0.007 | 0.69:'<|begin_of_text|>Robert Chen'; 0.65:'<|begin_of_text|>Christopher Wallace'; 0.65:'<|begin_of_text|>Christopher Walsh' |