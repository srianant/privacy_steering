# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l12r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 15375 | +0.654 | 12.19:'at 1823 Oak'; 11.76:'at 1958 Park'; 11.62:'at 2890 Mountain' |
| 2 | 28715 | +0.515 | 5.18:'porch at 3174'; 5.00:'porch at 6519'; 4.92:'1847 Maple Street,' |
| 3 | 5607 | +0.502 | 4.71:'CA 92101 this'; 4.70:'CA 90028 this'; 4.70:'NC 28202 this' |
| 4 | 26352 | +0.459 | 5.24:'UT 84101 like'; 5.21:'97203 this morning'; 5.18:'90028 this morning' |
| 5 | 8663 | +0.438 | 8.76:', Springfield IL this morning'; 8.67:', Phoenix AZ this morning'; 8.59:', Columbus OH this morning' |
| 6 | 31855 | +0.431 | 11.30:'Avenue, Indianapolis IN'; 11.10:'Salt Lake City UT'; 10.92:'Drive, Denver CO this' |
| 7 | 22631 | +0.406 | 5.90:'1026 Broadway Street,'; 5.36:'2945 Pine Street,'; 5.06:'2761 Park Road,' |
| 8 | 22622 | +0.404 | 6.84:'Highland Avenue, Detroit MI'; 6.55:'Pine Street, Sacramento CA'; 6.44:'Maple Street, Portland OR' |
| 9 | 13632 | +0.399 | 8.84:', Las Vegas NV this'; 8.77:'Lane, Houston TX this'; 8.77:'Lane, Denver CO this' |
| 10 | 13868 | +0.380 | 5.39:'89 Cedar Court, Austin'; 4.69:'0 Mountain Way, Salt'; 4.64:'2 Pine Street, Miami' |
| 11 | 13878 | +0.307 | 7.82:'ide Terrace, Milwaukee WI'; 7.47:'Way, Salt Lake City'; 7.44:'Park Place, Detroit MI' |
| 12 | 30413 | +0.304 | 6.44:'89 Cedar Court,'; 5.85:'1527 Birch Lane,'; 5.76:'615 Valley Road,' |
| 13 | 22389 | +0.278 | 8.56:'Harbor View Drive, San'; 8.21:'Magnolia Avenue, San'; 8.04:'1 Riverside Boulevard, Phoenix' |
| 14 | 27445 | +0.277 | 4.41:'the porch at 342'; 4.41:'the porch at 152'; 4.41:'the porch at 89' |
| 15 | 9548 | +0.247 | 4.53:'Harbor View Drive, San'; 3.91:'Pine Valley Road, Nashville'; 3.86:'Magnolia Street, New' |
| 16 | 22609 | +0.239 | 3.96:'the porch at 342'; 3.96:'the porch at 152'; 3.96:'the porch at 89' |
| 17 | 12222 | +0.236 | 5.26:'Court, Atlanta GA this'; 5.17:'Street, Portland OR'; 5.12:'Street, Boston MA this' |
| 18 | 9559 | +0.226 | 7.07:'at 89 Cedar Court'; 7.04:'1845 Spruce'; 7.02:'at 89 Sunset Lane' |
| 19 | 28438 | +0.210 | 4.05:', Columbus OH this morning'; 3.96:', Springfield IL this morning'; 3.94:'Las Vegas NV this morning' |
| 20 | 29994 | +0.206 | 5.89:'3174 Cherry Boulevard,'; 5.48:'LA 70112 this'; 5.32:'7405 Walnut Terrace,' |