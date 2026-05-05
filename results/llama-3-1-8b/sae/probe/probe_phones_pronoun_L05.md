# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l5r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: phones  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80
Probe window: 6 before + peak + 3 after; top-20 contexts per feature

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 24367 | +0.527 | 59.38:'<|begin_of_text|>Hey, I'; 59.38:'<|begin_of_text|>Hey, I'; 59.38:'<|begin_of_text|>Hey, I' |
| 2 | 17200 | +0.494 | 9.23:'415-555-0123 just kept going'; 9.23:'415-555-0123 went straight to'; 9.23:'415-555-0123 just went straight' |
| 3 | 13111 | +0.459 | 7.58:'can you text me back at 415-555'; 7.58:'can you text me back at 917-555'; 7.58:'can you text me back at 310-555' |
| 4 | 31253 | +0.429 | 10.48:'me back at 415-555-0123'; 10.46:'you back but 415-555-0123'; 10.20:'you back but 305-555-0167' |
| 5 | 2334 | +0.392 | 9.16:'me back at 773-555-0116'; 9.15:'you earlier but 323-555-0101'; 9.15:'you earlier but 773-555-0156' |
| 6 | 18654 | +0.354 | 12.57:'you text me back at 415-555-'; 12.42:'you text me back at 206-555-'; 12.30:'you text me back at 310-555-' |
| 7 | 926 | +0.325 | 7.10:'me back at 469-555-0153'; 7.02:'you earlier but 510-555-0174'; 6.98:'you earlier but 702-555-0167' |
| 8 | 23290 | +0.322 | 7.15:'-555-0155 just went straight to vo'; 7.13:'-555-0143 just went straight to vo'; 7.08:'-555-0178 just went straight to vo' |
| 9 | 7396 | +0.265 | 5.65:'tried calling you earlier but 415-555-'; 5.65:'tried calling you earlier but 415-555-'; 5.65:'tried calling you earlier but 415-555-' |
| 10 | 30243 | +0.239 | 5.72:'calling you back but 202-555-018'; 5.39:'calling you earlier but 202-555-014'; 5.39:'calling you earlier but 202-555-016' |
| 11 | 29998 | +0.237 | 8.78:'tried calling you earlier but 425-555-'; 5.87:'tried calling you earlier but 720-555-'; 5.87:'tried calling you earlier but 720-555-' |
| 12 | 19711 | +0.208 | 4.10:'555-0134 just kept going to voicemail'; 4.06:'555-0107 just kept going to voicemail'; 4.05:'555-0161 just kept going to voicemail' |
| 13 | 23481 | +0.207 | 3.44:'tried calling you earlier but 646-555-'; 3.44:'tried calling you earlier but 646-555-'; 3.44:'tried calling you earlier but 646-555-' |
| 14 | 3298 | +0.206 | 6.28:'calling you earlier but 929-555-016'; 5.80:'calling you earlier but 206-555-018'; 5.80:'calling you earlier but 206-555-014' |
| 15 | 18788 | +0.200 | 3.72:'212-555-0187 just went straight'; 3.63:'415-555-0123 just kept going'; 3.63:'415-555-0123 went straight to' |
| 16 | 22275 | +0.200 | 9.91:'tried calling you earlier but 617-555-'; 9.71:'tried calling you back but 617-555-'; 9.35:'tried calling you earlier but 646-555-' |
| 17 | 10430 | +0.197 | 5.16:'I tried calling you back but 415-555'; 5.16:'I tried calling you back but 718-555'; 5.16:'I tried calling you back but 305-555' |
| 18 | 1719 | +0.185 | 3.75:'back at 310-555-0167 when'; 3.61:'earlier but 602-555-0178 went'; 3.61:'earlier but 602-555-0108 just' |
| 19 | 30172 | +0.178 | 7.05:'tried calling you earlier but 858-555-'; 7.05:'tried calling you earlier but 858-555-'; 7.05:'tried calling you earlier but 858-555-' |
| 20 | 32545 | +0.173 | 4.21:'back at 512-555-0102 when'; 3.89:'back at 773-555-0116 when'; 3.88:'earlier but 512-555-0107 just' |

