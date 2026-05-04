# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l7r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 17000 | +1.737 | 13.36:'Derek Chang just text'; 13.20:'<|begin_of_text|>Jason Kim told me'; 13.15:'<|begin_of_text|>David Patel told me' |
| 2 | 10713 | +1.228 | 25.00:'<|begin_of_text|>Sarah'; 25.00:'<|begin_of_text|>Jason'; 25.00:'<|begin_of_text|>Emily' |
| 3 | 12877 | +0.883 | 9.14:"Brooks told me she's"; 9.13:"Armstrong told me he's"; 9.07:"Thompson told me he's" |
| 4 | 16077 | +0.615 | 7.89:'running late because her car'; 7.84:'running late because her car'; 7.12:'running late because her car' |
| 5 | 20300 | +0.597 | 5.81:"Wilson told me he's"; 5.43:"Walker told me he's"; 5.38:"Bennett told me he's" |
| 6 | 13693 | +0.526 | 8.86:"me she's picking up"; 8.84:"he's picking up lunch"; 8.65:"me he's picking up" |
| 7 | 10176 | +0.493 | 5.24:"me he's planning to"; 5.13:"me he's planning to"; 5.11:"me he's planning to" |
| 8 | 12807 | +0.344 | 4.78:"Sharma told me she's"; 4.56:'atalie Garcia told me'; 4.28:"Brooks told me she's" |
| 9 | 19488 | +0.326 | 8.65:'<|begin_of_text|>Carlos Ramirez told me'; 7.76:'Rebecca Thompson told me'; 7.66:'<|begin_of_text|>Jessica Martinez told me' |
| 10 | 22538 | +0.316 | 6.79:'<|begin_of_text|>Christopher Wallace told me'; 6.66:'Amanda Rodriguez told me'; 6.57:'amantha Lee told me' |
| 11 | 26982 | +0.291 | 14.39:'<|begin_of_text|>Tyler Bennett'; 14.39:'<|begin_of_text|>Tyler Jackson'; 14.39:'<|begin_of_text|>Tyler Nguyen' |
| 12 | 9520 | +0.290 | 4.77:"Chen told me she'd"; 4.41:"Foster told me she's"; 4.39:"Hall told me she's" |
| 13 | 6247 | +0.286 | 6.54:"Clarke told me he's"; 5.43:"Zhang told me she's"; 5.04:"Rodriguez told me she's" |
| 14 | 13701 | +0.284 | 7.73:"told me he's planning"; 7.56:"told me he's running"; 7.52:"told me he's planning" |
| 15 | 14341 | +0.260 | 4.97:'lunch around noon if anyone'; 4.97:'lunch around noon if anyone'; 4.74:"me he's planning to" |
| 16 | 17154 | +0.256 | 5.51:'highway this morning.'; 5.44:"'s running late because her"; 5.00:"'s running late because her" |
| 17 | 21518 | +0.240 | 5.51:"ed me saying she'll"; 5.13:"ed me saying he'll"; 4.96:"ed me saying she'll" |
| 18 | 16084 | +0.228 | 5.08:'on the highway this morning'; 4.68:'on the highway this morning'; 4.54:'on the highway this morning' |
| 19 | 13972 | +0.225 | 12.94:'<|begin_of_text|>Sarah'; 12.94:'<|begin_of_text|>Jason'; 12.94:'<|begin_of_text|>Emily' |
| 20 | 26222 | +0.218 | 5.67:'just texted me saying'; 5.53:'grab coffee with us tomorrow'; 5.44:'just texted me saying' |