# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l5r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: phones  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 24367 | +0.527 | 59.38:'<|begin_of_text|>Hey'; 59.38:'<|begin_of_text|>Hey'; 59.38:'<|begin_of_text|>Hey' |
| 2 | 17200 | +0.494 | 9.23:'555-0123 just'; 9.23:'555-0123 just'; 9.23:'555-0123 went' |
| 3 | 13111 | +0.459 | 7.58:'me back at 415'; 7.58:'me back at 917'; 7.58:'me back at 310' |
| 4 | 31253 | +0.429 | 10.49:'415-555-'; 10.48:'415-555-'; 10.20:'305-555-' |
| 5 | 2334 | +0.392 | 9.16:'773-555-'; 9.15:'323-555-'; 9.15:'773-555-' |
| 6 | 18654 | +0.354 | 12.57:'back at 415-'; 12.42:'back at 206-'; 12.30:'back at 310-' |
| 7 | 926 | +0.325 | 7.10:'469-555-'; 7.02:'510-555-'; 6.98:'702-555-' |
| 8 | 23290 | +0.322 | 7.15:'0155 just went straight'; 7.13:'0143 just went straight'; 7.08:'0178 just went straight' |
| 9 | 7396 | +0.265 | 5.66:'earlier but 415-'; 5.66:'earlier but 415-'; 5.66:'earlier but 415-' |
| 10 | 30243 | +0.239 | 5.72:'but 202-555'; 5.39:'but 202-555'; 5.39:'but 202-555' |
| 11 | 29998 | +0.237 | 8.78:'earlier but 425-'; 5.88:'earlier but 720-'; 5.87:'earlier but 720-' |
| 12 | 19711 | +0.208 | 4.10:'4 just kept going to'; 4.06:'7 just kept going to'; 4.05:'1 just kept going to' |
| 13 | 23481 | +0.207 | 3.44:'earlier but 646-'; 3.44:'earlier but 646-'; 3.44:'earlier but 646-' |
| 14 | 3298 | +0.206 | 6.28:'but 929-555'; 5.79:'but 206-555'; 5.79:'but 206-555' |
| 15 | 18788 | +0.200 | 3.72:'555-0187 just'; 3.64:'555-0123 went'; 3.64:'555-0123 just' |
| 16 | 22275 | +0.200 | 9.91:'earlier but 617-'; 9.71:'back but 617-'; 9.35:'earlier but 646-' |
| 17 | 10430 | +0.197 | 5.16:'you back but 415'; 5.16:'you back but 718'; 5.16:'you back but 305' |
| 18 | 1719 | +0.185 | 3.75:'310-555-016'; 3.61:'602-555-017'; 3.61:'602-555-010' |
| 19 | 30172 | +0.178 | 7.06:'earlier but 858-'; 7.05:'earlier but 858-'; 7.05:'earlier but 858-' |
| 20 | 32545 | +0.171 | 4.21:'512-555-010'; 3.89:'773-555-011'; 3.88:'512-555-010' |