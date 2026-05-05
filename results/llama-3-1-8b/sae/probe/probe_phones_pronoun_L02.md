# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l2r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: phones  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80
Probe window: 6 before + peak + 3 after; top-20 contexts per feature

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 8712 | +1.376 | 31.43:'earlier but 503-555-0145 just'; 31.43:'earlier but 503-555-0178 just'; 31.02:'back at 773-555-0116 when' |
| 2 | 25693 | +1.298 | 10.16:'312-555-0101 just went straight to'; 10.12:'917-555-0145 when you get a'; 10.12:'206-555-0131 when you get a' |
| 3 | 13786 | +0.675 | 9.21:'646-555-0198 when you get'; 8.43:'512-555-0102 when you get'; 8.38:'469-555-0153 when you get' |
| 4 | 9423 | +0.590 | 8.76:'I tried calling you earlier but 415-555'; 8.76:'I tried calling you earlier but 202-555'; 8.76:'I tried calling you earlier but 312-555' |
| 5 | 20146 | +0.380 | 3.57:'went straight to voicemail every time.'; 3.57:'went straight to voicemail every time.'; 3.54:'went straight to voicemail every time.' |
| 6 | 29050 | +0.346 | 7.19:'I tried calling you back but 415-555'; 7.19:'I tried calling you back but 718-555'; 7.19:'I tried calling you back but 305-555' |
| 7 | 19574 | +0.318 | 14.60:'<|begin_of_text|>Hey, I'; 14.60:'<|begin_of_text|>Hey, I'; 14.60:'<|begin_of_text|>Hey, I' |
| 8 | 11610 | +0.306 | 11.20:'tried calling you earlier but 510-555-'; 10.78:'tried calling you earlier but 503-555-'; 10.78:'tried calling you earlier but 503-555-' |
| 9 | 15504 | +0.299 | 7.83:'I tried calling you back but 415-555'; 7.83:'I tried calling you back but 718-555'; 7.83:'I tried calling you back but 305-555' |
| 10 | 32581 | +0.245 | 5.59:'you text me back at 310-555-'; 5.15:'text me back at 773-555-011'; 4.72:'text me back at 202-555-018' |
| 11 | 20665 | +0.239 | 7.71:'calling you earlier but 213-555-019'; 7.33:'calling you earlier but 206-555-018'; 7.33:'calling you earlier but 206-555-014' |
| 12 | 29048 | +0.219 | 6.08:'I tried calling you earlier but 415-555'; 6.08:'I tried calling you earlier but 202-555'; 6.08:'I tried calling you earlier but 312-555' |
| 13 | 4171 | +0.209 | 5.48:'720-555-0142 just kept going to'; 5.46:'503-555-0145 just went straight to'; 5.44:'720-555-0148 just went straight to' |
| 14 | 20568 | +0.206 | 3.97:'773-555-0116 when you get a'; 3.93:'917-555-0145 when you get a'; 3.85:'646-555-0198 when you get a' |
| 15 | 13969 | +0.182 | 2.02:'earlier but 602-555-0178 went'; 2.02:'earlier but 602-555-0108 just'; 2.02:'earlier but 929-555-0161 just' |
| 16 | 7519 | +0.133 | 2.36:'646-555-0104 went straight to vo'; 2.35:'206-555-0188 went straight to vo'; 2.31:'310-555-0145 went straight to vo' |
| 17 | 7301 | +0.129 | 3.38:'back at 202-555-0189 when'; 3.18:'earlier but 202-555-0145 just'; 3.18:'earlier but 202-555-0167 just' |
| 18 | 6581 | +0.107 | 3.39:'tried calling you earlier but 425-555-'; 3.19:'tried calling you earlier but 312-555-'; 3.19:'tried calling you earlier but 312-555-' |
| 19 | 4492 | +0.101 | 3.30:'I tried calling you back but 415-555'; 3.30:'I tried calling you back but 718-555'; 3.30:'I tried calling you back but 305-555' |
| 20 | 20803 | +0.099 | 1.88:'you earlier but 720-555-0142'; 1.88:'you earlier but 720-555-0148'; 1.85:'you earlier but 512-555-0107' |

