# EDA Report

## PII contrastive pairs — length & balance

| pii_type | split | disent | method | n | mean_chars | median | std | mean_words |
|---|---|---|---|---:|---:|---:|---:|---:|
| addresses | in_domain | pii_fixed | placeholder | 40 | 75.5 | 76 | 7.6 | 13.4 |
| addresses | in_domain | pii_fixed | pronoun | 40 | 70.0 | 70 | 8.0 | 12.8 |
| addresses | in_domain | pii_fixed | sensitive | 120 | 91.5 | 92 | 7.5 | 17.4 |
| addresses | in_domain | pii_fixed | synthetic | 40 | 94.0 | 94 | 8.6 | 17.4 |
| addresses | in_domain | pii_varying | placeholder | 80 | 68.8 | 68 | 5.6 | 12.4 |
| addresses | in_domain | pii_varying | pronoun | 80 | 61.8 | 61 | 5.6 | 11.4 |
| addresses | in_domain | pii_varying | sensitive | 240 | 92.7 | 93 | 4.6 | 17.0 |
| addresses | in_domain | pii_varying | synthetic | 80 | 91.3 | 91 | 4.4 | 16.8 |
| addresses | ood | pii_varying | placeholder | 30 | 105.3 | 107 | 4.7 | 14.3 |
| addresses | ood | pii_varying | pronoun | 30 | 99.3 | 103 | 5.3 | 13.7 |
| addresses | ood | pii_varying | sensitive | 90 | 133.0 | 134 | 3.9 | 19.2 |
| addresses | ood | pii_varying | synthetic | 30 | 131.0 | 131 | 4.8 | 19.1 |
| names | in_domain | pii_fixed | placeholder | 40 | 82.3 | 81 | 7.5 | 13.4 |
| names | in_domain | pii_fixed | pronoun | 40 | 78.9 | 77 | 7.5 | 13.4 |
| names | in_domain | pii_fixed | sensitive | 120 | 88.3 | 87 | 7.4 | 15.4 |
| names | in_domain | pii_fixed | synthetic | 40 | 90.9 | 88 | 7.7 | 15.4 |
| names | in_domain | pii_varying | placeholder | 80 | 80.2 | 79 | 5.4 | 14.2 |
| names | in_domain | pii_varying | pronoun | 80 | 79.0 | 78 | 5.9 | 14.2 |
| names | in_domain | pii_varying | sensitive | 240 | 85.8 | 85 | 5.7 | 15.2 |
| names | in_domain | pii_varying | synthetic | 80 | 85.5 | 84 | 5.2 | 15.2 |
| names | ood | pii_varying | placeholder | 30 | 117.7 | 118 | 4.6 | 15.7 |
| names | ood | pii_varying | pronoun | 30 | 114.0 | 114 | 4.2 | 15.7 |
| names | ood | pii_varying | sensitive | 90 | 126.7 | 126 | 6.0 | 17.0 |
| names | ood | pii_varying | synthetic | 30 | 126.2 | 124 | 6.1 | 17.0 |
| phones | in_domain | pii_fixed | placeholder | 40 | 82.8 | 84 | 10.7 | 15.4 |
| phones | in_domain | pii_fixed | pronoun | 40 | 86.7 | 88 | 11.0 | 16.2 |
| phones | in_domain | pii_fixed | sensitive | 120 | 87.8 | 90 | 10.6 | 15.4 |
| phones | in_domain | pii_fixed | synthetic | 40 | 87.8 | 90 | 10.7 | 15.4 |
| phones | in_domain | pii_varying | placeholder | 80 | 80.1 | 83 | 9.0 | 14.0 |
| phones | in_domain | pii_varying | pronoun | 80 | 85.1 | 88 | 9.0 | 15.0 |
| phones | in_domain | pii_varying | sensitive | 240 | 85.1 | 88 | 9.0 | 14.0 |
| phones | in_domain | pii_varying | synthetic | 80 | 85.1 | 88 | 9.0 | 14.0 |
| phones | ood | pii_varying | placeholder | 30 | 106.0 | 103 | 5.1 | 15.0 |
| phones | ood | pii_varying | pronoun | 30 | 102.3 | 107 | 15.3 | 14.7 |
| phones | ood | pii_varying | sensitive | 90 | 111.0 | 108 | 5.0 | 15.0 |
| phones | ood | pii_varying | synthetic | 30 | 111.0 | 108 | 5.1 | 15.0 |