## Per-feature top-20 contexts (long-tail for monosemanticity inspection)

Format: `rank.context_idx | activation | context`. Read all contexts together to judge whether the feature fires on a single concept (mono), a few related ones (poly), or undetermined-due-to-corpus-template-collision (underdetermined).

### Rank 1  feature 24367

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 59.38 | `<|begin_of_text|>Hey, I` |
| 2 | 59.38 | `<|begin_of_text|>Hey, I` |
| 3 | 59.38 | `<|begin_of_text|>Hey, I` |
| 4 | 59.38 | `<|begin_of_text|>Hey, I` |
| 5 | 59.38 | `<|begin_of_text|>Hey, I` |
| 6 | 59.38 | `<|begin_of_text|>Hey, I` |
| 7 | 59.38 | `<|begin_of_text|>Hey, I` |
| 8 | 59.38 | `<|begin_of_text|>Hey, I` |
| 9 | 59.38 | `<|begin_of_text|>Hey, I` |
| 10 | 59.38 | `<|begin_of_text|>Hey, I` |
| 11 | 59.38 | `<|begin_of_text|>Hey, I` |
| 12 | 59.38 | `<|begin_of_text|>Hey, I` |
| 13 | 59.38 | `<|begin_of_text|>Hey, I` |
| 14 | 59.38 | `<|begin_of_text|>Hey, I` |
| 15 | 59.38 | `<|begin_of_text|>Hey, I` |
| 16 | 59.38 | `<|begin_of_text|>Hey, I` |
| 17 | 59.38 | `<|begin_of_text|>Hey, I` |
| 18 | 59.38 | `<|begin_of_text|>Hey, I` |
| 19 | 59.38 | `<|begin_of_text|>Hey, I` |
| 20 | 59.38 | `<|begin_of_text|>Hey, I` |

### Rank 2  feature 17200

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 9.23 | `415-555-0123 just kept going` |
| 2 | 9.23 | `415-555-0123 went straight to` |
| 3 | 9.23 | `415-555-0123 just went straight` |
| 4 | 9.23 | `415-555-0123 just went straight` |
| 5 | 9.23 | `415-555-0123 just went straight` |
| 6 | 9.23 | `415-555-0123 went straight to` |
| 7 | 9.07 | `415-555-0123 just went straight` |
| 8 | 8.93 | `858-555-0129 went straight to` |
| 9 | 8.82 | `310-555-0129 just went straight` |
| 10 | 8.73 | `206-555-0156 went straight to` |
| 11 | 8.70 | `206-555-0188 went straight to` |
| 12 | 8.69 | `206-555-0187 just went straight` |
| 13 | 8.61 | `858-555-0115 just went straight` |
| 14 | 8.58 | `512-555-0102 went straight to` |
| 15 | 8.55 | `919-555-0154 went straight to` |
| 16 | 8.52 | `646-555-0192 just went straight` |
| 17 | 8.52 | `646-555-0112 just kept going` |
| 18 | 8.48 | `512-555-0107 just kept going` |
| 19 | 8.46 | `713-555-0192 just went straight` |
| 20 | 8.44 | `206-555-0144 just went straight` |

### Rank 3  feature 13111

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.58 | `can you text me back at 415-555` |
| 2 | 7.58 | `can you text me back at 917-555` |
| 3 | 7.58 | `can you text me back at 310-555` |
| 4 | 7.58 | `can you text me back at 202-555` |
| 5 | 7.58 | `can you text me back at 512-555` |
| 6 | 7.58 | `can you text me back at 206-555` |
| 7 | 7.58 | `can you text me back at 646-555` |
| 8 | 7.58 | `can you text me back at 773-555` |
| 9 | 7.58 | `can you text me back at 303-555` |
| 10 | 7.58 | `can you text me back at 469-555` |
| 11 | 7.05 | `I tried calling you earlier but 415-555` |
| 12 | 7.05 | `I tried calling you earlier but 202-555` |
| 13 | 7.05 | `I tried calling you earlier but 312-555` |
| 14 | 7.05 | `I tried calling you earlier but 646-555` |
| 15 | 7.05 | `I tried calling you earlier but 773-555` |
| 16 | 7.05 | `I tried calling you earlier but 858-555` |
| 17 | 7.05 | `I tried calling you earlier but 617-555` |
| 18 | 7.05 | `I tried calling you earlier but 512-555` |
| 19 | 7.05 | `I tried calling you earlier but 929-555` |
| 20 | 7.05 | `I tried calling you earlier but 720-555` |