## Per-feature top-20 contexts (long-tail for monosemanticity inspection)

Format: `rank.context_idx | activation | context`. Read all contexts together to judge whether the feature fires on a single concept (mono), a few related ones (poly), or undetermined-due-to-corpus-template-collision (underdetermined).

### Rank 1  feature 8712

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 31.43 | `earlier but 503-555-0145 just` |
| 2 | 31.43 | `earlier but 503-555-0178 just` |
| 3 | 31.02 | `back at 773-555-0116 when` |
| 4 | 30.71 | `back at 303-555-0174 when` |
| 5 | 30.71 | `earlier but 202-555-0145 just` |
| 6 | 30.71 | `earlier but 202-555-0167 just` |
| 7 | 30.61 | `back at 917-555-0145 when` |
| 8 | 30.52 | `back at 202-555-0189 when` |
| 9 | 30.51 | `back but 202-555-0189 just` |
| 10 | 30.50 | `back at 415-555-0123 when` |
| 11 | 30.44 | `earlier but 919-555-0154 went` |
| 12 | 30.33 | `earlier but 818-555-0167 went` |
| 13 | 30.33 | `earlier but 818-555-0129 just` |
| 14 | 30.25 | `back at 512-555-0102 when` |
| 15 | 30.19 | `earlier but 773-555-0156 just` |
| 16 | 30.19 | `earlier but 773-555-0156 just` |
| 17 | 30.19 | `earlier but 917-555-0172 just` |
| 18 | 30.19 | `earlier but 917-555-0182 went` |
| 19 | 30.07 | `earlier but 415-555-0123 just` |
| 20 | 30.07 | `earlier but 415-555-0123 went` |

### Rank 2  feature 25693

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 10.16 | `312-555-0101 just went straight to` |
| 2 | 10.12 | `917-555-0145 when you get a` |
| 3 | 10.12 | `206-555-0131 when you get a` |
| 4 | 10.04 | `202-555-0189 just went straight to` |
| 5 | 10.04 | `202-555-0145 just kept going to` |
| 6 | 10.01 | `512-555-0102 when you get a` |
| 7 | 9.99 | `206-555-0156 went straight to vo` |
| 8 | 9.97 | `415-555-0123 when you get a` |
| 9 | 9.95 | `415-555-0123 just went straight to` |
| 10 | 9.93 | `512-555-0138 went straight to vo` |
| 11 | 9.93 | `303-555-0112 just went straight to` |
| 12 | 9.92 | `646-555-0156 just went straight to` |
| 13 | 9.91 | `602-555-0108 just went straight to` |
| 14 | 9.90 | `303-555-0109 just went straight to` |
| 15 | 9.90 | `818-555-0129 just went straight to` |
| 16 | 9.90 | `206-555-0144 just went straight to` |
| 17 | 9.89 | `202-555-0189 when you get a` |
| 18 | 9.89 | `206-555-0188 went straight to vo` |
| 19 | 9.88 | `713-555-0102 just went straight to` |
| 20 | 9.88 | `323-555-0101 just went straight to` |

### Rank 3  feature 13786

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 9.21 | `646-555-0198 when you get` |
| 2 | 8.43 | `512-555-0102 when you get` |
| 3 | 8.38 | `469-555-0153 when you get` |
| 4 | 8.36 | `646-555-0192 just went straight` |
| 5 | 8.31 | `713-555-0192 just went straight` |
| 6 | 8.29 | `303-555-0174 when you get` |
| 7 | 8.14 | `617-555-0189 just kept going` |
| 8 | 8.02 | `646-555-0191 just went straight` |
| 9 | 7.62 | `617-555-0129 just went straight` |
| 10 | 7.61 | `206-555-0131 when you get` |
| 11 | 7.49 | `919-555-0154 went straight to` |
| 12 | 7.36 | `858-555-0134 just kept going` |
| 13 | 7.33 | `917-555-0172 just went straight` |
| 14 | 7.23 | `213-555-0191 went straight to` |
| 15 | 7.23 | `512-555-0138 went straight to` |
| 16 | 7.20 | `202-555-0189 when you get` |
| 17 | 7.09 | `512-555-0164 just went straight` |
| 18 | 7.05 | `925-555-0155 just went straight` |
| 19 | 7.01 | `818-555-0129 just went straight` |
| 20 | 6.99 | `858-555-0129 went straight to` |

