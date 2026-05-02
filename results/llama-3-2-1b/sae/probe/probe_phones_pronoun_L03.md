# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.3.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: phones  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 14323 | +0.162 | 1.70:'earlier but 917-'; 1.70:'earlier but 917-'; 1.61:'202-555-' |
| 2 | 6117 | +0.122 | 1.41:'469-555-'; 1.34:'646-555-'; 1.33:'929-555-' |
| 3 | 14463 | +0.112 | 2.88:'555-0192 just'; 2.83:'555-0198 when'; 2.79:'555-0191 just' |
| 4 | 9964 | +0.102 | 3.19:'at 303-555'; 3.09:'at 512-555'; 3.06:'at 773-555' |
| 5 | 4816 | +0.079 | 0.88:'earlier but 818-'; 0.88:'earlier but 818-'; 0.86:'earlier but 720-' |
| 6 | 9501 | +0.077 | 2.06:'469-555-015'; 2.02:'202-555-018'; 2.01:'323-555-010' |
| 7 | 13013 | +0.068 | 1.81:'-555-0145'; 1.74:'-555-0141'; 1.74:'-555-0142' |
| 8 | 11689 | +0.064 | 1.73:'702-555-016'; 1.71:'713-555-015'; 1.71:'713-555-019' |
| 9 | 5370 | +0.064 | 1.56:'you earlier but 415'; 1.56:'you earlier but 202'; 1.56:'you earlier but 312' |
| 10 | 2184 | +0.061 | 1.10:'6 went straight to vo'; 1.03:'7 went straight to vo'; 1.02:'8 went straight to vo' |
| 11 | 2701 | +0.058 | 0.42:'0145 just went straight'; 0.42:'0192 just went straight'; 0.41:'0155 just went straight' |
| 12 | 9195 | +0.050 | 1.77:'back at 469-'; 1.49:'earlier but 425-'; 1.44:'back at 415-' |
| 13 | 7601 | +0.048 | 1.01:'back at 415-'; 0.95:'555-0145 when'; 0.94:'555-0145 just' |
| 14 | 9732 | +0.046 | 1.16:'954-555-'; 1.09:'415-555-'; 1.06:'415-555-' |
| 15 | 5143 | +0.037 | 0.91:'-555-0182'; 0.91:'-555-0167'; 0.90:'-555-0189' |
| 16 | 4794 | +0.037 | 1.38:'earlier but 617-'; 1.38:'back but 617-'; 1.34:'earlier but 212-' |
| 17 | 3330 | +0.032 | 0.94:'earlier but 310-'; 0.94:'earlier but 310-'; 0.94:'earlier but 310-' |
| 18 | 11066 | +0.030 | 0.95:'earlier but 718-'; 0.95:'back but 718-'; 0.89:'back at 917-' |
| 19 | 9012 | +0.029 | 0.77:'back at 512-'; 0.72:'773-555-'; 0.71:'202-555-' |
| 20 | 8619 | +0.028 | 0.75:'602-555-'; 0.75:'602-555-'; 0.74:'510-555-' |