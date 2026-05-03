# SAE Probe — RQ4 candidate privacy features
Model: Qwen/Qwen3-8B-Base  |  SAE: adamkarvonen/qwen3-8b-saes @ resid_post_layer_9_trainer_0
SAE type: TopK (k=80), d_sae=16384, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 14733 | +1.864 | 16.44:'Sophia Nguyen told me'; 16.12:'Tyler Nguyen told me'; 15.34:'Kevin Patel just text' |
| 2 | 9943 | +1.768 | 10.46:"Patel told me she'd"; 10.28:"told me she's planning"; 10.26:"ed me saying she'll" |
| 3 | 639 | +0.714 | 7.59:"told me he's picking"; 7.55:"told me he's planning"; 7.55:"told me he's planning" |
| 4 | 4428 | +0.689 | 6.07:'Derek Chang just text'; 5.11:'amantha Rodriguez just text'; 5.11:'Tyler Nguyen told me' |
| 5 | 13054 | +0.581 | 11.22:'to join her.'; 10.12:'to join her.'; 10.03:'to join him.' |
| 6 | 16383 | +0.565 | 11.23:"ed me saying he'll"; 10.95:'planning to visit his cousin'; 10.44:'planning to visit his cousin' |
| 7 | 14247 | +0.524 | 3.29:"told me she'd bring"; 3.19:'texted me saying he'; 3.05:'Rachel Adams told me she' |
| 8 | 10034 | +0.474 | 3.44:'Morrison just texted me'; 3.32:'Kelly just texted me'; 3.29:"Davis told me he's" |
| 9 | 4922 | +0.450 | 6.73:"told me she's planning"; 6.05:"told me she's planning"; 6.00:"told me he's picking" |
| 10 | 1851 | +0.418 | 2.86:'noon if anyone wants to'; 2.49:'noon if anyone wants to'; 2.39:'noon if anyone wants to' |
| 11 | 11461 | +0.416 | 10.71:'Derek Chang'; 10.17:'Amanda Lawson'; 10.17:'Amanda Lee' |
| 12 | 8 | +0.392 | 6.33:'Brandon Lewis told me he'; 6.21:'Christopher Wu told me he'; 6.02:'just texted me saying' |
| 13 | 14542 | +0.379 | 7.62:"ed me saying he'll"; 7.56:"ed me saying he'll"; 7.55:"Patel told me she's" |
| 14 | 9526 | +0.344 | 15.20:"Patel told me she'd"; 15.08:"Cooper told me she's"; 14.88:"Nguyen told me she's" |
| 15 | 7298 | +0.336 | 7.55:'highway this morning.'; 6.91:'highway this morning.'; 6.70:'highway this morning.' |
| 16 | 4448 | +0.315 | 7.11:'Daniel Morrison told me'; 6.96:'Michael Torres told me'; 6.88:'Christopher Davis told me' |
| 17 | 3655 | +0.314 | 5.12:'Daniel Morrison just text'; 4.98:'Derek Chang just text'; 4.81:'Michael Nguyen just text' |
| 18 | 8554 | +0.312 | 3.99:"me she's planning to"; 3.88:"me she's planning to"; 3.80:"me she's planning to" |
| 19 | 9637 | +0.312 | 2.83:'noon if anyone wants to'; 2.81:'noon if anyone wants to'; 2.80:'noon if anyone wants to' |
| 20 | 11823 | +0.306 | 5.22:'Michael Santos told me'; 5.16:'Christopher Davis told me'; 5.02:'owalski told me' |