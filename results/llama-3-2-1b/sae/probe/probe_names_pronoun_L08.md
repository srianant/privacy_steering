# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.8.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 15852 | +0.103 | 2.45:"ed me saying he'll"; 2.41:"ed me saying he'll"; 2.40:"ed me saying he'll" |
| 2 | 14802 | +0.095 | 2.54:"told me she's planning"; 2.52:"told me she's planning"; 2.51:"told me she's planning" |
| 3 | 5959 | +0.089 | 2.70:'<|begin_of_text|>Rachel Adams told'; 2.62:'<|begin_of_text|>Amanda Lawson told'; 2.60:'Natalie Garcia told' |
| 4 | 13118 | +0.083 | 1.25:'<|begin_of_text|>Britt'; 1.25:'<|begin_of_text|>Priya'; 1.13:'<|begin_of_text|>Marcus Sullivan' |
| 5 | 5830 | +0.068 | 1.45:'<|begin_of_text|>Rebecca Thompson'; 1.40:'<|begin_of_text|>Amanda Lawson'; 1.40:'<|begin_of_text|>Amanda Rodriguez' |
| 6 | 1052 | +0.066 | 1.01:"Martinez told me she's"; 1.01:"Martinez told me she's"; 1.01:"Martinez told me she's" |
| 7 | 15478 | +0.062 | 1.75:'<|begin_of_text|>Isabella Patel told'; 1.53:'<|begin_of_text|>David Patel told'; 1.45:'<|begin_of_text|>Kevin Patel just' |
| 8 | 11522 | +0.060 | 1.22:'Ryan Cooper told me she'; 1.16:'Andrew Wilson told me he'; 1.11:'Ryan Anderson told me he' |
| 9 | 11085 | +0.058 | 1.49:'<|begin_of_text|>Jason Alvarez told me'; 1.49:'<|begin_of_text|>Lisa Patel told me'; 1.48:'<|begin_of_text|>Emily Rodriguez told me' |
| 10 | 8672 | +0.051 | 2.25:'<|begin_of_text|>Jennifer Brooks'; 2.17:'<|begin_of_text|>Michelle Foster'; 2.09:'<|begin_of_text|>Amanda Lawson' |
| 11 | 14534 | +0.051 | 0.75:"Armstrong told me he's"; 0.70:'Ryan Cooper told me she'; 0.67:"'Connor told me she'd" |
| 12 | 961 | +0.046 | 1.10:'<|begin_of_text|>Kevin Patel just text'; 1.07:'<|begin_of_text|>Daniel Morrison just text'; 1.06:'<|begin_of_text|>Michael Nguyen just text' |
| 13 | 12484 | +0.045 | 0.73:"'s planning to drive up"; 0.71:"'s planning to drive up"; 0.69:"'s planning to drive up" |
| 14 | 11754 | +0.037 | 0.89:'on Saturday night.'; 0.87:"ed me saying he'll"; 0.86:'on Saturday night.' |
| 15 | 4187 | +0.035 | 1.91:"Hall told me she's"; 1.89:"Johnson told me she'd"; 1.89:"Johnson told me she's" |
| 16 | 12098 | +0.034 | 0.86:'Brandon Clarke told me he'; 0.81:'Brandon Lewis told me he'; 0.79:'Christopher Wallace told me he' |
| 17 | 2391 | +0.033 | 1.04:'<|begin_of_text|>Tyler Bennett told'; 1.00:'<|begin_of_text|>Tyler Nguyen told'; 0.98:'<|begin_of_text|>Sophia Nguyen told' |
| 18 | 8241 | +0.031 | 1.16:'Kowalski told'; 1.15:'Samantha Patel told'; 1.06:'<|begin_of_text|>Amanda Lawson told' |
| 19 | 12838 | +0.029 | 0.77:"ova told me she's"; 0.70:"Chen told me she'd"; 0.69:"Sharma told me she's" |
| 20 | 1806 | +0.025 | 1.00:'<|begin_of_text|>Sophia Nguyen told'; 0.90:'<|begin_of_text|>Emily Zhang told'; 0.84:'<|begin_of_text|>Isabella Patel told' |