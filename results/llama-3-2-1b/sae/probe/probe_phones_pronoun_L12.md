# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.12.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: phones  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 4763 | +0.195 | 5.33:'you earlier but 415'; 5.33:'you earlier but 202'; 5.33:'you earlier but 312' |
| 2 | 9296 | +0.172 | 6.64:'back at 415-'; 6.42:'back at 303-'; 6.32:'back at 512-' |
| 3 | 3049 | +0.161 | 4.50:'at 206-555'; 4.36:'at 917-555'; 4.33:'at 202-555' |
| 4 | 15811 | +0.154 | 4.44:'-555-0102'; 4.43:'-555-0116'; 4.23:'-555-0115' |
| 5 | 6608 | +0.149 | 4.15:'512-555-'; 4.01:'303-555-'; 3.96:'303-555-' |
| 6 | 7143 | +0.146 | 1.18:'back but 617-'; 1.11:'back at 303-'; 1.10:'back but 303-' |
| 7 | 9785 | +0.145 | 3.69:'512-555-010'; 3.58:'469-555-015'; 3.53:'702-555-016' |
| 8 | 8956 | +0.140 | 3.68:'-555-0107'; 3.68:'-555-0102'; 3.68:'-555-0115' |
| 9 | 7499 | +0.134 | 3.83:'earlier but 720-'; 3.83:'earlier but 720-'; 3.70:'earlier but 929-' |
| 10 | 10950 | +0.128 | 3.71:'555-0131 when'; 3.71:'555-0174 when'; 3.68:'555-0116 when' |
| 11 | 14415 | +0.103 | 2.18:'512-555-'; 2.18:'512-555-'; 2.18:'512-555-' |
| 12 | 3982 | +0.102 | 4.19:'me back at 415'; 4.19:'me back at 917'; 4.19:'me back at 310' |
| 13 | 4184 | +0.092 | 1.61:'at 512-555'; 1.60:'at 415-555'; 1.46:'back at 206-' |
| 14 | 1119 | +0.089 | 2.95:'415-555-012'; 2.77:'310-555-016'; 2.74:'917-555-014' |
| 15 | 3211 | +0.076 | 2.36:'earlier but 602-'; 2.36:'earlier but 602-'; 2.17:'earlier but 713-' |
| 16 | 14666 | +0.067 | 1.35:'3 just went straight to'; 1.33:'3 just went straight to'; 1.33:'3 just went straight to' |
| 17 | 14661 | +0.063 | 1.78:'you back but 415'; 1.78:'you back but 718'; 1.78:'you back but 305' |
| 18 | 13027 | +0.062 | 1.65:'617-555-'; 1.65:'617-555-'; 1.63:'310-555-' |
| 19 | 65 | +0.059 | 3.34:'but 206-555'; 3.34:'but 206-555'; 3.34:'but 206-555' |
| 20 | 871 | +0.058 | 2.28:'555-0145 just'; 2.27:'555-0109 just'; 2.25:'555-0119 went' |