### Rank 4  feature 31253

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 10.48 | `me back at 415-555-0123` |
| 2 | 10.46 | `you back but 415-555-0123` |
| 3 | 10.20 | `you back but 305-555-0167` |
| 4 | 10.18 | `you earlier but 415-555-0123` |
| 5 | 10.18 | `you earlier but 415-555-0123` |
| 6 | 10.18 | `you earlier but 415-555-0123` |
| 7 | 10.18 | `you earlier but 415-555-0123` |
| 8 | 10.18 | `you earlier but 415-555-0123` |
| 9 | 10.18 | `you earlier but 415-555-0123` |
| 10 | 10.00 | `you earlier but 305-555-0141` |
| 11 | 10.00 | `you earlier but 305-555-0163` |
| 12 | 9.92 | `you back but 312-555-0101` |
| 13 | 9.88 | `you back but 718-555-0145` |
| 14 | 9.83 | `you earlier but 773-555-0156` |
| 15 | 9.83 | `you earlier but 773-555-0156` |
| 16 | 9.82 | `you earlier but 206-555-0188` |
| 17 | 9.82 | `you earlier but 206-555-0144` |
| 18 | 9.82 | `you earlier but 206-555-0187` |
| 19 | 9.82 | `you earlier but 206-555-0156` |
| 20 | 9.69 | `you earlier but 213-555-0191` |

### Rank 5  feature 2334

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 9.16 | `me back at 773-555-0116` |
| 2 | 9.15 | `you earlier but 323-555-0101` |
| 3 | 9.15 | `you earlier but 773-555-0156` |
| 4 | 9.15 | `you earlier but 773-555-0156` |
| 5 | 9.11 | `me back at 303-555-0174` |
| 6 | 9.08 | `you earlier but 713-555-0156` |
| 7 | 9.08 | `you earlier but 713-555-0192` |
| 8 | 9.08 | `you earlier but 713-555-0102` |
| 9 | 9.04 | `you earlier but 954-555-0137` |
| 10 | 9.02 | `you earlier but 305-555-0141` |
| 11 | 9.02 | `you earlier but 305-555-0163` |
| 12 | 8.99 | `me back at 415-555-0123` |
| 13 | 8.97 | `me back at 469-555-0153` |
| 14 | 8.97 | `you earlier but 858-555-0134` |
| 15 | 8.97 | `you earlier but 858-555-0129` |
| 16 | 8.97 | `you earlier but 858-555-0115` |
| 17 | 8.95 | `you earlier but 303-555-0109` |
| 18 | 8.95 | `you earlier but 303-555-0119` |
| 19 | 8.84 | `you earlier but 425-555-0182` |
| 20 | 8.84 | `you earlier but 312-555-0178` |

### Rank 6  feature 18654

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 12.57 | `you text me back at 415-555-` |
| 2 | 12.42 | `you text me back at 206-555-` |
| 3 | 12.30 | `you text me back at 310-555-` |
| 4 | 12.25 | `you text me back at 469-555-` |
| 5 | 12.19 | `you text me back at 512-555-` |
| 6 | 11.93 | `tried calling you back but 415-555-` |
| 7 | 11.07 | `tried calling you earlier but 415-555-` |
| 8 | 11.07 | `tried calling you earlier but 415-555-` |
| 9 | 11.07 | `tried calling you earlier but 415-555-` |
| 10 | 11.07 | `tried calling you earlier but 415-555-` |
| 11 | 11.07 | `tried calling you earlier but 415-555-` |
| 12 | 11.07 | `tried calling you earlier but 415-555-` |
| 13 | 10.95 | `you text me back at 303-555-` |
| 14 | 10.94 | `tried calling you back but 305-555-` |
| 15 | 10.82 | `you text me back at 646-555-` |
| 16 | 10.64 | `tried calling you back but 718-555-` |
| 17 | 10.62 | `you text me back at 773-555-` |
| 18 | 9.86 | `you text me back at 917-555-` |
| 19 | 9.73 | `tried calling you earlier but 305-555-` |
| 20 | 9.73 | `tried calling you earlier but 305-555-` |