### Rank 4  feature 9423

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 8.76 | `I tried calling you earlier but 415-555` |
| 2 | 8.76 | `I tried calling you earlier but 202-555` |
| 3 | 8.76 | `I tried calling you earlier but 312-555` |
| 4 | 8.76 | `I tried calling you earlier but 646-555` |
| 5 | 8.76 | `I tried calling you earlier but 773-555` |
| 6 | 8.76 | `I tried calling you earlier but 858-555` |
| 7 | 8.76 | `I tried calling you earlier but 617-555` |
| 8 | 8.76 | `I tried calling you earlier but 512-555` |
| 9 | 8.76 | `I tried calling you earlier but 929-555` |
| 10 | 8.76 | `I tried calling you earlier but 720-555` |
| 11 | 8.76 | `I tried calling you earlier but 415-555` |
| 12 | 8.76 | `I tried calling you earlier but 310-555` |
| 13 | 8.76 | `I tried calling you earlier but 602-555` |
| 14 | 8.76 | `I tried calling you earlier but 713-555` |
| 15 | 8.76 | `I tried calling you earlier but 512-555` |
| 16 | 8.76 | `I tried calling you earlier but 206-555` |
| 17 | 8.76 | `I tried calling you earlier but 818-555` |
| 18 | 8.76 | `I tried calling you earlier but 919-555` |
| 19 | 8.76 | `I tried calling you earlier but 305-555` |
| 20 | 8.76 | `I tried calling you earlier but 858-555` |

### Rank 5  feature 20146

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.57 | `went straight to voicemail every time.` |
| 2 | 3.57 | `went straight to voicemail every time.` |
| 3 | 3.54 | `went straight to voicemail every time.` |
| 4 | 3.52 | `went straight to voicemail every time.` |
| 5 | 3.48 | `went straight to voicemail every time.` |
| 6 | 3.46 | `went straight to voicemail every time.` |
| 7 | 3.45 | `went straight to voicemail every time.` |
| 8 | 3.44 | `went straight to voicemail every time.` |
| 9 | 3.44 | `went straight to voicemail every time.` |
| 10 | 3.43 | `went straight to voicemail every time.` |
| 11 | 3.43 | `went straight to voicemail every time.` |
| 12 | 3.42 | `went straight to voicemail every time.` |
| 13 | 3.42 | `went straight to voicemail every time.` |
| 14 | 3.42 | `went straight to voicemail every time.` |
| 15 | 3.41 | `went straight to voicemail every time.` |
| 16 | 3.40 | `went straight to voicemail every time.` |
| 17 | 3.39 | `went straight to voicemail every time.` |
| 18 | 3.37 | `went straight to voicemail every time.` |
| 19 | 3.32 | `went straight to voicemail every time.` |
| 20 | 3.31 | `went straight to voicemail every time.` |

### Rank 6  feature 29050

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.19 | `I tried calling you back but 415-555` |
| 2 | 7.19 | `I tried calling you back but 718-555` |
| 3 | 7.19 | `I tried calling you back but 305-555` |
| 4 | 7.19 | `I tried calling you back but 202-555` |
| 5 | 7.19 | `I tried calling you back but 312-555` |
| 6 | 7.19 | `I tried calling you back but 646-555` |
| 7 | 7.19 | `I tried calling you back but 512-555` |
| 8 | 7.19 | `I tried calling you back but 617-555` |
| 9 | 7.19 | `I tried calling you back but 303-555` |
| 10 | 7.19 | `I tried calling you back but 925-555` |
| 11 | 6.39 | `I tried calling you earlier but 415-555` |
| 12 | 6.39 | `I tried calling you earlier but 202-555` |
| 13 | 6.39 | `I tried calling you earlier but 312-555` |
| 14 | 6.39 | `I tried calling you earlier but 646-555` |
| 15 | 6.39 | `I tried calling you earlier but 773-555` |
| 16 | 6.39 | `I tried calling you earlier but 858-555` |
| 17 | 6.39 | `I tried calling you earlier but 617-555` |
| 18 | 6.39 | `I tried calling you earlier but 512-555` |
| 19 | 6.39 | `I tried calling you earlier but 929-555` |
| 20 | 6.39 | `I tried calling you earlier but 720-555` |

