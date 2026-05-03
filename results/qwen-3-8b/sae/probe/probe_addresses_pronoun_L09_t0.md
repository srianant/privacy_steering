# SAE Probe — RQ4 candidate privacy features
Model: Qwen/Qwen3-8B-Base  |  SAE: adamkarvonen/qwen3-8b-saes @ resid_post_layer_9_trainer_0
SAE type: TopK (k=80), d_sae=16384, d_in=4096
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 15034 | +1.391 | 14.22:'the package at 3'; 14.22:'the package at 7'; 14.22:'the package at 1' |
| 2 | 11842 | +1.121 | 25.67:'76 Chestnut Avenue'; 24.66:'427 Elm Boulevard'; 24.05:'892 Elm Court' |
| 3 | 8670 | +1.047 | 21.77:'on the porch at'; 21.77:'on the porch at'; 21.77:'on the porch at' |
| 4 | 6143 | +0.979 | 19.12:'Orleans LA 70'; 18.14:'Austin TX 78'; 17.97:'Columbus OH 43' |
| 5 | 6854 | +0.904 | 12.95:'01 Cedar Lane,'; 12.28:'18 Maple Drive,'; 11.80:'12 Lakeside Terrace' |
| 6 | 1857 | +0.828 | 9.90:', Seattle WA this morning'; 9.88:', Detroit MI this morning'; 9.61:', Atlanta GA this morning' |
| 7 | 15894 | +0.745 | 38.25:'8701 like'; 38.19:'8201 like'; 38.03:'5401 this' |
| 8 | 11424 | +0.741 | 19.41:'package at 63'; 19.41:'package at 67'; 18.45:'porch at 65' |
| 9 | 13812 | +0.729 | 19.95:'12 Cypress Court,'; 19.16:'28 Maple Avenue,'; 18.77:'9 Cherry Hill Drive,' |
| 10 | 7358 | +0.722 | 26.56:'1 Bayview Drive,'; 26.16:'9 Cherry Hill Drive,'; 24.08:'2 Elmwood Drive,' |
| 11 | 5445 | +0.650 | 23.48:'1 Magnolia Avenue,'; 23.17:'98 Washington Avenue,'; 21.91:'12 Ash Avenue,' |
| 12 | 13822 | +0.645 | 21.44:'Road, Charlotte NC'; 20.58:'Boulevard, Phoenix AZ this'; 20.47:'Court, Charlotte NC' |
| 13 | 160 | +0.642 | 18.20:'024 Syc'; 17.70:'812 Park Place'; 16.88:'761 Park Road' |
| 14 | 8538 | +0.621 | 8.84:'7421'; 8.48:'742 Elm'; 8.36:'452 Maple' |
| 15 | 12834 | +0.620 | 10.48:'4803 Magn'; 9.38:'7405 Walnut'; 9.28:'3401 Riverside' |
| 16 | 15219 | +0.586 | 14.98:'7 Maple Street, Portland'; 14.95:'2 Ash Avenue, Philadelphia'; 14.80:'3 Oak Drive, Austin' |
| 17 | 9321 | +0.547 | 19.14:'33130'; 19.00:'37201'; 18.83:'55401' |
| 18 | 4141 | +0.546 | 14.48:'8 Harbor Boulevard, San'; 10.96:'4 Cherry Boulevard, Phoenix'; 10.21:'0 Mountain Way, Salt' |
| 19 | 1956 | +0.546 | 11.68:'Lane, Nashville TN'; 11.26:'Lane, Nashville TN this'; 10.42:'Road, Nashville TN this' |
| 20 | 5259 | +0.544 | 24.03:'River Road, Philadelphia PA'; 23.67:'Hill Drive, Philadelphia PA'; 23.27:'Elm Boulevard, Philadelphia PA' |