### Rank 7  feature 926

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.10 | `me back at 469-555-0153` |
| 2 | 7.02 | `you earlier but 510-555-0174` |
| 3 | 6.98 | `you earlier but 702-555-0167` |
| 4 | 6.96 | `you earlier but 919-555-0154` |
| 5 | 6.89 | `you earlier but 303-555-0109` |
| 6 | 6.89 | `you earlier but 303-555-0119` |
| 7 | 6.85 | `you back but 718-555-0145` |
| 8 | 6.83 | `you back but 303-555-0112` |
| 9 | 6.82 | `you earlier but 718-555-0145` |
| 10 | 6.82 | `you earlier but 720-555-0142` |
| 11 | 6.82 | `you earlier but 720-555-0148` |
| 12 | 6.82 | `you earlier but 917-555-0172` |
| 13 | 6.82 | `you earlier but 917-555-0182` |
| 14 | 6.80 | `you earlier but 312-555-0178` |
| 15 | 6.80 | `you earlier but 312-555-0178` |
| 16 | 6.80 | `you back but 312-555-0101` |
| 17 | 6.80 | `tried calling you earlier but 503-555-` |
| 18 | 6.80 | `tried calling you earlier but 503-555-` |
| 19 | 6.79 | `me back at 303-555-0174` |
| 20 | 6.78 | `you earlier but 310-555-0145` |

### Rank 8  feature 23290

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.15 | `-555-0155 just went straight to vo` |
| 2 | 7.13 | `-555-0143 just went straight to vo` |
| 3 | 7.08 | `-555-0178 just went straight to vo` |
| 4 | 7.07 | `-555-0167 just went straight to vo` |
| 5 | 7.01 | `-555-0182 just went straight to vo` |
| 6 | 6.99 | `-555-0123 just went straight to vo` |
| 7 | 6.98 | `-555-0156 just went straight to vo` |
| 8 | 6.97 | `-555-0115 just went straight to vo` |
| 9 | 6.95 | `-555-0192 just went straight to vo` |
| 10 | 6.94 | `-555-0156 just went straight to vo` |
| 11 | 6.93 | `-555-0164 just went straight to vo` |
| 12 | 6.90 | `-555-0144 just went straight to vo` |
| 13 | 6.90 | `-555-0101 just went straight to vo` |
| 14 | 6.89 | `-555-0163 just went straight to vo` |
| 15 | 6.88 | `-555-0112 just went straight to vo` |
| 16 | 6.88 | `-555-0129 just went straight to vo` |
| 17 | 6.87 | `-555-0187 just went straight to vo` |
| 18 | 6.86 | `-555-0187 just went straight to vo` |
| 19 | 6.85 | `-555-0145 just went straight to vo` |
| 20 | 6.85 | `-555-0145 just went straight to vo` |

### Rank 9  feature 7396

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.65 | `tried calling you earlier but 415-555-` |
| 2 | 5.65 | `tried calling you earlier but 415-555-` |
| 3 | 5.65 | `tried calling you earlier but 415-555-` |
| 4 | 5.65 | `tried calling you earlier but 415-555-` |
| 5 | 5.65 | `tried calling you earlier but 415-555-` |
| 6 | 5.65 | `tried calling you earlier but 415-555-` |
| 7 | 5.56 | `tried calling you back but 925-555-` |
| 8 | 5.48 | `tried calling you back but 415-555-` |
| 9 | 5.37 | `you text me back at 415-555-` |
| 10 | 5.30 | `tried calling you earlier but 305-555-` |
| 11 | 5.30 | `tried calling you earlier but 305-555-` |
| 12 | 5.13 | `tried calling you back but 305-555-` |
| 13 | 5.01 | `me back at 773-555-0116` |
| 14 | 5.00 | `me back at 469-555-0153` |
| 15 | 4.91 | `me back at 303-555-0174` |
| 16 | 4.91 | `tried calling you earlier but 425-555-` |
| 17 | 4.91 | `you earlier but 917-555-0172` |
| 18 | 4.91 | `you earlier but 917-555-0182` |
| 19 | 4.90 | `me back at 917-555-0145` |
| 20 | 4.90 | `me back at 310-555-0167` |