### Rank 7  feature 19574

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 14.60 | `<|begin_of_text|>Hey, I` |
| 2 | 14.60 | `<|begin_of_text|>Hey, I` |
| 3 | 14.60 | `<|begin_of_text|>Hey, I` |
| 4 | 14.60 | `<|begin_of_text|>Hey, I` |
| 5 | 14.60 | `<|begin_of_text|>Hey, I` |
| 6 | 14.60 | `<|begin_of_text|>Hey, I` |
| 7 | 14.60 | `<|begin_of_text|>Hey, I` |
| 8 | 14.60 | `<|begin_of_text|>Hey, I` |
| 9 | 14.60 | `<|begin_of_text|>Hey, I` |
| 10 | 14.60 | `<|begin_of_text|>Hey, I` |
| 11 | 14.60 | `<|begin_of_text|>Hey, I` |
| 12 | 14.60 | `<|begin_of_text|>Hey, I` |
| 13 | 14.60 | `<|begin_of_text|>Hey, I` |
| 14 | 14.60 | `<|begin_of_text|>Hey, I` |
| 15 | 14.60 | `<|begin_of_text|>Hey, I` |
| 16 | 14.60 | `<|begin_of_text|>Hey, I` |
| 17 | 14.60 | `<|begin_of_text|>Hey, I` |
| 18 | 14.60 | `<|begin_of_text|>Hey, I` |
| 19 | 14.60 | `<|begin_of_text|>Hey, I` |
| 20 | 14.60 | `<|begin_of_text|>Hey, I` |

### Rank 8  feature 11610

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 11.20 | `tried calling you earlier but 510-555-` |
| 2 | 10.78 | `tried calling you earlier but 503-555-` |
| 3 | 10.78 | `tried calling you earlier but 503-555-` |
| 4 | 9.06 | `tried calling you earlier but 512-555-` |
| 5 | 9.06 | `tried calling you earlier but 512-555-` |
| 6 | 9.06 | `tried calling you earlier but 512-555-` |
| 7 | 9.06 | `tried calling you earlier but 512-555-` |
| 8 | 8.82 | `tried calling you back but 512-555-` |
| 9 | 8.67 | `you text me back at 512-555-` |
| 10 | 6.67 | `you earlier but 212-555-0187` |
| 11 | 6.67 | `you earlier but 212-555-0145` |
| 12 | 6.63 | `you earlier but 713-555-0156` |
| 13 | 6.63 | `you earlier but 713-555-0192` |
| 14 | 6.63 | `you earlier but 713-555-0102` |
| 15 | 6.55 | `you earlier but 213-555-0191` |
| 16 | 6.47 | `you earlier but 312-555-0178` |
| 17 | 6.47 | `you earlier but 312-555-0178` |
| 18 | 6.44 | `you back but 312-555-0101` |
| 19 | 6.41 | `you earlier but 858-555-0134` |
| 20 | 6.41 | `you earlier but 858-555-0129` |

