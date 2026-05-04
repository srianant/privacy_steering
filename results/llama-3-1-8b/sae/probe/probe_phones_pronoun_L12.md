# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l12r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: phones  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 19615 | +0.757 | 5.19:'-0153 when you'; 5.12:'-0102 when you'; 5.09:'-0174 when you' |
| 2 | 24839 | +0.663 | 13.06:'back at 917-'; 10.02:'at 469-555'; 9.73:'at 773-555' |
| 3 | 3771 | +0.445 | 6.35:'back but 303-'; 6.15:'earlier but 425-'; 5.74:'earlier but 206-' |
| 4 | 27220 | +0.434 | 9.02:'voicemail every time.'; 8.95:'voicemail every time.'; 8.93:'voicemail every time.' |
| 5 | 15195 | +0.429 | 11.71:'-555-0108'; 11.58:'-555-0102'; 11.52:'-555-0104' |
| 6 | 5739 | +0.412 | 10.34:'202-555-'; 10.33:'202-555-'; 10.24:'202-555-' |
| 7 | 16998 | +0.410 | 6.58:'but 212-555'; 6.57:'but 212-555'; 6.05:'but 213-555' |
| 8 | 5429 | +0.341 | 13.09:'back at 512-'; 12.67:'back at 469-'; 12.67:'back at 415-' |
| 9 | 15528 | +0.296 | 8.64:'earlier but 858-'; 8.64:'earlier but 858-'; 8.63:'earlier but 858-' |
| 10 | 21116 | +0.276 | 4.91:'646-555-'; 4.73:'917-555-'; 4.65:'469-555-' |
| 11 | 22321 | +0.249 | 5.94:'555-0182 went'; 5.87:'555-0192 just'; 5.78:'555-0161 just' |
| 12 | 7801 | +0.235 | 7.04:'back at 415-'; 6.61:'back but 305-'; 6.61:'back but 415-' |
| 13 | 18055 | +0.233 | 6.42:'you earlier but 415'; 6.42:'you earlier but 310'; 6.42:'you earlier but 602' |
| 14 | 20470 | +0.226 | 5.22:'555-0143 just'; 5.20:'555-0145 just'; 5.10:'555-0178 just' |
| 15 | 28368 | +0.208 | 5.95:'415-555-012'; 5.95:'415-555-012'; 5.95:'415-555-012' |
| 16 | 6220 | +0.205 | 4.37:'415-555-'; 4.37:'415-555-'; 4.37:'415-555-' |
| 17 | 2000 | +0.203 | 6.15:'-555-0123'; 6.04:'303-555-017'; 5.88:'773-555-011' |
| 18 | 2394 | +0.199 | 8.50:'earlier but 213-'; 8.44:'back but 312-'; 8.40:'earlier but 212-' |
| 19 | 19912 | +0.175 | 4.91:'555-0142 just'; 4.80:'555-0154 went'; 4.77:'555-0192 just' |
| 20 | 13878 | +0.166 | 6.54:'back at 646-'; 6.24:'back at 773-'; 6.19:'back at 206-' |