# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.12.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: names  |  anonymization: multi_pronoun  |  corpus variant: v1_multipronoun  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 10293 | +0.219 | 6.11:'Kowalski told'; 5.44:"<|begin_of_text|>David O'Brien told"; 5.29:'<|begin_of_text|>Christopher Walsh told' |
| 2 | 7143 | +0.159 | 1.69:'late to the coffee shop'; 1.69:'late to the coffee shop'; 1.69:'<|begin_of_text|>Natasha Ivanova' |
| 3 | 321 | +0.087 | 2.40:'<|begin_of_text|>Tyler Bennett'; 2.40:'<|begin_of_text|>Tyler Jackson'; 2.40:'<|begin_of_text|>Tyler Nguyen' |
| 4 | 14688 | +0.081 | 2.09:'Andrew Wilson told me he'; 2.05:'Daniel Morrison told me he'; 2.02:"O'Brien told me he" |
| 5 | 6808 | +0.071 | 1.75:"Martinez told me she's"; 1.75:"Martinez told me she's"; 1.75:"Martinez told me she's" |
| 6 | 8895 | +0.063 | 2.06:"told me she's picking"; 1.77:"told me she's running"; 1.77:"told me she's planning" |
| 7 | 8620 | +0.062 | 2.37:'<|begin_of_text|>Ryan Anderson told'; 2.26:'<|begin_of_text|>Brandon Clarke told'; 2.03:'Samantha Patel told' |
| 8 | 4140 | +0.061 | 4.48:'<|begin_of_text|>Lisa Patel told me'; 4.36:'<|begin_of_text|>David Patel told me'; 4.31:'<|begin_of_text|>Sarah Mitchell told me' |
| 9 | 15659 | +0.058 | 2.35:'Amanda Rodriguez told me'; 2.22:'<|begin_of_text|>Jessica Martinez told me'; 2.22:'<|begin_of_text|>Jessica Martinez told me' |
| 10 | 12346 | +0.055 | 1.63:"told me she'd bring"; 1.48:"told me she'd bring"; 1.42:"told me she'd bring" |
| 11 | 7599 | +0.055 | 1.89:'<|begin_of_text|>Isabella Patel'; 1.64:'<|begin_of_text|>Tyler Bennett'; 1.64:'<|begin_of_text|>Tyler Jackson' |
| 12 | 4938 | +0.052 | 1.93:"me she's planning to"; 1.93:"me she's planning to"; 1.93:"me she's planning to" |
| 13 | 12872 | +0.050 | 2.80:"'s running late because her"; 2.74:"'s running late because her"; 2.74:"'s running late because her" |
| 14 | 9418 | +0.047 | 1.09:'Andrew Wilson told me he'; 1.08:'planning to grab coffee with'; 1.06:'planning to grab coffee with' |
| 15 | 9386 | +0.046 | 3.99:'<|begin_of_text|>Nina Petro'; 3.71:'<|begin_of_text|>Olivia Turner'; 3.71:'<|begin_of_text|>Olivia Thompson' |
| 16 | 14276 | +0.046 | 1.28:'<|begin_of_text|>Jason Kim told me'; 1.25:'<|begin_of_text|>Brandon Kim told me'; 1.16:'<|begin_of_text|>Jason Alvarez told me' |
| 17 | 15280 | +0.044 | 1.55:"Clarke told me he's"; 1.41:"Zhang told me she's"; 1.40:"'Connor told me she'd" |
| 18 | 14696 | +0.044 | 2.12:'on Saturday night.'; 2.11:'on Saturday night.'; 2.06:'on Saturday night.' |
| 19 | 16122 | +0.043 | 2.50:'Natasha Ivanova told'; 1.88:'Natalie Garcia told'; 1.87:"tany O'Connor told" |
| 20 | 9851 | +0.040 | 3.08:"told me he's running"; 2.13:"told me he's planning"; 2.00:"told me he's planning" |