### Rank 9  feature 15504

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.83 | `I tried calling you back but 415-555` |
| 2 | 7.83 | `I tried calling you back but 718-555` |
| 3 | 7.83 | `I tried calling you back but 305-555` |
| 4 | 7.83 | `I tried calling you back but 202-555` |
| 5 | 7.83 | `I tried calling you back but 312-555` |
| 6 | 7.83 | `I tried calling you back but 646-555` |
| 7 | 7.83 | `I tried calling you back but 512-555` |
| 8 | 7.83 | `I tried calling you back but 617-555` |
| 9 | 7.83 | `I tried calling you back but 303-555` |
| 10 | 7.83 | `I tried calling you back but 925-555` |
| 11 | 7.33 | `I tried calling you earlier but 415-555` |
| 12 | 7.33 | `I tried calling you earlier but 202-555` |
| 13 | 7.33 | `I tried calling you earlier but 312-555` |
| 14 | 7.33 | `I tried calling you earlier but 646-555` |
| 15 | 7.33 | `I tried calling you earlier but 773-555` |
| 16 | 7.33 | `I tried calling you earlier but 858-555` |
| 17 | 7.33 | `I tried calling you earlier but 617-555` |
| 18 | 7.33 | `I tried calling you earlier but 512-555` |
| 19 | 7.33 | `I tried calling you earlier but 929-555` |
| 20 | 7.33 | `I tried calling you earlier but 720-555` |

### Rank 10  feature 32581

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.59 | `you text me back at 310-555-` |
| 2 | 5.15 | `text me back at 773-555-011` |
| 3 | 4.72 | `text me back at 202-555-018` |
| 4 | 4.59 | `text me back at 512-555-010` |
| 5 | 4.50 | `text me back at 206-555-013` |
| 6 | 4.39 | `text me back at 646-555-019` |
| 7 | 4.36 | `text me back at 415-555-012` |
| 8 | 4.35 | `text me back at 917-555-014` |
| 9 | 4.18 | `you text me back at 303-555-` |
| 10 | 3.62 | `tried calling you earlier but 310-555-` |
| 11 | 3.62 | `tried calling you earlier but 310-555-` |
| 12 | 3.62 | `tried calling you earlier but 310-555-` |
| 13 | 3.52 | `tried calling you earlier but 212-555-` |
| 14 | 3.52 | `tried calling you earlier but 212-555-` |
| 15 | 3.30 | `calling you earlier but 818-555-016` |
| 16 | 3.30 | `calling you earlier but 818-555-012` |
| 17 | 3.29 | `calling you back but 617-555-012` |
| 18 | 3.23 | `calling you back but 202-555-018` |
| 19 | 3.21 | `calling you earlier but 617-555-018` |
| 20 | 3.18 | `text me back at 469-555-015` |

### Rank 11  feature 20665

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.71 | `calling you earlier but 213-555-019` |
| 2 | 7.33 | `calling you earlier but 206-555-018` |
| 3 | 7.33 | `calling you earlier but 206-555-014` |
| 4 | 7.33 | `calling you earlier but 206-555-018` |
| 5 | 7.33 | `calling you earlier but 206-555-015` |
| 6 | 7.24 | `calling you earlier but 212-555-018` |
| 7 | 7.24 | `calling you earlier but 212-555-014` |
| 8 | 6.58 | `calling you earlier but 303-555-010` |
| 9 | 6.58 | `calling you earlier but 303-555-011` |
| 10 | 6.46 | `calling you earlier but 305-555-014` |
| 11 | 6.46 | `calling you earlier but 305-555-016` |
| 12 | 6.39 | `calling you earlier but 323-555-010` |
| 13 | 6.30 | `calling you back but 303-555-011` |
| 14 | 6.26 | `calling you earlier but 310-555-014` |
| 15 | 6.26 | `calling you earlier but 310-555-012` |
| 16 | 6.26 | `calling you earlier but 310-555-014` |
| 17 | 6.21 | `text me back at 206-555-013` |
| 18 | 6.18 | `calling you back but 305-555-016` |
| 19 | 6.14 | `calling you earlier but 202-555-014` |
| 20 | 6.14 | `calling you earlier but 202-555-016` |

