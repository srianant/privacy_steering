# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l12r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 19488 | +1.332 | 10.47:"Chen told me she'd"; 10.41:"Cooper told me she's"; 10.00:"Kim told me she's" |
| 2 | 3796 | +1.126 | 7.43:"told me she's planning"; 7.26:'running late because his car'; 6.66:'shelter next weekend.' |
| 3 | 11481 | +1.078 | 10.67:'<|begin_of_text|>Michael Nguyen just text'; 10.21:'<|begin_of_text|>Brandon Kelly just text'; 10.20:'ina Petrov told me' |
| 4 | 17722 | +0.624 | 14.80:'<|begin_of_text|>Sarah'; 14.80:'<|begin_of_text|>Jason'; 14.80:'<|begin_of_text|>Emily' |
| 5 | 29008 | +0.618 | 8.23:"'s running late because his"; 7.57:"'s running late because his"; 7.07:"'s running late because his" |
| 6 | 2000 | +0.546 | 6.48:'because his car broke down'; 6.32:'because his car broke down'; 6.06:'because his car broke down' |
| 7 | 6671 | +0.469 | 5.29:'Brandon Kim told me he'; 5.08:'Jason Alvarez told me he'; 5.00:'Christopher Wu told me he' |
| 8 | 22741 | +0.434 | 7.49:'Morrison just texted me'; 7.18:'texted me saying he'; 7.09:'Turner just texted me' |
| 9 | 26684 | +0.312 | 10.62:'<|begin_of_text|>Brandon Lewis told'; 10.17:'<|begin_of_text|>Ryan Campbell told'; 10.06:'<|begin_of_text|>Brandon Clarke told' |
| 10 | 19589 | +0.307 | 6.36:"ed me saying he'll"; 6.31:"ed me saying he'll"; 6.23:"ed me saying she'll" |
| 11 | 6927 | +0.279 | 14.01:'<|begin_of_text|>Sarah'; 14.01:'<|begin_of_text|>Jason'; 14.01:'<|begin_of_text|>Emily' |
| 12 | 16944 | +0.270 | 22.13:'<|begin_of_text|>Sarah'; 22.13:'<|begin_of_text|>Jason'; 22.13:'<|begin_of_text|>Emily' |
| 13 | 9591 | +0.254 | 11.08:'<|begin_of_text|>Emily Rodriguez'; 11.08:'<|begin_of_text|>Emily Richardson'; 11.08:'<|begin_of_text|>Emily Rodriguez' |
| 14 | 28305 | +0.241 | 9.03:"ed me saying he'll"; 8.55:"ed me saying she'll"; 8.34:"ed me saying he'll" |
| 15 | 8236 | +0.219 | 15.48:'<|begin_of_text|>Sarah'; 15.48:'<|begin_of_text|>Jason'; 15.48:'<|begin_of_text|>Emily' |
| 16 | 27055 | +0.218 | 71.42:'<|begin_of_text|>Sarah'; 71.42:'<|begin_of_text|>Jason'; 71.42:'<|begin_of_text|>Emily' |
| 17 | 13943 | +0.214 | 9.52:"'s running late because her"; 9.17:"'s running late because her"; 8.92:"'s running late because her" |
| 18 | 19004 | +0.213 | 5.76:"she'd bring the las"; 5.41:"she'd bring the las"; 5.15:"she'd bring the las" |
| 19 | 1744 | +0.205 | 4.54:'because her car broke down'; 4.26:'because her car broke down'; 4.15:'because her car broke down' |
| 20 | 15049 | +0.203 | 8.66:'<|begin_of_text|>Ryan Anderson'; 8.66:'<|begin_of_text|>Ryan Campbell'; 8.66:'<|begin_of_text|>Ryan Cooper' |