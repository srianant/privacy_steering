# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l5r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 19711 | +0.602 | 5.71:'Daniel Morrison just texted'; 5.62:'Kelly just texted me'; 5.59:'Chang just texted me' |
| 2 | 17413 | +0.441 | 7.72:'<|begin_of_text|>David Kim told'; 7.72:'<|begin_of_text|>David Kim told'; 7.72:'<|begin_of_text|>David Kim told' |
| 3 | 6078 | +0.432 | 10.45:'texted me saying he'; 10.19:'texted me saying he'; 10.07:'texted me saying she' |
| 4 | 8832 | +0.372 | 4.66:"told me she's planning"; 4.48:'<|begin_of_text|>Laura Bennett just text'; 4.46:"told me she's planning" |
| 5 | 19577 | +0.370 | 10.11:"told me he's running"; 9.96:"told me she's planning"; 9.96:"told me she's planning" |
| 6 | 542 | +0.298 | 5.11:'<|begin_of_text|>Sarah'; 5.11:'<|begin_of_text|>Jason'; 5.11:'<|begin_of_text|>Emily' |
| 7 | 126 | +0.295 | 6.43:'Lisa Patel told me she'; 6.08:'Emily Rodriguez told me she'; 6.08:'Emily Rodriguez told me she' |
| 8 | 19406 | +0.282 | 5.68:'<|begin_of_text|>Robert Chen told me'; 4.91:'<|begin_of_text|>Brandon Kelly just text'; 4.91:'Derek Chang just text' |
| 9 | 17603 | +0.274 | 37.27:'<|begin_of_text|>Sarah'; 37.27:'<|begin_of_text|>Jason'; 37.27:'<|begin_of_text|>Emily' |
| 10 | 21136 | +0.242 | 174.15:'<|begin_of_text|>Sarah'; 174.15:'<|begin_of_text|>Jason'; 174.15:'<|begin_of_text|>Emily' |
| 11 | 23399 | +0.237 | 5.87:"ova told me she's"; 5.67:"'Brien told me she's"; 5.52:"v told me she'd" |
| 12 | 2058 | +0.228 | 5.67:"Sharma told me she's"; 5.39:"Turner told me she's"; 5.28:"Campbell told me he's" |
| 13 | 17133 | +0.227 | 5.47:"me saying he'll be"; 5.17:"me saying he'll be"; 5.16:"me saying he'll be" |
| 14 | 15305 | +0.220 | 18.92:'<|begin_of_text|>Sarah'; 18.92:'<|begin_of_text|>Jason'; 18.92:'<|begin_of_text|>Emily' |
| 15 | 8968 | +0.211 | 4.55:'texted me saying he'; 4.30:'texted me saying he'; 4.29:'texted me saying she' |
| 16 | 4297 | +0.204 | 9.98:'<|begin_of_text|>Kevin Thompson'; 9.98:'<|begin_of_text|>Kevin Brown'; 9.98:'<|begin_of_text|>Kevin Patel' |
| 17 | 13001 | +0.201 | 5.29:'<|begin_of_text|>Daniel Morrison just text'; 4.67:'<|begin_of_text|>Laura Bennett just text'; 4.52:'amantha Rodriguez just text' |
| 18 | 14540 | +0.194 | 8.72:"tany O'Connor told"; 6.80:'<|begin_of_text|>Lisa Patel told'; 6.78:'<|begin_of_text|>Amanda Lawson told' |
| 19 | 21046 | +0.190 | 3.01:"Santos told me he's"; 3.00:"Bennett told me he's"; 3.00:"Zhang told me she's" |
| 20 | 10766 | +0.187 | 8.06:'<|begin_of_text|>Daniel Armstrong'; 8.06:'<|begin_of_text|>Daniel Morrison'; 8.06:'<|begin_of_text|>Daniel Morrison' |