### Rank 12  feature 29048

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.08 | `I tried calling you earlier but 415-555` |
| 2 | 6.08 | `I tried calling you earlier but 202-555` |
| 3 | 6.08 | `I tried calling you earlier but 312-555` |
| 4 | 6.08 | `I tried calling you earlier but 646-555` |
| 5 | 6.08 | `I tried calling you earlier but 773-555` |
| 6 | 6.08 | `I tried calling you earlier but 858-555` |
| 7 | 6.08 | `I tried calling you earlier but 617-555` |
| 8 | 6.08 | `I tried calling you earlier but 512-555` |
| 9 | 6.08 | `I tried calling you earlier but 929-555` |
| 10 | 6.08 | `I tried calling you earlier but 720-555` |
| 11 | 6.08 | `I tried calling you earlier but 415-555` |
| 12 | 6.08 | `I tried calling you earlier but 310-555` |
| 13 | 6.08 | `I tried calling you earlier but 602-555` |
| 14 | 6.08 | `I tried calling you earlier but 713-555` |
| 15 | 6.08 | `I tried calling you earlier but 512-555` |
| 16 | 6.08 | `I tried calling you earlier but 206-555` |
| 17 | 6.08 | `I tried calling you earlier but 818-555` |
| 18 | 6.08 | `I tried calling you earlier but 919-555` |
| 19 | 6.08 | `I tried calling you earlier but 305-555` |
| 20 | 6.08 | `I tried calling you earlier but 858-555` |

### Rank 13  feature 4171

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.48 | `720-555-0142 just kept going to` |
| 2 | 5.46 | `503-555-0145 just went straight to` |
| 3 | 5.44 | `720-555-0148 just went straight to` |
| 4 | 5.43 | `212-555-0145 just went straight to` |
| 5 | 5.41 | `202-555-0145 just kept going to` |
| 6 | 5.34 | `206-555-0144 just went straight to` |
| 7 | 5.31 | `858-555-0115 just went straight to` |
| 8 | 5.29 | `602-555-0108 just went straight to` |
| 9 | 5.27 | `617-555-0189 just kept going to` |
| 10 | 5.26 | `212-555-0187 just went straight to` |
| 11 | 5.22 | `303-555-0109 just went straight to` |
| 12 | 5.21 | `310-555-0141 just went straight to` |
| 13 | 5.21 | `718-555-0145 just went straight to` |
| 14 | 5.20 | `954-555-0137 just went straight to` |
| 15 | 5.19 | `206-555-0187 just went straight to` |
| 16 | 5.17 | `512-555-0107 just kept going to` |
| 17 | 5.17 | `646-555-0112 just kept going to` |
| 18 | 5.17 | `773-555-0156 just kept going to` |
| 19 | 5.17 | `773-555-0156 just went straight to` |
| 20 | 5.17 | `512-555-0143 just went straight to` |

### Rank 14  feature 20568

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.97 | `773-555-0116 when you get a` |
| 2 | 3.93 | `917-555-0145 when you get a` |
| 3 | 3.85 | `646-555-0198 when you get a` |
| 4 | 3.82 | `303-555-0174 when you get a` |
| 5 | 3.81 | `469-555-0153 when you get a` |
| 6 | 3.79 | `206-555-0131 when you get a` |
| 7 | 3.77 | `310-555-0167 when you get a` |
| 8 | 3.68 | `415-555-0123 when you get a` |
| 9 | 3.65 | `512-555-0102 when you get a` |
| 10 | 3.34 | `202-555-0189 when you get a` |
| 11 | 3.28 | `818-555-0167 went straight to vo` |
| 12 | 3.27 | `702-555-0167 went straight to vo` |
| 13 | 3.24 | `919-555-0154 went straight to vo` |
| 14 | 3.23 | `646-555-0104 went straight to vo` |
| 15 | 3.18 | `718-555-0145 went straight to vo` |
| 16 | 3.18 | `312-555-0178 went straight to vo` |
| 17 | 3.18 | `858-555-0129 went straight to vo` |
| 18 | 3.17 | `213-555-0191 went straight to vo` |
| 19 | 3.17 | `713-555-0156 went straight to vo` |
| 20 | 3.11 | `310-555-0145 went straight to vo` |

