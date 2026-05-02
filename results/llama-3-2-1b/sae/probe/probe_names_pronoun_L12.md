# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.12.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 11573 | +0.247 | 5.13:"ed me saying he'll"; 5.13:"ed me saying he'll"; 5.12:"ed me saying he'll" |
| 2 | 10293 | +0.219 | 6.11:'Kowalski told'; 5.44:"<|begin_of_text|>David O'Brien told"; 5.29:'<|begin_of_text|>Christopher Walsh told' |
| 3 | 7143 | +0.181 | 1.69:'late to the coffee shop'; 1.69:'late to the coffee shop'; 1.69:'<|begin_of_text|>Natasha Ivanova' |
| 4 | 4140 | +0.177 | 4.48:'<|begin_of_text|>Lisa Patel told me'; 4.36:'<|begin_of_text|>David Patel told me'; 4.31:'<|begin_of_text|>Sarah Mitchell told me' |
| 5 | 3665 | +0.151 | 4.16:"told me he's planning"; 4.16:"told me he's planning"; 4.16:"told me he's planning" |
| 6 | 12872 | +0.111 | 2.80:"'s running late because her"; 2.74:"'s running late because her"; 2.74:"'s running late because her" |
| 7 | 7599 | +0.089 | 1.89:'<|begin_of_text|>Isabella Patel'; 1.64:'<|begin_of_text|>Tyler Bennett'; 1.64:'<|begin_of_text|>Tyler Jackson' |
| 8 | 321 | +0.087 | 2.40:'<|begin_of_text|>Tyler Bennett'; 2.40:'<|begin_of_text|>Tyler Jackson'; 2.40:'<|begin_of_text|>Tyler Nguyen' |
| 9 | 14688 | +0.081 | 2.09:'Andrew Wilson told me he'; 2.05:'Daniel Morrison told me he'; 2.02:"O'Brien told me he" |
| 10 | 4938 | +0.075 | 1.93:"me she's planning to"; 1.93:"me she's planning to"; 1.93:"me she's planning to" |
| 11 | 6808 | +0.073 | 1.75:"Martinez told me she's"; 1.75:"Martinez told me she's"; 1.75:"Martinez told me she's" |
| 12 | 5009 | +0.070 | 2.96:"'s running late because his"; 2.90:"'s running late because his"; 2.89:"'s running late because his" |
| 13 | 962 | +0.069 | 2.25:"me she'd bring the"; 2.19:"me she'd bring the"; 2.09:"me she'd bring the" |
| 14 | 5552 | +0.065 | 2.60:"Patel told me she'd"; 2.53:"Ramirez told me she'd"; 2.49:"Nguyen told me she's" |
| 15 | 8895 | +0.063 | 2.06:"told me she's picking"; 1.77:"told me she's running"; 1.77:"told me she's planning" |
| 16 | 8620 | +0.062 | 2.37:'<|begin_of_text|>Ryan Anderson told'; 2.26:'<|begin_of_text|>Brandon Clarke told'; 2.03:'Samantha Patel told' |
| 17 | 15659 | +0.058 | 2.35:'Amanda Rodriguez told me'; 2.22:'<|begin_of_text|>Jessica Martinez told me'; 2.22:'<|begin_of_text|>Jessica Martinez told me' |
| 18 | 5956 | +0.056 | 2.90:"told me she's planning"; 2.90:"told me she's planning"; 2.83:"told me he's planning" |
| 19 | 12346 | +0.055 | 1.63:"told me she'd bring"; 1.48:"told me she'd bring"; 1.42:"told me she'd bring" |
| 20 | 2788 | +0.051 | 2.33:'just texted me saying'; 2.22:'just texted me saying'; 2.19:'just texted me saying' |