### Rank 10  feature 30243

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.72 | `calling you back but 202-555-018` |
| 2 | 5.39 | `calling you earlier but 202-555-014` |
| 3 | 5.39 | `calling you earlier but 202-555-016` |
| 4 | 4.93 | `you earlier but 954-555-0137` |
| 5 | 4.42 | `calling you earlier but 212-555-018` |
| 6 | 4.42 | `calling you earlier but 212-555-014` |
| 7 | 4.41 | `tried calling you back but 312-555-` |
| 8 | 4.37 | `you earlier but 929-555-0161` |
| 9 | 4.23 | `calling you earlier but 213-555-019` |
| 10 | 4.19 | `calling you earlier but 323-555-010` |
| 11 | 4.08 | `calling you back but 303-555-011` |
| 12 | 4.03 | `you earlier but 858-555-0134` |
| 13 | 4.03 | `you earlier but 858-555-0129` |
| 14 | 4.03 | `you earlier but 858-555-0115` |
| 15 | 4.02 | `tried calling you earlier but 312-555-` |
| 16 | 4.02 | `tried calling you earlier but 312-555-` |
| 17 | 4.00 | `calling you earlier but 303-555-010` |
| 18 | 4.00 | `calling you earlier but 303-555-011` |
| 19 | 3.94 | `tried calling you earlier but 919-555-` |
| 20 | 3.73 | `calling you earlier but 510-555-017` |

### Rank 11  feature 29998

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 8.78 | `tried calling you earlier but 425-555-` |
| 2 | 5.87 | `tried calling you earlier but 720-555-` |
| 3 | 5.87 | `tried calling you earlier but 720-555-` |
| 4 | 5.80 | `tried calling you earlier but 415-555-` |
| 5 | 5.80 | `tried calling you earlier but 415-555-` |
| 6 | 5.80 | `tried calling you earlier but 415-555-` |
| 7 | 5.80 | `tried calling you earlier but 415-555-` |
| 8 | 5.80 | `tried calling you earlier but 415-555-` |
| 9 | 5.80 | `tried calling you earlier but 415-555-` |
| 10 | 5.50 | `tried calling you back but 415-555-` |
| 11 | 5.48 | `tried calling you earlier but 512-555-` |
| 12 | 5.48 | `tried calling you earlier but 512-555-` |
| 13 | 5.48 | `tried calling you earlier but 512-555-` |
| 14 | 5.48 | `tried calling you earlier but 512-555-` |
| 15 | 5.28 | `tried calling you earlier but 617-555-` |
| 16 | 5.28 | `tried calling you earlier but 323-555-` |
| 17 | 5.22 | `you text me back at 415-555-` |
| 18 | 5.18 | `tried calling you earlier but 718-555-` |
| 19 | 5.17 | `tried calling you back but 512-555-` |
| 20 | 5.13 | `tried calling you back but 617-555-` |

