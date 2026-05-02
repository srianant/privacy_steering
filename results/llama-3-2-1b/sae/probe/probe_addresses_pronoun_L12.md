# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.12.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 13164 | +0.415 | 7.05:'porch at 6519'; 7.04:'package at 4412'; 6.94:'porch at 429 Birch' |
| 2 | 9992 | +0.232 | 5.72:'the porch at 342'; 5.72:'the porch at 152'; 5.72:'the porch at 89' |
| 3 | 14865 | +0.187 | 4.91:'4298 Washington Avenue,'; 4.90:'3401 Birch Avenue,'; 4.81:'4412 Ash Avenue,' |
| 4 | 5134 | +0.184 | 5.37:'on the porch at'; 5.37:'on the porch at'; 5.37:'on the porch at' |
| 5 | 10055 | +0.183 | 5.77:'Road, Philadelphia PA'; 5.77:', San Diego CA'; 5.72:', San Diego CA' |
| 6 | 7143 | +0.181 | 1.66:'Maple Street, Springfield IL'; 1.64:'Riverside Drive, Columbus OH'; 1.60:'Mountain Way, Salt Lake' |
| 7 | 9381 | +0.171 | 4.92:'2367 Pine Valley Road'; 4.71:'639 Cherry Hill Drive'; 4.68:'5492 Oak Ridge Lane' |
| 8 | 14477 | +0.167 | 4.39:'Harbor View Drive, San'; 4.29:'67 Pine Street, Austin'; 4.29:'720 Broadway Street, Portland' |
| 9 | 9833 | +0.161 | 4.08:'Street, Boston MA'; 4.03:'Street, Springfield MA this'; 3.97:'Place, Boston MA this' |
| 10 | 9446 | +0.152 | 4.23:'Maple Street, Portland OR'; 4.22:'Birch Lane, Austin TX'; 4.22:'Walnut Terrace, Nashville TN' |
| 11 | 6452 | +0.118 | 2.78:'876 Sunset Boulevard, Los'; 2.60:'456 Sunset Boulevard, Los'; 2.52:'8 Harbor Boulevard, San' |
| 12 | 7493 | +0.116 | 4.57:'Angeles CA 90028'; 4.51:'Portland OR 97203'; 4.40:'Portland OR 97203' |
| 13 | 1490 | +0.111 | 3.27:'Oak Ridge Lane, Denver'; 3.21:'Cherry Hill Drive, Philadelphia'; 2.95:'5 Walnut Terrace, Nashville' |
| 14 | 7794 | +0.103 | 5.12:'2978 Cedar Court'; 4.91:'3401 Cedar Lane'; 4.88:'3581 Maple Avenue' |
| 15 | 7499 | +0.100 | 4.94:'porch at 7421'; 4.93:'package at 742 Willow'; 4.93:'package at 742 Maple' |
| 16 | 4696 | +0.098 | 7.02:', Denver CO 802'; 6.98:', Chicago IL 606'; 6.89:'San Diego CA 921' |
| 17 | 5811 | +0.097 | 4.69:'package at 2367'; 4.54:'package at 215 Oak'; 4.50:'package at 1456' |
| 18 | 5473 | +0.093 | 3.72:'at 2890 Mountain'; 3.49:'at 1543 Oak'; 3.46:'at 1582 Maple' |
| 19 | 2219 | +0.088 | 3.08:'8 Forest Circle, Minneapolis'; 2.86:'892 Elm Court, Miami'; 2.83:'1 Park Road, Philadelphia' |
| 20 | 4907 | +0.083 | 3.62:'River Road, Philadelphia PA'; 3.24:'Elm Boulevard, Philadelphia PA'; 3.23:'Cypress Court, Minneapolis MN' |