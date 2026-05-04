# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l7r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 29663 | +0.602 | 8.50:'Lakeside Terrace, Milwaukee'; 8.01:'88 Jefferson Court, Atlanta'; 7.72:'2 Ash Avenue, Philadelphia' |
| 2 | 24713 | +0.451 | 12.54:'olia Street, New Orleans'; 9.69:'Mountain Way, Salt Lake'; 9.43:'Harbor Boulevard, San Diego' |
| 3 | 17617 | +0.447 | 7.89:'the porch at 317'; 7.89:'the porch at 289'; 7.89:'the porch at 342' |
| 4 | 24259 | +0.436 | 11.50:'3581 Maple Avenue,'; 11.37:'3178 Harbor Boulevard,'; 11.20:'ycamore Street,' |
| 5 | 19440 | +0.426 | 12.41:'429 Birch Lane,'; 11.26:'1527 Birch Lane,'; 11.17:'89 Cedar Court,' |
| 6 | 29060 | +0.420 | 10.71:'Avenue, Indianapolis IN'; 10.67:'Road, Tampa FL this'; 10.42:'Avenue, Chicago IL' |
| 7 | 5872 | +0.420 | 13.73:'5632 Oak Avenue'; 13.67:'1298 Forest Circle'; 13.22:'3219 Aspen Circle' |
| 8 | 16871 | +0.379 | 6.40:'Aspen Circle, Las Vegas'; 5.75:'Mountain Way, Salt Lake'; 5.47:'1024 Sycam' |
| 9 | 91 | +0.368 | 4.93:'8 Washington Avenue, Kansas'; 4.56:'8 Cedar Court, Atlanta'; 4.51:'4 Highland Avenue, Indianapolis' |
| 10 | 7007 | +0.344 | 5.48:'Drive, San Diego CA'; 5.18:'Walnut Terrace, Nashville TN'; 5.05:'Elm Court, Miami FL' |
| 11 | 716 | +0.340 | 8.53:'OR 97203 this'; 8.30:'LA 70112 this'; 8.20:'OR 97203 this' |
| 12 | 32299 | +0.338 | 6.36:'Pine Street, Sacramento CA'; 6.32:'Street, New Orleans LA'; 6.09:'Birch Road, Tampa FL' |
| 13 | 10842 | +0.298 | 15.57:'at 8321 Bay'; 14.72:'at 7201 Magn'; 14.66:'at 4815 Riverside' |
| 14 | 29409 | +0.274 | 6.44:', Springfield IL this morning'; 6.42:', Denver CO this morning'; 6.20:'Lane, Charlotte NC this' |
| 15 | 26919 | +0.269 | 6.80:'the front porch at'; 6.80:'the front porch at'; 6.80:'the front porch at' |
| 16 | 13436 | +0.269 | 7.56:'MA 02108 this'; 7.40:'OR 97203 this'; 7.25:'CA 90028 this' |
| 17 | 14398 | +0.252 | 6.49:'the package at 832'; 6.48:'the package at 342'; 6.48:'the package at 728' |
| 18 | 27665 | +0.249 | 6.12:'728 Maple Avenue, Denver'; 6.11:'427 Elm Boulevard, Philadelphia'; 6.11:'1 Birch Avenue, Seattle' |
| 19 | 8370 | +0.247 | 9.07:'package at 4298'; 8.88:'package at 427 Elm'; 8.78:'package at 3219' |
| 20 | 17871 | +0.244 | 5.32:', Portland OR this morning'; 5.16:', Springfield MA this morning'; 5.06:', Columbus OH this morning' |