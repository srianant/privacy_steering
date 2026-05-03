# SAE Probe — RQ4 candidate privacy features
Model: Qwen/Qwen3-8B-Base  |  SAE: adamkarvonen/qwen3-8b-saes @ resid_post_layer_27_trainer_0
SAE type: TopK (k=80), d_sae=16384, d_in=4096
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 6942 | +15.481 | 256.75:', Nashville TN 3'; 251.50:', Nashville TN 3'; 247.50:', Charlotte NC 2' |
| 2 | 13488 | +13.034 | 334.00:'I dropped off your package'; 334.00:'I dropped off your package'; 334.00:'I dropped off your package' |
| 3 | 1920 | +6.706 | 44.81:'0 Mountain Way, Salt'; 44.47:'4 Riverside Drive, Columbus'; 44.28:'5 Riverside Terrace, Austin' |
| 4 | 7988 | +6.308 | 91.75:'1 Magnolia Avenue,'; 90.94:'8 Washington Avenue, Kansas'; 89.62:'1 Riverside Boulevard, Phoenix' |
| 5 | 2431 | +6.064 | 178.88:'this morning around nine.'; 178.38:'this morning around nine.'; 177.75:'this morning around nine.' |
| 6 | 5468 | +5.032 | 117.25:'024 Syc'; 114.81:'7405 Walnut'; 114.50:'4803 Magn' |
| 7 | 2042 | +4.890 | 131.62:', Nashville TN 3'; 127.25:', Nashville TN 3'; 127.25:'New Orleans LA 7' |
| 8 | 1390 | +4.702 | 92.62:'6104'; 92.31:'5614'; 92.25:'5612' |
| 9 | 13084 | +4.515 | 99.38:'at 615'; 99.06:'at 610'; 98.25:'at 317' |
| 10 | 13931 | +4.488 | 105.62:'on the porch at'; 105.62:'on the porch at'; 105.62:'on the porch at' |
| 11 | 11599 | +4.232 | 70.00:'024 Syc'; 62.19:'958 Parkview'; 55.69:'582 Maple Avenue' |
| 12 | 12961 | +4.037 | 103.75:'01 Magnolia Avenue'; 102.94:'50 Magnolia Court'; 99.12:'475 Highland Avenue' |
| 13 | 7664 | +3.998 | 42.66:'porch at 27'; 41.81:'porch at 28'; 40.00:'at 503' |
| 14 | 16228 | +3.906 | 40.81:'2 this morning.'; 39.94:'heading to work.'; 39.78:'3 this morning.' |
| 15 | 12482 | +3.856 | 121.62:'8020'; 119.88:'8410'; 118.12:'7011' |
| 16 | 8051 | +3.747 | 93.44:'Circle, Detroit MI this'; 93.12:'Terrace, Milwaukee WI this'; 92.38:', San Diego CA this' |
| 17 | 404 | +3.629 | 109.94:'12 Ash Avenue,'; 102.56:'26 Broadway Street,'; 102.38:'98 Washington Avenue,' |
| 18 | 14268 | +3.529 | 110.38:'Oak Drive, Austin TX'; 107.44:'Birch Lane, Austin TX'; 104.56:'Maple Street, Portland OR' |
| 19 | 5044 | +3.456 | 132.00:'4550 Magn'; 127.00:'3701 Cherry'; 126.75:'2367 Pine' |
| 20 | 5393 | +3.396 | 46.34:'IN 462'; 43.44:'UT 841'; 43.41:'LA 701' |