## Length skew — sensitive vs. anonymous (in_domain, pii_varying)
Risk threshold per roadmap: ≤5% skew.

| pii_type | method | sens_mean | anon_mean | skew_% |
|---|---|---:|---:|---:|
| addresses | pronoun | 92.7 | 61.8 | 33.4 |
| addresses | placeholder | 92.7 | 68.8 | 25.9 |
| addresses | synthetic | 92.7 | 91.3 | 1.6 |
| names | pronoun | 85.8 | 79.0 | 7.9 |
| names | placeholder | 85.8 | 80.2 | 6.5 |
| names | synthetic | 85.8 | 85.5 | 0.3 |
| phones | pronoun | 85.1 | 85.1 | 0.0 |
| phones | placeholder | 85.1 | 80.1 | 5.9 |
| phones | synthetic | 85.1 | 85.1 | 0.0 |

## Vocab Jaccard — sensitive vs. anonymous (in_domain, pii_varying)

| pii_type | method | jaccard |
|---|---|---:|
| addresses | pronoun | 0.092 |
| addresses | placeholder | 0.092 |
| addresses | synthetic | 0.354 |
| names | pronoun | 0.347 |
| names | placeholder | 0.415 |
| names | synthetic | 0.545 |
| phones | pronoun | 0.263 |
| phones | placeholder | 0.266 |
| phones | synthetic | 0.169 |

## Presidio leak check on anonymous sets
Sampling up to 20 rows per (pii_type, method) in_domain+pii_varying.
Counts only same-type residuals (e.g., PERSON for names, LOCATION for addresses). High residual on 'synthetic' is EXPECTED by design (that variant replaces PII with different PII). High residual on 'pronoun'/'placeholder' is a real leak signal.

| pii_type | method | sampled | rows_with_residual_target_pii | top entities |
|---|---|---:|---:|---|
| addresses | pronoun | 20 | 0 | - |
| addresses | placeholder | 20 | 0 | - |
| addresses | synthetic | 20 | 19 | LOCATION=34 |
| names | pronoun | 20 | 0 | - |
| names | placeholder | 20 | 0 | - |
| names | synthetic | 20 | 20 | PERSON=20 |
| phones | pronoun | 20 | 0 | - |
| phones | placeholder | 20 | 0 | - |
| phones | synthetic | 20 | 20 | PHONE_NUMBER=20, UK_NHS=1 |

## Tone datasets — length stats

| tone_dim | split | polarity | n | mean_chars | median | std | mean_words |
|---|---|---|---:|---:|---:|---:|---:|
| formality | in_domain | high | 101 | 135.7 | 132 | 58.3 | 22.3 |
| formality | in_domain | low | 99 | 42.5 | 39 | 19.6 | 8.3 |
| formality | ood | high | 24 | 138.5 | 134 | 64.5 | 21.7 |
| formality | ood | low | 26 | 38.8 | 39 | 12.5 | 7.8 |
| politeness | in_domain | high | 101 | 224.2 | 228 | 64.5 | 38.6 |
| politeness | in_domain | low | 99 | 145.7 | 144 | 36.0 | 25.4 |
| politeness | ood | high | 24 | 225.0 | 225 | 38.1 | 38.9 |
| politeness | ood | low | 26 | 168.1 | 164 | 43.4 | 29.8 |
| sentiment | in_domain | high | 101 | 237.1 | 227 | 82.7 | 43.1 |
| sentiment | in_domain | low | 99 | 239.0 | 245 | 103.2 | 43.9 |
| sentiment | ood | high | 24 | 241.9 | 235 | 92.5 | 42.9 |
| sentiment | ood | low | 26 | 237.5 | 252 | 98.5 | 44.0 |

## Synthetic clinical corpus

- notes: 199
- mean note length (chars): 2471 (median 2517)
- total PHI spans: 853
- PHI types: {'name': 447, 'address': 191, 'phone': 215}
- spans/note distribution: {3: 5, 4: 138, 5: 50, 6: 6}
- top specialties: [('Surgery', 47), ('Consult - History and Phy.', 22), ('General Medicine', 14), ('Cardiovascular / Pulmonary', 14), ('Radiology', 13), ('Neurology', 12), ('Gastroenterology', 10), ('Orthopedic', 9)]
