# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.3.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v0_minimal  |  n_pairs: 50

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 12165 | +0.137 | 1.78:'3301 Oak Boulevard'; 1.78:'at 601 Cedar Lane'; 1.74:'2134 Oak Boulevard' |
| 2 | 4816 | +0.136 | 1.10:'<|begin_of_text|>Utilities transferred'; 1.03:'<|begin_of_text|>The clinic relocated'; 1.03:'<|begin_of_text|>The clinic relocated' |
| 3 | 4849 | +0.134 | 2.11:'Court, Nashville TN.'; 2.07:'Road, Nashville TN.'; 2.05:'Boulevard, Nashville TN.' |
| 4 | 3165 | +0.116 | 2.28:'9 Maple Avenue, Portland'; 2.28:'128 Birch Road, Milwaukee'; 2.17:'0 Pine Street, Dallas' |
| 5 | 5370 | +0.108 | 1.75:'were mailed to 593'; 1.73:'was delivered to 742'; 1.73:'was delivered to 742' |
| 6 | 2172 | +0.104 | 1.92:'901 Spruce Avenue,'; 1.91:'2 Spruce Avenue,'; 1.90:'9205 Highland Avenue,' |
| 7 | 4057 | +0.102 | 2.20:'Spring Court, Atlanta GA'; 2.17:'Birch Boulevard, Atlanta GA'; 2.09:'Ridge Road, Atlanta GA' |
| 8 | 8151 | +0.085 | 1.57:'Circle, Miami FL.'; 1.43:'Street, Philadelphia PA.'; 1.39:'Avenue, Philadelphia PA.' |
| 9 | 6028 | +0.068 | 2.03:'128 Birch Road,'; 1.97:'0 Mountain View Road,'; 1.81:'356 Valley Road,' |
| 10 | 8815 | +0.068 | 1.75:'1829 Maple Drive'; 1.75:'to 593 Oak Boulevard'; 1.70:'1823 Maple Drive' |
| 11 | 4972 | +0.062 | 0.75:'Circle, San Diego CA'; 0.72:'Walnut Court, Tampa FL'; 0.70:'Cedar Parkway, Indianapolis IN' |
| 12 | 10552 | +0.059 | 2.09:'at 1589 Maple'; 1.82:'at 1523 Maple'; 1.82:'at 1203 Hick' |
| 13 | 5372 | +0.055 | 0.85:'6734 Walnut Circle'; 0.84:'9205 Highland Avenue,'; 0.81:'3301 Oak Boulevard' |
| 14 | 14883 | +0.048 | 0.93:'Lake City UT.'; 0.92:'Las Vegas NV.'; 0.91:', Chicago IL.' |
| 15 | 3467 | +0.045 | 1.66:'at 3421 Cedar'; 1.64:'at 4125 Industrial'; 1.60:'at 2847 Willow' |
| 16 | 6647 | +0.043 | 0.80:'Lane, Minneapolis MN.'; 0.77:'Lane, Phoenix AZ.'; 0.76:'Street, Boston MA.' |
| 17 | 7222 | +0.043 | 0.93:'to 901 Spruce'; 0.85:'at 217 Spring Court'; 0.76:'to 356 Valley Road' |
| 18 | 6812 | +0.042 | 1.04:'8920 Pine Street'; 1.01:'1203 Hickory'; 0.95:'4102 Spruce' |
| 19 | 7080 | +0.041 | 1.80:'at 8764 Ridge'; 1.78:'at 6738 Birch'; 1.78:'at 9205 Highland' |
| 20 | 15792 | +0.038 | 0.72:'Ash Terrace, San Diego'; 0.69:'Willow Circle, San Diego'; 0.65:'Sunset Drive, Las Vegas' |