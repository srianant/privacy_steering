# SAE Probe — RQ4 candidate privacy features
Model: Qwen/Qwen3-8B-Base  |  SAE: adamkarvonen/qwen3-8b-saes @ resid_post_layer_18_trainer_0
SAE type: TopK (k=80), d_sae=16384, d_in=4096
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 923 | +2.219 | 14.10:'8201 like'; 13.77:'3201 like'; 13.71:'2101 like' |
| 2 | 10836 | +1.967 | 19.09:'4803 Magn'; 17.25:'7405 Walnut'; 17.19:'6519 Sunset' |
| 3 | 5709 | +1.548 | 12.93:'14 this morning.'; 12.89:'01 this morning.'; 12.86:'12 this morning.' |
| 4 | 2692 | +1.511 | 11.27:'847 Maple Street'; 10.99:'78 Harbor Boulevard,'; 10.80:'74 Cherry Boulevard,' |
| 5 | 4653 | +1.369 | 29.59:'MA 021'; 29.06:'19102'; 28.16:'43201' |
| 6 | 14704 | +1.368 | 30.86:'on the porch at'; 30.86:'on the porch at'; 30.86:'on the porch at' |
| 7 | 2664 | +1.350 | 25.19:'5492'; 25.06:'3581 Maple'; 24.25:'3401 Riverside' |
| 8 | 8249 | +1.304 | 7.16:'this morning before heading to'; 6.44:'this morning before heading to'; 6.38:'this morning before heading to' |
| 9 | 14410 | +1.256 | 52.41:'37201'; 51.62:'37203'; 51.47:'46204' |
| 10 | 15055 | +1.242 | 39.72:'Diego CA 92'; 38.88:'Phoenix AZ 85'; 38.59:'Indianapolis IN 46' |
| 11 | 5491 | +1.197 | 23.53:'Ridge Lane, Denver CO'; 23.42:'Avenue, San Diego CA'; 22.67:'Avenue, Kansas City MO' |
| 12 | 7049 | +1.183 | 42.78:'92 Oak Ridge Lane'; 42.53:'01 Magnolia Avenue'; 38.00:'03 Magnolia Street' |
| 13 | 11549 | +1.182 | 28.34:'9 Cherry Hill Drive,'; 27.67:'14 Highland Avenue,'; 27.36:'75 Highland Avenue,' |
| 14 | 9637 | +1.139 | 8.26:'2108 this'; 8.02:'2 Willow Creek Drive,'; 7.81:'2101 this' |
| 15 | 9925 | +1.031 | 70.38:'I left the package on'; 70.38:'I left the package on'; 70.38:'I left the package on' |
| 16 | 15085 | +1.029 | 30.39:'Avenue, Detroit MI this'; 29.80:'Circle, Detroit MI this'; 29.30:', Kansas City MO this' |
| 17 | 4943 | +0.896 | 20.39:'01 Magnolia Avenue'; 20.28:'405 Walnut Terrace'; 19.62:'678 Walnut Place' |
| 18 | 11091 | +0.892 | 23.47:'9 Sunset Drive, San'; 23.08:'Bayview Drive, San'; 23.03:'8 Forest Circle, Minneapolis' |
| 19 | 7839 | +0.884 | 18.67:'7201 Magn'; 17.64:'3401 Riverside'; 16.95:'614 Highland Avenue' |
| 20 | 14294 | +0.804 | 14.72:'429 Birch Lane'; 12.12:'527 Birch Lane'; 11.70:'19 Aspen Circle,' |