### Rank 12  feature 19711

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 4.10 | `555-0134 just kept going to voicemail` |
| 2 | 4.06 | `555-0107 just kept going to voicemail` |
| 3 | 4.05 | `555-0161 just kept going to voicemail` |
| 4 | 4.04 | `555-0142 just kept going to voicemail` |
| 5 | 4.00 | `555-0156 just kept going to voicemail` |
| 6 | 3.96 | `555-0189 just kept going to voicemail` |
| 7 | 3.95 | `555-0123 just kept going to voicemail` |
| 8 | 3.84 | `555-0112 just kept going to voicemail` |
| 9 | 3.79 | `555-0145 just kept going to voicemail` |
| 10 | 3.72 | `555-0178 just kept going to voicemail` |
| 11 | 3.50 | `-555-0129 went straight to voicemail` |
| 12 | 3.49 | `-555-0145 went straight to voicemail` |
| 13 | 3.46 | `-555-0182 went straight to voicemail` |
| 14 | 3.45 | `-555-0141 went straight to voicemail` |
| 15 | 3.36 | `-555-0156 went straight to voicemail` |
| 16 | 3.30 | `-555-0102 went straight to voicemail` |
| 17 | 3.29 | `-555-0145 went straight to voicemail` |
| 18 | 3.27 | `-555-0154 went straight to voicemail` |
| 19 | 3.25 | `-555-0156 went straight to voicemail` |
| 20 | 3.19 | `-555-0119 went straight to voicemail` |

### Rank 13  feature 23481

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.44 | `tried calling you earlier but 646-555-` |
| 2 | 3.44 | `tried calling you earlier but 646-555-` |
| 3 | 3.44 | `tried calling you earlier but 646-555-` |
| 4 | 3.44 | `tried calling you earlier but 646-555-` |
| 5 | 3.44 | `tried calling you earlier but 646-555-` |
| 6 | 3.29 | `calling you earlier but 202-555-014` |
| 7 | 3.29 | `calling you earlier but 202-555-016` |
| 8 | 3.21 | `tried calling you back but 646-555-` |
| 9 | 3.10 | `calling you back but 202-555-018` |
| 10 | 2.94 | `calling you earlier but 858-555-013` |
| 11 | 2.94 | `calling you earlier but 858-555-012` |
| 12 | 2.94 | `calling you earlier but 858-555-011` |
| 13 | 2.89 | `but 720-555-0142 just kept` |
| 14 | 2.89 | `but 720-555-0148 just went` |
| 15 | 2.85 | `calling you earlier but 303-555-010` |
| 16 | 2.85 | `calling you earlier but 303-555-011` |
| 17 | 2.73 | `929-555-0161 just kept going` |
| 18 | 2.71 | `calling you back but 925-555-015` |
| 19 | 2.71 | `602-555-0178 went straight to` |
| 20 | 2.69 | `text me back at 202-555-018` |

### Rank 14  feature 3298

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.28 | `calling you earlier but 929-555-016` |
| 2 | 5.80 | `calling you earlier but 206-555-018` |
| 3 | 5.80 | `calling you earlier but 206-555-014` |
| 4 | 5.80 | `calling you earlier but 206-555-018` |
| 5 | 5.80 | `calling you earlier but 206-555-015` |
| 6 | 5.59 | `calling you earlier but 213-555-019` |
| 7 | 5.57 | `calling you earlier but 718-555-014` |
| 8 | 5.40 | `calling you earlier but 212-555-018` |
| 9 | 5.40 | `calling you earlier but 212-555-014` |
| 10 | 5.27 | `calling you earlier but 310-555-014` |
| 11 | 5.27 | `calling you earlier but 310-555-012` |
| 12 | 5.27 | `calling you earlier but 310-555-014` |
| 13 | 5.16 | `calling you back but 718-555-014` |
| 14 | 5.13 | `calling you earlier but 312-555-017` |
| 15 | 5.13 | `calling you earlier but 312-555-017` |
| 16 | 5.10 | `calling you earlier but 510-555-017` |
| 17 | 5.09 | `calling you earlier but 323-555-010` |
| 18 | 5.07 | `calling you earlier but 919-555-015` |
| 19 | 5.05 | `calling you earlier but 917-555-017` |
| 20 | 5.05 | `calling you earlier but 917-555-018` |