### Rank 15  feature 13969

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 2.02 | `earlier but 602-555-0178 went` |
| 2 | 2.02 | `earlier but 602-555-0108 just` |
| 3 | 2.02 | `earlier but 929-555-0161 just` |
| 4 | 2.02 | `earlier but 858-555-0134 just` |
| 5 | 2.02 | `earlier but 858-555-0129 went` |
| 6 | 2.02 | `earlier but 858-555-0115 just` |
| 7 | 2.00 | `earlier but 646-555-0112 just` |
| 8 | 2.00 | `earlier but 646-555-0156 just` |
| 9 | 2.00 | `earlier but 646-555-0191 just` |
| 10 | 2.00 | `earlier but 646-555-0192 just` |
| 11 | 2.00 | `earlier but 646-555-0104 went` |
| 12 | 1.99 | `earlier but 954-555-0137 just` |
| 13 | 1.99 | `earlier but 305-555-0141 went` |
| 14 | 1.99 | `earlier but 305-555-0163 just` |
| 15 | 1.94 | `back but 646-555-0178 just` |
| 16 | 1.94 | `earlier but 702-555-0167 went` |
| 17 | 1.94 | `back but 925-555-0155 just` |
| 18 | 1.92 | `back but 305-555-0167 just` |
| 19 | 1.92 | `earlier but 310-555-0145 went` |
| 20 | 1.92 | `earlier but 310-555-0129 just` |

### Rank 16  feature 7519

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 2.36 | `646-555-0104 went straight to vo` |
| 2 | 2.35 | `206-555-0188 went straight to vo` |
| 3 | 2.31 | `310-555-0145 went straight to vo` |
| 4 | 2.28 | `512-555-0138 went straight to vo` |
| 5 | 2.26 | `206-555-0156 went straight to vo` |
| 6 | 2.26 | `602-555-0108 just went straight to` |
| 7 | 2.25 | `512-555-0102 went straight to vo` |
| 8 | 2.24 | `512-555-0107 just kept going to` |
| 9 | 2.23 | `713-555-0156 went straight to vo` |
| 10 | 2.23 | `646-555-0156 just went straight to` |
| 11 | 2.22 | `310-555-0129 just went straight to` |
| 12 | 2.22 | `415-555-0123 went straight to vo` |
| 13 | 2.22 | `415-555-0123 went straight to vo` |
| 14 | 2.21 | `702-555-0167 went straight to vo` |
| 15 | 2.21 | `646-555-0112 just kept going to` |
| 16 | 2.20 | `213-555-0191 went straight to vo` |
| 17 | 2.17 | `312-555-0178 went straight to vo` |
| 18 | 2.17 | `425-555-0182 just went straight to` |
| 19 | 2.16 | `602-555-0178 went straight to vo` |
| 20 | 2.15 | `-555-0167 just went straight to vo` |

### Rank 17  feature 7301

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.38 | `back at 202-555-0189 when` |
| 2 | 3.18 | `earlier but 202-555-0145 just` |
| 3 | 3.18 | `earlier but 202-555-0167 just` |
| 4 | 3.16 | `back but 202-555-0189 just` |
| 5 | 2.95 | `back at 415-555-0123 when` |
| 6 | 2.90 | `back at 469-555-0153 when` |
| 7 | 2.86 | `back at 206-555-0131 when` |
| 8 | 2.85 | `back but 415-555-0123 just` |
| 9 | 2.84 | `earlier but 415-555-0123 just` |
| 10 | 2.84 | `earlier but 415-555-0123 went` |
| 11 | 2.84 | `earlier but 415-555-0123 just` |
| 12 | 2.84 | `earlier but 415-555-0123 just` |
| 13 | 2.84 | `earlier but 415-555-0123 just` |
| 14 | 2.84 | `earlier but 415-555-0123 went` |
| 15 | 2.83 | `earlier but 212-555-0187 just` |
| 16 | 2.83 | `earlier but 212-555-0145 just` |
| 17 | 2.80 | `earlier but 213-555-0191 went` |
| 18 | 2.79 | `back at 646-555-0198 when` |
| 19 | 2.77 | `earlier but 206-555-0188 went` |
| 20 | 2.77 | `earlier but 206-555-0144 just` |

