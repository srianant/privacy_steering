# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l5r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 9759 | +1.243 | 19.75:'at 2755 Harbor'; 18.92:'at 6519 Sunset'; 18.25:'at 5632 Oak' |
| 2 | 32754 | +0.885 | 11.79:', New Orleans LA'; 11.75:'Lane, Denver CO this'; 11.35:'Road, Nashville TN this' |
| 3 | 16041 | +0.573 | 18.11:'Austin TX 78701'; 17.00:'Austin TX 78701'; 16.39:'Philadelphia PA 19102' |
| 4 | 9408 | +0.490 | 12.19:'the front porch at'; 12.19:'the front porch at'; 12.19:'the front porch at' |
| 5 | 6075 | +0.483 | 11.44:'at 728 Maple Avenue'; 11.41:'1023 Birch Road'; 11.36:'at 452 Maple Drive' |
| 6 | 30172 | +0.439 | 10.09:'package at 3581'; 9.52:'porch at 5632'; 9.43:'package at 5632' |
| 7 | 13111 | +0.398 | 6.76:'your package at 275'; 6.76:'your package at 742'; 6.76:'your package at 358' |
| 8 | 29793 | +0.395 | 7.06:', Portland OR this morning'; 6.67:', Springfield IL this morning'; 6.53:', Springfield MA this morning' |
| 9 | 17413 | +0.369 | 5.20:'dropped off the package at'; 5.20:'dropped off the package at'; 5.20:'dropped off the package at' |
| 10 | 30046 | +0.339 | 12.60:'1476 Chestnut Avenue'; 10.19:'at 427 Elm Boulevard'; 10.00:'742 Elmwood Drive' |
| 11 | 9593 | +0.296 | 6.27:'816 Oak Drive, Boston'; 6.09:'1 Cherry Avenue, Columbus'; 6.07:'127 River Road, Philadelphia' |
| 12 | 3923 | +0.284 | 11.37:'Salt Lake City UT'; 11.11:', New Orleans LA'; 10.42:', Las Vegas NV this' |
| 13 | 6184 | +0.282 | 18.78:'NC 28202 this'; 18.70:'OR 97203 this'; 18.70:'MN 55401 this' |
| 14 | 768 | +0.273 | 7.16:'at 1456 Oak'; 6.66:'porch at 1527'; 6.53:'porch at 342 Maple' |
| 15 | 14739 | +0.273 | 6.60:'456 Sunset Boulevard, Los'; 6.57:'728 Maple Avenue, Denver'; 6.57:'742 Elm Street, Portland' |
| 16 | 8070 | +0.271 | 17.94:'7 Pine Valley Road,'; 13.73:'5 Spruce Road,'; 13.15:'615 Valley Road,' |
| 17 | 14824 | +0.240 | 6.30:'River Road, Philadelphia PA'; 6.25:'Elm Boulevard, Philadelphia PA'; 6.15:'Ash Avenue, Philadelphia PA' |
| 18 | 22691 | +0.239 | 6.11:'70112 this morning'; 5.65:'92101 this morning'; 5.40:'84101 like you' |
| 19 | 11565 | +0.217 | 4.95:'front porch at 651'; 4.95:'front porch at 480'; 4.95:'front porch at 184' |
| 20 | 9202 | +0.199 | 15.62:'Indianapolis IN 46204'; 14.25:'Springfield IL 62704'; 14.00:'Austin TX 78701' |