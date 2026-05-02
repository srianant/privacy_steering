# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.3.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 12165 | +0.115 | 2.07:'1476 Chestnut Avenue'; 1.93:'at 892 Elm Court'; 1.89:'at 427 Elm Boulevard' |
| 2 | 4816 | +0.083 | 0.82:'Sunset Lane, Nashville TN'; 0.80:'package at 728 Maple'; 0.80:'package at 2755' |
| 3 | 4849 | +0.082 | 2.22:'Drive, Springfield IL this'; 2.21:'Drive, Springfield IL this'; 2.21:'Street, Springfield IL this' |
| 4 | 11763 | +0.081 | 2.40:'Diego CA 92101'; 2.31:'Diego CA 92101'; 2.31:'Minneapolis MN 55401' |
| 5 | 2172 | +0.071 | 2.11:'ycamore Street,'; 2.10:'3475 Highland Avenue,'; 2.00:'742 Willow Creek Drive,' |
| 6 | 13581 | +0.067 | 1.60:'the front porch at'; 1.60:'the front porch at'; 1.60:'the front porch at' |
| 7 | 5370 | +0.062 | 1.40:'the package at 342'; 1.40:'the package at 728'; 1.40:'the package at 154' |
| 8 | 2701 | +0.060 | 0.56:'78701 like you asked'; 0.54:'84101 like you asked'; 0.54:'80202 like you asked' |
| 9 | 4527 | +0.059 | 1.38:'front porch at 184'; 1.38:'front porch at 429'; 1.38:'front porch at 563' |
| 10 | 3165 | +0.058 | 1.86:'Pine Valley Road, Nashville'; 1.72:'Oak Ridge Lane, Denver'; 1.67:'Spruce Road, Portland' |
| 11 | 4057 | +0.054 | 2.28:'Jefferson Court, Atlanta GA'; 2.19:'Cedar Court, Atlanta GA'; 1.88:'Willow Lane, Denver CO' |
| 12 | 8151 | +0.054 | 1.44:'Drive, Philadelphia PA this'; 1.43:'Drive, Springfield IL this'; 1.41:'Lane, Miami FL this' |
| 13 | 13999 | +0.048 | 3.18:'MA 02108 this'; 3.16:'OR 97203 this'; 3.16:'IL 60614 this' |
| 14 | 6647 | +0.043 | 0.89:'Court, Minneapolis MN this'; 0.85:'Lane, Minneapolis MN this'; 0.84:'Way, Minneapolis MN' |
| 15 | 3424 | +0.042 | 1.16:'package at 2367'; 1.03:'package at 4412'; 1.02:'porch at 5632' |
| 16 | 6028 | +0.041 | 1.90:'7 Pine Valley Road,'; 1.87:'615 Valley Road,'; 1.74:'1023 Birch Road,' |
| 17 | 10552 | +0.038 | 2.14:'at 1456 Oak'; 2.08:'at 1543 Oak'; 2.07:'at 1582 Maple' |
| 18 | 5372 | +0.037 | 0.96:'7421 Park Place'; 0.94:'7201 Magnolia'; 0.93:'4550 Magnolia' |
| 19 | 3467 | +0.036 | 1.93:'at 3401 Riverside'; 1.80:'at 3401 Cedar'; 1.80:'at 3401 Birch' |
| 20 | 8815 | +0.035 | 1.81:'1823 Oakwood'; 1.76:'1847 Maple Street'; 1.74:'1543 Oak Drive' |