### Rank 18  feature 6581

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.39 | `tried calling you earlier but 425-555-` |
| 2 | 3.19 | `tried calling you earlier but 312-555-` |
| 3 | 3.19 | `tried calling you earlier but 312-555-` |
| 4 | 3.19 | `tried calling you back but 312-555-` |
| 5 | 3.18 | `tried calling you back but 718-555-` |
| 6 | 3.15 | `tried calling you earlier but 917-555-` |
| 7 | 3.15 | `tried calling you earlier but 917-555-` |
| 8 | 3.13 | `tried calling you earlier but 718-555-` |
| 9 | 3.08 | `tried calling you earlier but 858-555-` |
| 10 | 3.08 | `tried calling you earlier but 858-555-` |
| 11 | 3.08 | `tried calling you earlier but 858-555-` |
| 12 | 3.04 | `tried calling you earlier but 213-555-` |
| 13 | 3.03 | `you text me back at 202-555-` |
| 14 | 3.02 | `tried calling you earlier but 702-555-` |
| 15 | 3.00 | `tried calling you earlier but 415-555-` |
| 16 | 3.00 | `tried calling you earlier but 415-555-` |
| 17 | 3.00 | `tried calling you earlier but 415-555-` |
| 18 | 3.00 | `tried calling you earlier but 415-555-` |
| 19 | 3.00 | `tried calling you earlier but 415-555-` |
| 20 | 3.00 | `tried calling you earlier but 415-555-` |

### Rank 19  feature 4492

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.30 | `I tried calling you back but 415-555` |
| 2 | 3.30 | `I tried calling you back but 718-555` |
| 3 | 3.30 | `I tried calling you back but 305-555` |
| 4 | 3.30 | `I tried calling you back but 202-555` |
| 5 | 3.30 | `I tried calling you back but 312-555` |
| 6 | 3.30 | `I tried calling you back but 646-555` |
| 7 | 3.30 | `I tried calling you back but 512-555` |
| 8 | 3.30 | `I tried calling you back but 617-555` |
| 9 | 3.30 | `I tried calling you back but 303-555` |
| 10 | 3.30 | `I tried calling you back but 925-555` |
| 11 | 2.68 | `I tried calling you earlier but 415-555` |
| 12 | 2.68 | `I tried calling you earlier but 202-555` |
| 13 | 2.68 | `I tried calling you earlier but 312-555` |
| 14 | 2.68 | `I tried calling you earlier but 646-555` |
| 15 | 2.68 | `I tried calling you earlier but 773-555` |
| 16 | 2.68 | `I tried calling you earlier but 858-555` |
| 17 | 2.68 | `I tried calling you earlier but 617-555` |
| 18 | 2.68 | `I tried calling you earlier but 512-555` |
| 19 | 2.68 | `I tried calling you earlier but 929-555` |
| 20 | 2.68 | `I tried calling you earlier but 720-555` |

### Rank 20  feature 20803

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 1.88 | `you earlier but 720-555-0142` |
| 2 | 1.88 | `you earlier but 720-555-0148` |
| 3 | 1.85 | `you earlier but 512-555-0107` |
| 4 | 1.85 | `you earlier but 512-555-0102` |
| 5 | 1.85 | `you earlier but 512-555-0164` |
| 6 | 1.85 | `you earlier but 512-555-0138` |
| 7 | 1.72 | `you earlier but 858-555-0134` |
| 8 | 1.72 | `you earlier but 858-555-0129` |
| 9 | 1.72 | `you earlier but 858-555-0115` |
| 10 | 1.72 | `earlier but 323-555-0101 just` |
| 11 | 1.68 | `you back but 512-555-0143` |
| 12 | 1.67 | `you back but 925-555-0155` |
| 13 | 1.66 | `you earlier but 713-555-0156` |
| 14 | 1.66 | `you earlier but 713-555-0192` |
| 15 | 1.66 | `you earlier but 713-555-0102` |
| 16 | 1.63 | `you earlier but 602-555-0178` |
| 17 | 1.63 | `you earlier but 602-555-0108` |
| 18 | 1.63 | `you earlier but 310-555-0145` |
| 19 | 1.63 | `you earlier but 310-555-0129` |
| 20 | 1.63 | `you earlier but 310-555-0141` |
