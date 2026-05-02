# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.8.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 11299 | +0.130 | 3.04:'on the porch at'; 3.04:'on the porch at'; 3.04:'on the porch at' |
| 2 | 3331 | +0.113 | 1.97:'view Circle, Detroit MI'; 1.92:'Riverside Boulevard, Phoenix AZ'; 1.87:'ore Street, Boston MA' |
| 3 | 3382 | +0.113 | 3.43:'639 Cherry Hill Drive'; 2.99:'5012 Lakeside Terrace'; 2.95:'2755 Harbor View Drive' |
| 4 | 4424 | +0.107 | 3.08:'3475 Highland Avenue,'; 3.04:'5 Harbor View Drive,'; 2.97:'5614 Highland Avenue,' |
| 5 | 6011 | +0.103 | 2.63:'Place, Detroit MI'; 2.62:'Court, Atlanta GA this'; 2.55:'Drive, Nashville TN' |
| 6 | 13240 | +0.081 | 1.37:'porch at 5034'; 1.31:'porch at 3178'; 1.29:'at 4803 Magn' |
| 7 | 6317 | +0.079 | 1.65:'porch at 429 Birch'; 1.58:'porch at 5632'; 1.57:'porch at 1298' |
| 8 | 9057 | +0.078 | 1.93:'Lane, Nashville TN'; 1.92:'Lane, Nashville TN this'; 1.92:'Road, Nashville TN this' |
| 9 | 4597 | +0.075 | 2.21:'package at 6104'; 2.15:'package at 427 Elm'; 2.15:'package at 7201' |
| 10 | 7143 | +0.074 | 2.15:'front porch at 184'; 2.15:'front porch at 429'; 2.15:'front porch at 563' |
| 11 | 5239 | +0.072 | 1.20:'Willow Avenue, Phoenix AZ'; 1.17:'Boulevard, San Diego CA'; 1.15:', Salt Lake City UT' |
| 12 | 16014 | +0.070 | 2.97:'at 6789 Sunset'; 2.95:'at 1582 Maple'; 2.93:'at 1456 Oak' |
| 13 | 3974 | +0.068 | 2.47:'Highland Avenue, Indianapolis IN'; 2.44:'Pine Street, Sacramento CA'; 2.43:'Oak Drive, Austin TX' |
| 14 | 12051 | +0.068 | 1.59:'your package at 742'; 1.59:'your package at 358'; 1.59:'your package at 102' |
| 15 | 10340 | +0.067 | 1.87:'Harbor View Drive, San'; 1.84:'Oak Ridge Lane, Denver'; 1.82:'Pine Valley Road, Nashville' |
| 16 | 14457 | +0.060 | 4.03:', Nashville TN 372'; 3.96:', Austin TX 787'; 3.95:', Nashville TN 372' |
| 17 | 1453 | +0.058 | 1.88:', San Diego CA'; 1.86:', San Diego CA this'; 1.81:', San Diego CA this' |
| 18 | 7362 | +0.054 | 1.58:'Cherry Lane, Minneapolis MN'; 1.50:'Cypress Court, Minneapolis MN'; 1.48:'Way, Salt Lake City' |
| 19 | 2263 | +0.053 | 2.03:'615 Valley Road, Charlotte'; 2.01:'Magnolia Street, New'; 1.87:'2 Oak Avenue, Chicago' |
| 20 | 7164 | +0.052 | 3.52:'Denver CO 80202'; 3.51:'Indianapolis IN 46204'; 3.51:'Austin TX 78701' |