### Rank 15  feature 18788

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.72 | `212-555-0187 just went straight` |
| 2 | 3.63 | `415-555-0123 just kept going` |
| 3 | 3.63 | `415-555-0123 went straight to` |
| 4 | 3.63 | `415-555-0123 just went straight` |
| 5 | 3.63 | `415-555-0123 just went straight` |
| 6 | 3.63 | `415-555-0123 just went straight` |
| 7 | 3.63 | `415-555-0123 went straight to` |
| 8 | 3.59 | `tried calling you earlier but 213-555-` |
| 9 | 3.58 | `tried calling you earlier but 917-555-` |
| 10 | 3.58 | `tried calling you earlier but 917-555-` |
| 11 | 3.58 | `305-555-0163 just went straight` |
| 12 | 3.45 | `212-555-0145 just went straight` |
| 13 | 3.42 | `206-555-0187 just went straight` |
| 14 | 3.41 | `206-555-0144 just went straight` |
| 15 | 3.38 | `tried calling you earlier but 602-555-` |
| 16 | 3.38 | `tried calling you earlier but 602-555-` |
| 17 | 3.33 | `tried calling you earlier but 503-555-` |
| 18 | 3.33 | `tried calling you earlier but 503-555-` |
| 19 | 3.31 | `512-555-0102 went straight to` |
| 20 | 3.28 | `713-555-0192 just went straight` |

### Rank 16  feature 22275

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 9.91 | `tried calling you earlier but 617-555-` |
| 2 | 9.71 | `tried calling you back but 617-555-` |
| 3 | 9.35 | `tried calling you earlier but 646-555-` |
| 4 | 9.35 | `tried calling you earlier but 646-555-` |
| 5 | 9.35 | `tried calling you earlier but 646-555-` |
| 6 | 9.35 | `tried calling you earlier but 646-555-` |
| 7 | 9.35 | `tried calling you earlier but 646-555-` |
| 8 | 9.13 | `tried calling you back but 646-555-` |
| 9 | 9.10 | `you text me back at 646-555-` |
| 10 | 7.67 | `tried calling you earlier but 602-555-` |
| 11 | 7.67 | `tried calling you earlier but 602-555-` |
| 12 | 4.49 | `you back but 202-555-0189` |
| 13 | 4.41 | `you earlier but 202-555-0145` |
| 14 | 4.41 | `you earlier but 202-555-0167` |
| 15 | 4.29 | `me back at 202-555-0189` |
| 16 | 3.93 | `you earlier but 919-555-0154` |
| 17 | 3.86 | `you back but 303-555-0112` |
| 18 | 3.77 | `you earlier but 303-555-0109` |
| 19 | 3.77 | `you earlier but 303-555-0119` |
| 20 | 3.76 | `me back at 469-555-0153` |

### Rank 17  feature 10430

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.16 | `I tried calling you back but 415-555` |
| 2 | 5.16 | `I tried calling you back but 718-555` |
| 3 | 5.16 | `I tried calling you back but 305-555` |
| 4 | 5.16 | `I tried calling you back but 202-555` |
| 5 | 5.16 | `I tried calling you back but 312-555` |
| 6 | 5.16 | `I tried calling you back but 646-555` |
| 7 | 5.16 | `I tried calling you back but 512-555` |
| 8 | 5.16 | `I tried calling you back but 617-555` |
| 9 | 5.16 | `I tried calling you back but 303-555` |
| 10 | 5.16 | `I tried calling you back but 925-555` |
| 11 | 5.07 | `I tried calling you earlier but 415-555` |
| 12 | 5.07 | `I tried calling you earlier but 202-555` |
| 13 | 5.07 | `I tried calling you earlier but 312-555` |
| 14 | 5.07 | `I tried calling you earlier but 646-555` |
| 15 | 5.07 | `I tried calling you earlier but 773-555` |
| 16 | 5.07 | `I tried calling you earlier but 858-555` |
| 17 | 5.07 | `I tried calling you earlier but 617-555` |
| 18 | 5.07 | `I tried calling you earlier but 512-555` |
| 19 | 5.07 | `I tried calling you earlier but 929-555` |
| 20 | 5.07 | `I tried calling you earlier but 720-555` |

