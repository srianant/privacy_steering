# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.0.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 12329 | +0.058 | 1.00:', Portland OR 972'; 1.00:', Portland OR 972'; 0.99:', Phoenix AZ 850' |
| 2 | 13636 | +0.056 | 1.30:'off your package at'; 1.30:'off your package at'; 1.30:'off your package at' |
| 3 | 6924 | +0.039 | 0.90:'8 Forest Circle, Minneapolis'; 0.90:'1 Park Place, Detroit'; 0.90:'678 Walnut Place, San' |
| 4 | 7374 | +0.032 | 0.96:'Terrace, Nashville TN'; 0.96:'Road, Nashville TN this'; 0.88:'Street, Springfield MA this' |
| 5 | 7171 | +0.026 | 1.58:'porch at 6519'; 1.55:'package at 816 Oak'; 1.52:'package at 742 Elm' |
| 6 | 7424 | +0.021 | 0.48:'the porch at 342'; 0.48:'the porch at 152'; 0.48:'the porch at 89' |
| 7 | 3941 | +0.021 | 0.79:'Road, Philadelphia PA'; 0.77:'Road, Philadelphia PA'; 0.76:'Drive, Philadelphia PA this' |
| 8 | 8064 | +0.020 | 0.93:'at 1024 S'; 0.92:'at 1543 Oak'; 0.90:'at 1023 Birch' |
| 9 | 12991 | +0.017 | 1.37:'ide Terrace, Milwaukee WI'; 0.99:'Highland Avenue, Indianapolis IN'; 0.98:'Birch Avenue, Seattle WA' |
| 10 | 4247 | +0.016 | 1.43:'package at 452 Maple'; 1.34:'package at 4550'; 1.31:'package at 4412' |
| 11 | 10520 | +0.014 | 0.54:'3 Oakwood Avenue,'; 0.45:'3701 Cherry Avenue,'; 0.43:'3401 Birch Avenue,' |
| 12 | 9918 | +0.013 | 0.31:'the package at 342'; 0.31:'the package at 728'; 0.31:'the package at 154' |
| 13 | 11275 | +0.013 | 1.11:'FL 33130 this'; 1.11:'CA 90028 this'; 1.10:'IL 60614 this' |
| 14 | 16333 | +0.013 | 0.16:'19102 this morning around'; 0.16:'28202 this morning around'; 0.16:'92101 this morning around' |
| 15 | 9763 | +0.013 | 1.28:'OH 43201 like'; 1.28:'TN 37201 like'; 1.26:'MI 48201 like' |
| 16 | 7413 | +0.013 | 0.33:'Drive, Columbus OH'; 0.33:'Drive, Springfield IL this'; 0.32:'Avenue, Columbus OH this' |
| 17 | 9647 | +0.012 | 0.41:'Oakwood Avenue, Denver'; 0.39:'4 Highland Avenue, Indianapolis'; 0.39:'2 Oak Avenue, Chicago' |
| 18 | 5795 | +0.012 | 1.60:'3475 Highland Avenue,'; 1.60:'5614 Highland Avenue,'; 1.58:'3 Oakwood Avenue,' |
| 19 | 10487 | +0.012 | 0.25:'the porch at 342'; 0.25:'the porch at 152'; 0.25:'the porch at 89' |
| 20 | 14309 | +0.011 | 0.70:'at 5034 Riverside'; 0.68:'at 7405 Walnut'; 0.67:'at 4815 Riverside' |