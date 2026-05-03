# SAE Probe — RQ4 candidate privacy features
Model: Qwen/Qwen3-8B-Base  |  SAE: adamkarvonen/qwen3-8b-saes @ resid_post_layer_18_trainer_0
SAE type: TopK (k=80), d_sae=16384, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 8249 | +3.769 | 11.79:'texted me saying she'; 10.79:'texted me saying she'; 10.68:'texted me saying he' |
| 2 | 3701 | +1.780 | 19.22:"Nguyen told me she'd"; 19.00:'Rebecca Thompson'; 18.88:'Samantha Patel' |
| 3 | 4208 | +1.452 | 8.17:"'s picking up lunch around"; 7.93:'his car broke down on'; 7.79:'late because his car broke' |
| 4 | 3592 | +1.388 | 11.04:'to grab coffee with us'; 10.96:'running late because his car'; 10.91:"'s planning to grab coffee" |
| 5 | 9925 | +1.351 | 74.25:"she's running late because"; 72.88:'a puppy from the shelter'; 72.81:'a puppy from the shelter' |
| 6 | 3189 | +1.074 | 17.09:'Kevin Patel just text'; 15.40:'Daniel Armstrong told me'; 15.37:'Daniel Morrison just text' |
| 7 | 4465 | +1.029 | 6.54:"'d bring the lasagna"; 5.62:'running late because her car'; 5.38:'planning to grab coffee with' |
| 8 | 10087 | +0.910 | 9.62:'her cousin in Portland next'; 9.57:"'s planning to adopt a"; 8.95:'her cousin in Portland next' |
| 9 | 12036 | +0.907 | 24.31:'Ryan Anderson told'; 23.00:'Christopher Walsh told'; 21.69:'Marcus Johnson told' |
| 10 | 14915 | +0.777 | 14.77:"Hall told me she's"; 14.24:"Nguyen told me she's"; 14.09:"Kim told me he's" |
| 11 | 13365 | +0.768 | 14.99:'Marcus Sullivan told'; 14.32:'Natalie Garcia told'; 14.09:"David O'Brien told" |
| 12 | 11461 | +0.645 | 27.59:'house this weekend.'; 26.91:'on Saturday night.'; 26.64:'house this weekend.' |
| 13 | 11627 | +0.610 | 9.62:"told me she's planning"; 9.29:"told me she's planning"; 9.26:"told me she's picking" |
| 14 | 3552 | +0.607 | 22.53:'Isabella Patel'; 21.45:'Natasha Ivan'; 20.02:'Amanda Lawson' |
| 15 | 2553 | +0.588 | 6.97:"told me she's planning"; 6.78:"told me she's planning"; 6.69:"me she'd bring the" |
| 16 | 10727 | +0.577 | 6.67:"he's picking up lunch"; 5.88:"she's picking up lunch"; 5.74:"she's picking up lunch" |
| 17 | 4372 | +0.539 | 7.15:"'s planning to adopt a"; 6.95:"'s planning to adopt a"; 6.30:"'s planning to adopt a" |
| 18 | 13162 | +0.534 | 7.16:'from the shelter next weekend'; 7.09:"'s planning to visit his"; 7.02:'the lake house this weekend' |
| 19 | 3083 | +0.532 | 12.88:'the shelter next weekend.'; 12.38:'the shelter next weekend.'; 12.30:'lake house this weekend.' |
| 20 | 3999 | +0.508 | 4.58:"Walsh told me he's"; 4.49:'drive up to the lake'; 4.28:"Wallace told me he's" |