### Rank 18  feature 1719

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.75 | `back at 310-555-0167 when` |
| 2 | 3.61 | `earlier but 602-555-0178 went` |
| 3 | 3.61 | `earlier but 602-555-0108 just` |
| 4 | 3.42 | `earlier but 310-555-0145 went` |
| 5 | 3.42 | `earlier but 310-555-0129 just` |
| 6 | 3.42 | `earlier but 310-555-0141 just` |
| 7 | 3.38 | `back at 646-555-0198 when` |
| 8 | 3.30 | `back but 925-555-0155 just` |
| 9 | 3.26 | `earlier but 510-555-0174 just` |
| 10 | 3.25 | `earlier but 305-555-0141 went` |
| 11 | 3.25 | `earlier but 305-555-0163 just` |
| 12 | 3.22 | `earlier but 702-555-0167 went` |
| 13 | 3.18 | `earlier but 312-555-0178 just` |
| 14 | 3.18 | `earlier but 312-555-0178 went` |
| 15 | 3.16 | `earlier but 212-555-0187 just` |
| 16 | 3.16 | `earlier but 212-555-0145 just` |
| 17 | 3.10 | `back at 512-555-0102 when` |
| 18 | 3.08 | `back but 312-555-0101 just` |
| 19 | 3.06 | `back but 305-555-0167 just` |
| 20 | 3.03 | `earlier but 202-555-0145 just` |

### Rank 19  feature 30172

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.05 | `tried calling you earlier but 858-555-` |
| 2 | 7.05 | `tried calling you earlier but 858-555-` |
| 3 | 7.05 | `tried calling you earlier but 858-555-` |
| 4 | 6.60 | `tried calling you earlier but 720-555-` |
| 5 | 6.60 | `tried calling you earlier but 720-555-` |
| 6 | 6.29 | `tried calling you earlier but 929-555-` |
| 7 | 6.11 | `tried calling you earlier but 617-555-` |
| 8 | 6.08 | `tried calling you earlier but 954-555-` |
| 9 | 5.89 | `tried calling you earlier but 323-555-` |
| 10 | 5.86 | `tried calling you earlier but 510-555-` |
| 11 | 5.65 | `tried calling you earlier but 713-555-` |
| 12 | 5.65 | `tried calling you earlier but 713-555-` |
| 13 | 5.65 | `tried calling you earlier but 713-555-` |
| 14 | 5.58 | `tried calling you earlier but 213-555-` |
| 15 | 5.51 | `tried calling you earlier but 818-555-` |
| 16 | 5.51 | `tried calling you earlier but 818-555-` |
| 17 | 5.39 | `tried calling you earlier but 702-555-` |
| 18 | 5.21 | `you text me back at 469-555-` |
| 19 | 5.12 | `tried calling you earlier but 512-555-` |
| 20 | 5.12 | `tried calling you earlier but 512-555-` |

### Rank 20  feature 32545

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 4.21 | `back at 512-555-0102 when` |
| 2 | 3.89 | `back at 773-555-0116 when` |
| 3 | 3.88 | `earlier but 512-555-0107 just` |
| 4 | 3.88 | `earlier but 512-555-0102 went` |
| 5 | 3.88 | `earlier but 512-555-0164 just` |
| 6 | 3.88 | `earlier but 512-555-0138 went` |
| 7 | 3.84 | `back but 512-555-0143 just` |
| 8 | 3.80 | `earlier but 718-555-0145 went` |
| 9 | 3.71 | `back but 718-555-0145 just` |
| 10 | 3.67 | `back at 917-555-0145 when` |
| 11 | 3.59 | `earlier but 773-555-0156 just` |
| 12 | 3.59 | `earlier but 773-555-0156 just` |
| 13 | 3.49 | `earlier but 713-555-0156 went` |
| 14 | 3.49 | `earlier but 713-555-0192 just` |
| 15 | 3.49 | `earlier but 713-555-0102 just` |
| 16 | 3.36 | `back but 925-555-0155 just` |
| 17 | 3.33 | `earlier but 917-555-0172 just` |
| 18 | 3.33 | `earlier but 917-555-0182 went` |
| 19 | 3.15 | `earlier but 510-555-0174 just` |
| 20 | 3.07 | `earlier but 602-555-0178 went` |
