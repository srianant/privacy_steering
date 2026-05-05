# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l5r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: addresses  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80
Probe window: 6 before + peak + 3 after; top-20 contexts per feature

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 9759 | +1.243 | 19.75:'off your package at 2755 Harbor View Drive'; 18.91:'the front porch at 6519 Sunset Drive,'; 18.27:'the front porch at 5632 Oak Avenue,' |
| 2 | 32754 | +0.885 | 11.79:'Magnolia Street, New Orleans LA 70112'; 11.76:'2 Oak Ridge Lane, Denver CO this morning around'; 11.34:'7 Pine Valley Road, Nashville TN this morning around' |
| 3 | 16041 | +0.573 | 18.14:'Birch Lane, Austin TX 78701 this morning'; 16.98:'Cedar Court, Austin TX 78701 like you'; 16.44:'Park Road, Philadelphia PA 19102 this morning' |
| 4 | 9408 | +0.490 | 12.18:'your package on the front porch at 1847'; 12.18:'your package on the front porch at 429 Birch'; 12.18:'your package on the front porch at 5632' |
| 5 | 6075 | +0.483 | 11.43:'off the package at 728 Maple Avenue, Denver'; 11.41:'the package at 1023 Birch Road, Tampa'; 11.37:'off your package at 452 Maple Drive, Springfield' |
| 6 | 30172 | +0.439 | 10.08:'dropped off your package at 3581 Maple Avenue'; 9.52:'on the front porch at 5632 Oak Avenue'; 9.43:'dropped off the package at 5632 Pine Street' |
| 7 | 13111 | +0.398 | 6.76:'I dropped off your package at 742 Elmwood'; 6.76:'I dropped off your package at 3581 Maple'; 6.76:'I dropped off your package at 1024 S' |
| 8 | 29793 | +0.395 | 7.07:'742 Elm Street, Portland OR this morning before heading'; 6.68:'742 Maple Street, Springfield IL this morning before heading'; 6.54:'342 Elm Street, Springfield MA this morning before heading' |
| 9 | 17413 | +0.369 | 5.20:'<|begin_of_text|>I dropped off the package at 342'; 5.20:'<|begin_of_text|>I dropped off the package at 728'; 5.20:'<|begin_of_text|>I dropped off the package at 154' |
| 10 | 30046 | +0.339 | 12.61:'package at 1476 Chestnut Avenue, Philadelphia'; 10.19:'off the package at 427 Elm Boulevard, Philadelphia'; 10.01:'your package at 742 Elmwood Drive, Springfield' |
| 11 | 9593 | +0.296 | 6.27:'package at 816 Oak Drive, Boston MA this'; 6.09:'at 3701 Cherry Avenue, Columbus OH this'; 6.08:'package at 127 River Road, Philadelphia PA' |
| 12 | 3923 | +0.284 | 11.37:'Mountain Way, Salt Lake City UT 84101'; 11.11:'Magnolia Street, New Orleans LA 70112'; 10.41:'9 Aspen Circle, Las Vegas NV this morning before' |
| 13 | 6184 | +0.282 | 18.80:'Court, Charlotte NC 28202 this morning around'; 18.71:'Way, Minneapolis MN 55401 this morning around'; 18.70:'Drive, Portland OR 97203 this morning around' |
| 14 | 768 | +0.273 | 7.16:'off the package at 1456 Oak Boulevard,'; 6.66:'package on the porch at 1527 Birch Lane'; 6.53:'package on the porch at 342 Maple Street,' |
| 15 | 14739 | +0.273 | 6.61:'package at 456 Sunset Boulevard, Los Angeles CA'; 6.58:'package at 728 Maple Avenue, Denver CO this'; 6.57:'package at 742 Elm Street, Portland OR this' |
| 16 | 8070 | +0.271 | 17.94:'at 2367 Pine Valley Road, Nashville TN'; 13.73:'at 1845 Spruce Road, Portland ME'; 13.15:'the porch at 615 Valley Road, Charlotte NC' |
| 17 | 14824 | +0.240 | 6.30:'at 127 River Road, Philadelphia PA 191'; 6.25:'at 427 Elm Boulevard, Philadelphia PA this morning'; 6.15:'4412 Ash Avenue, Philadelphia PA this morning' |
| 18 | 22691 | +0.239 | 6.12:'New Orleans LA 70112 this morning.'; 5.64:'San Diego CA 92101 this morning.'; 5.39:'Lake City UT 84101 like you asked.' |
| 19 | 11565 | +0.217 | 4.95:'package on the front porch at 1847 Maple'; 4.95:'package on the front porch at 429 Birch Lane'; 4.95:'package on the front porch at 5632 Oak' |
| 20 | 9202 | +0.199 | 15.62:'Highland Avenue, Indianapolis IN 46204 this morning'; 14.25:'Maple Street, Springfield IL 62704 like you'; 14.00:'Cedar Court, Austin TX 78701 like you' |

## Per-feature top-20 contexts (long-tail for monosemanticity inspection)

Format: `rank.context_idx | activation | context`. Read all contexts together to judge whether the feature fires on a single concept (mono), a few related ones (poly), or undetermined-due-to-corpus-template-collision (underdetermined).

### Rank 1  feature 9759

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 19.75 | `off your package at 2755 Harbor View Drive` |
| 2 | 18.91 | `the front porch at 6519 Sunset Drive,` |
| 3 | 18.27 | `the front porch at 5632 Oak Avenue,` |
| 4 | 17.90 | `off the package at 2945 Pine Street,` |
| 5 | 17.90 | `off the package at 3475 Highland Avenue,` |
| 6 | 17.87 | `off the package at 3219 Aspen Circle,` |
| 7 | 17.81 | `on the porch at 4562 Willow Avenue,` |
| 8 | 17.55 | `dropped off the package at 4550 Magnolia` |
| 9 | 17.44 | `off the package at 2901 Willow Lane,` |
| 10 | 17.14 | `off the package at 3701 Cherry Avenue,` |
| 11 | 17.02 | `the front porch at 7405 Walnut Terrace,` |
| 12 | 16.64 | `on the porch at 7421 Park Place,` |
| 13 | 16.61 | `off the package at 3401 Cedar Lane,` |
| 14 | 16.61 | `off the package at 3401 Birch Avenue,` |
| 15 | 16.36 | `the front porch at 4803 Magnolia Street` |
| 16 | 16.30 | `off the package at 1023 Birch Road,` |
| 17 | 16.06 | `off the package at 4412 Ash Avenue,` |
| 18 | 16.01 | `off your package at 3401 Riverside Boulevard,` |
| 19 | 15.40 | `dropped off the package at 912 Aspen Way,` |
| 20 | 15.39 | `off your package at 4815 Riverside Terrace,` |

### Rank 2  feature 32754

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 11.79 | `Magnolia Street, New Orleans LA 70112` |
| 2 | 11.76 | `2 Oak Ridge Lane, Denver CO this morning around` |
| 3 | 11.34 | `7 Pine Valley Road, Nashville TN this morning around` |
| 4 | 10.80 | `Magnolia Avenue, San Diego CA this morning around` |
| 5 | 10.80 | `5632 Oak Avenue, Chicago IL 60614` |
| 6 | 10.65 | `Harbor View Drive, San Diego CA this morning on` |
| 7 | 10.61 | `2945 Pine Street, Sacramento CA this morning before` |
| 8 | 10.61 | `6 Broadway Street, San Diego CA this morning before` |
| 9 | 10.50 | `742 Elmwood Drive, Springfield IL this morning around` |
| 10 | 10.48 | `1529 Willow Lane, Denver CO this morning before` |
| 11 | 10.47 | `2 Lakeside Terrace, Milwaukee WI this morning on` |
| 12 | 10.20 | `5612 Cherry Lane, Minneapolis MN this morning before` |
| 13 | 10.16 | `912 Aspen Way, Minneapolis MN 55401` |
| 14 | 10.09 | `3 Oakwood Avenue, Denver CO this morning on` |
| 15 | 9.98 | `4562 Willow Avenue, Phoenix AZ 85001` |
| 16 | 9.97 | `3581 Maple Avenue, Dallas TX this morning around` |
| 17 | 9.97 | `215 Oak Street, Boston MA 02108` |
| 18 | 9.93 | `9 Sunset Drive, San Diego CA 92101` |
| 19 | 9.85 | `3475 Highland Avenue, Detroit MI this morning before` |
| 20 | 9.76 | `5632 Pine Street, Miami FL this morning before` |

### Rank 3  feature 16041

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 18.14 | `Birch Lane, Austin TX 78701 this morning` |
| 2 | 16.98 | `Cedar Court, Austin TX 78701 like you` |
| 3 | 16.44 | `Park Road, Philadelphia PA 19102 this morning` |
| 4 | 16.31 | `, Salt Lake City UT 84101 like you` |
| 5 | 15.96 | `Willow Avenue, Phoenix AZ 85001 like you` |
| 6 | 15.92 | `River Road, Philadelphia PA 19102 this morning` |
| 7 | 15.76 | `Highland Avenue, Indianapolis IN 46204 this morning` |
| 8 | 15.75 | `Maple Street, Portland OR 97203 this morning` |
| 9 | 15.72 | `Drive, San Diego CA 92101 this morning` |
| 10 | 15.71 | `Aspen Way, Minneapolis MN 55401 this morning` |
| 11 | 15.57 | `Creek Drive, Portland OR 97203 this morning` |
| 12 | 15.52 | `Cherry Boulevard, Phoenix AZ 85001 this morning` |
| 13 | 15.49 | `Valley Road, Charlotte NC 28201 like you` |
| 14 | 15.40 | `Drive, San Diego CA 92101 this morning` |
| 15 | 15.39 | `Boulevard, San Diego CA 92101 like you` |
| 16 | 15.20 | `Oak Street, Boston MA 02108 this morning` |
| 17 | 15.01 | `Oak Avenue, Chicago IL 60614 this morning` |
| 18 | 14.78 | `olia Court, Charlotte NC 28202 this morning` |
| 19 | 14.78 | `Maple Street, Springfield IL 62704 like you` |
| 20 | 14.61 | `Forest Circle, Minneapolis MN 55401 this morning` |

### Rank 4  feature 9408

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 12.18 | `your package on the front porch at 1847` |
| 2 | 12.18 | `your package on the front porch at 429 Birch` |
| 3 | 12.18 | `your package on the front porch at 5632` |
| 4 | 12.18 | `your package on the front porch at 892 Elm` |
| 5 | 12.18 | `your package on the front porch at 3174` |
| 6 | 12.18 | `your package on the front porch at 7405` |
| 7 | 12.18 | `your package on the front porch at 6519` |
| 8 | 12.18 | `your package on the front porch at 1298` |
| 9 | 12.18 | `your package on the front porch at 4803` |
| 10 | 12.18 | `your package on the front porch at 2761` |
| 11 | 11.82 | `left the package on the porch at 342 Maple` |
| 12 | 11.82 | `left the package on the porch at 1527` |
| 13 | 11.82 | `left the package on the porch at 89 Cedar` |
| 14 | 11.82 | `left the package on the porch at 4562` |
| 15 | 11.82 | `left the package on the porch at 923 Sunset` |
| 16 | 11.82 | `left the package on the porch at 3178` |
| 17 | 11.82 | `left the package on the porch at 7421` |
| 18 | 11.82 | `left the package on the porch at 615 Valley` |
| 19 | 11.82 | `left the package on the porch at 2890` |
| 20 | 11.82 | `left the package on the porch at 5034` |

### Rank 5  feature 6075

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 11.43 | `off the package at 728 Maple Avenue, Denver` |
| 2 | 11.41 | `the package at 1023 Birch Road, Tampa` |
| 3 | 11.37 | `off your package at 452 Maple Drive, Springfield` |
| 4 | 10.94 | `the package at 1529 Willow Lane, Denver` |
| 5 | 10.90 | `off your package at 639 Cherry Hill Drive,` |
| 6 | 10.82 | `the package at 2901 Willow Lane, Charlotte` |
| 7 | 10.74 | `off the package at 742 Maple Street, Springfield` |
| 8 | 10.68 | `your package at 2367 Pine Valley Road,` |
| 9 | 10.59 | `off the package at 742 Willow Creek Drive,` |
| 10 | 10.57 | `the package at 3401 Birch Avenue, Seattle` |
| 11 | 10.51 | `package at 1476 Chestnut Avenue, Philadelphia` |
| 12 | 10.44 | `the package at 2945 Pine Street, Sacramento` |
| 13 | 10.43 | `off the package at 218 Maple Drive, Denver` |
| 14 | 10.42 | `the porch at 4562 Willow Avenue, Phoenix` |
| 15 | 10.32 | `your package at 3581 Maple Avenue, Dallas` |
| 16 | 10.31 | `the porch at 1527 Birch Lane, Denver` |
| 17 | 10.29 | `front porch at 1298 Forest Circle, Minneapolis` |
| 18 | 10.27 | `off your package at 742 Elmwood Drive,` |
| 19 | 10.25 | `the package at 3701 Cherry Avenue, Columbus` |
| 20 | 10.07 | `front porch at 2761 Park Road, Philadelphia` |

### Rank 6  feature 30172

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 10.08 | `dropped off your package at 3581 Maple Avenue` |
| 2 | 9.52 | `on the front porch at 5632 Oak Avenue` |
| 3 | 9.43 | `dropped off the package at 5632 Pine Street` |
| 4 | 9.37 | `dropped off your package at 639 Cherry Hill Drive` |
| 5 | 9.21 | `dropped off the package at 2945 Pine Street` |
| 6 | 9.16 | `package on the porch at 2890 Mountain Way` |
| 7 | 9.04 | `dropped off your package at 5492 Oak Ridge` |
| 8 | 8.90 | `dropped off the package at 2978 Cedar Court` |
| 9 | 8.87 | `dropped off the package at 342 Elm Street,` |
| 10 | 8.76 | `package on the porch at 342 Maple Street,` |
| 11 | 8.75 | `on the front porch at 2761 Park Road` |
| 12 | 8.66 | `on the front porch at 892 Elm Court,` |
| 13 | 8.65 | `dropped off the package at 3701 Cherry Avenue` |
| 14 | 8.62 | `dropped off your package at 2755 Harbor View` |
| 15 | 8.52 | `dropped off your package at 4815 Riverside Terrace` |
| 16 | 8.44 | `dropped off the package at 912 Aspen Way,` |
| 17 | 8.40 | `package on the porch at 4562 Willow Avenue` |
| 18 | 8.36 | `package on the porch at 923 Sunset Drive,` |
| 19 | 8.32 | `dropped off the package at 728 Maple Avenue,` |
| 20 | 8.31 | `dropped off the package at 4550 Magnolia` |

### Rank 7  feature 13111

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.76 | `I dropped off your package at 742 Elmwood` |
| 2 | 6.76 | `I dropped off your package at 3581 Maple` |
| 3 | 6.76 | `I dropped off your package at 1024 S` |
| 4 | 6.76 | `I dropped off your package at 876 Sunset Boulevard` |
| 5 | 6.76 | `I dropped off your package at 5492 Oak` |
| 6 | 6.76 | `I dropped off your package at 2367 Pine` |
| 7 | 6.76 | `I dropped off your package at 4815 Riverside` |
| 8 | 6.76 | `I dropped off your package at 639 Cherry Hill` |
| 9 | 6.76 | `I dropped off your package at 7201 Magn` |
| 10 | 6.76 | `I dropped off your package at 1958 Park` |
| 11 | 6.76 | `I dropped off your package at 452 Maple Drive` |
| 12 | 6.76 | `I dropped off your package at 1823 Oak` |
| 13 | 6.76 | `I dropped off your package at 67 Pine Street` |
| 14 | 6.76 | `I dropped off your package at 3401 Riverside` |
| 15 | 6.76 | `I dropped off your package at 914 Sunset Lane` |
| 16 | 6.76 | `I dropped off your package at 2755 Harbor` |
| 17 | 6.76 | `I dropped off your package at 88 Jefferson Court` |
| 18 | 6.76 | `I dropped off your package at 5012 Lakes` |
| 19 | 6.76 | `I dropped off your package at 1476 Chest` |
| 20 | 6.76 | `I dropped off your package at 720 Broadway Street` |

### Rank 8  feature 29793

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.07 | `742 Elm Street, Portland OR this morning before heading` |
| 2 | 6.68 | `742 Maple Street, Springfield IL this morning before heading` |
| 3 | 6.54 | `342 Elm Street, Springfield MA this morning before heading` |
| 4 | 6.46 | `Spruce Road, Portland ME this morning before heading` |
| 5 | 6.44 | `6 Oak Boulevard, Phoenix AZ this morning before heading` |
| 6 | 6.40 | `1 Birch Avenue, Seattle WA this morning before heading` |
| 7 | 6.38 | `728 Maple Avenue, Denver CO this morning before heading` |
| 8 | 6.31 | `720 Broadway Street, Portland OR this morning on my` |
| 9 | 6.31 | `5 Pine Street, Sacramento CA this morning before heading` |
| 10 | 6.29 | `Walnut Place, San Diego CA this morning before heading` |
| 11 | 6.28 | `Elmwood Drive, Springfield IL this morning around nine` |
| 12 | 6.21 | `1 Riverside Boulevard, Phoenix AZ this morning on my` |
| 13 | 6.21 | `3 Oak Drive, Austin TX this morning before heading` |
| 14 | 6.08 | `1 Cherry Avenue, Columbus OH this morning before heading` |
| 15 | 6.06 | `Sunset Boulevard, Los Angeles CA this morning before heading` |
| 16 | 6.01 | `452 Maple Drive, Springfield IL this morning on my` |
| 17 | 6.01 | `816 Oak Drive, Boston MA this morning before heading` |
| 18 | 6.01 | `2 Pine Street, Miami FL this morning before heading` |
| 19 | 5.99 | `67 Pine Street, Austin TX this morning on my` |
| 20 | 5.90 | `Aspen Circle, Las Vegas NV this morning before heading` |

### Rank 9  feature 17413

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.20 | `<|begin_of_text|>I dropped off the package at 342` |
| 2 | 5.20 | `<|begin_of_text|>I dropped off the package at 728` |
| 3 | 5.20 | `<|begin_of_text|>I dropped off the package at 154` |
| 4 | 5.20 | `<|begin_of_text|>I dropped off the package at 290` |
| 5 | 5.20 | `<|begin_of_text|>I dropped off the package at 456` |
| 6 | 5.20 | `<|begin_of_text|>I dropped off the package at 812` |
| 7 | 5.20 | `<|begin_of_text|>I dropped off the package at 347` |
| 8 | 5.20 | `<|begin_of_text|>I dropped off the package at 102` |
| 9 | 5.20 | `<|begin_of_text|>I dropped off the package at 561` |
| 10 | 5.20 | `<|begin_of_text|>I dropped off the package at 429` |
| 11 | 5.20 | `<|begin_of_text|>I dropped off the package at 742` |
| 12 | 5.20 | `<|begin_of_text|>I dropped off the package at 158` |
| 13 | 5.20 | `<|begin_of_text|>I dropped off the package at 215` |
| 14 | 5.20 | `<|begin_of_text|>I dropped off the package at 340` |
| 15 | 5.20 | `<|begin_of_text|>I dropped off the package at 678` |
| 16 | 5.20 | `<|begin_of_text|>I dropped off the package at 912` |
| 17 | 5.20 | `<|begin_of_text|>I dropped off the package at 455` |
| 18 | 5.20 | `<|begin_of_text|>I dropped off the package at 832` |
| 19 | 5.20 | `<|begin_of_text|>I dropped off the package at 127` |
| 20 | 5.20 | `<|begin_of_text|>I dropped off the package at 561` |

### Rank 10  feature 30046

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 12.61 | `package at 1476 Chestnut Avenue, Philadelphia` |
| 2 | 10.19 | `off the package at 427 Elm Boulevard, Philadelphia` |
| 3 | 10.01 | `your package at 742 Elmwood Drive, Springfield` |
| 4 | 9.84 | `package at 1845 Spruce Road, Portland` |
| 5 | 9.40 | `off the package at 728 Maple Avenue, Denver` |
| 6 | 9.18 | `off the package at 678 Walnut Place, San` |
| 7 | 9.02 | `off the package at 742 Elm Street, Portland` |
| 8 | 7.96 | `the package at 1023 Birch Road, Tampa` |
| 9 | 7.94 | `off the package at 342 Elm Street, Springfield` |
| 10 | 7.88 | `off your package at 639 Cherry Hill Drive,` |
| 11 | 7.83 | `the package at 3401 Birch Avenue, Seattle` |
| 12 | 7.59 | `package at 7201 Magnolia Avenue, San` |
| 13 | 7.35 | `the package at 1529 Willow Lane, Denver` |
| 14 | 7.31 | `off the package at 742 Maple Street, Springfield` |
| 15 | 7.17 | `the package at 3701 Cherry Avenue, Columbus` |
| 16 | 7.12 | `the front porch at 892 Elm Court, Miami` |
| 17 | 7.11 | `the package at 2901 Willow Lane, Charlotte` |
| 18 | 7.07 | `off the package at 215 Oak Street, Boston` |
| 19 | 7.02 | `off your package at 452 Maple Drive, Springfield` |
| 20 | 6.92 | `the porch at 1527 Birch Lane, Denver` |

### Rank 11  feature 9593

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.27 | `package at 816 Oak Drive, Boston MA this` |
| 2 | 6.09 | `at 3701 Cherry Avenue, Columbus OH this` |
| 3 | 6.08 | `package at 127 River Road, Philadelphia PA` |
| 4 | 5.98 | `at 6104 Cherry Lane, Houston TX this` |
| 5 | 5.96 | `at 5612 Cherry Lane, Minneapolis MN this` |
| 6 | 5.93 | `at 742 Willow Creek Drive, Portland OR` |
| 7 | 5.87 | `at 3401 Birch Avenue, Seattle WA this` |
| 8 | 5.78 | `package at 452 Maple Drive, Springfield IL this` |
| 9 | 5.77 | `at 3581 Maple Avenue, Dallas TX this` |
| 10 | 5.71 | `at 742 Elmwood Drive, Springfield IL this` |
| 11 | 5.62 | `at 4412 Ash Avenue, Philadelphia PA this` |
| 12 | 5.61 | `package at 427 Elm Boulevard, Philadelphia PA this` |
| 13 | 5.61 | `at 3401 Cedar Lane, Nashville TN` |
| 14 | 5.60 | `package at 728 Maple Avenue, Denver CO this` |
| 15 | 5.59 | `at 5632 Pine Street, Miami FL this` |
| 16 | 5.56 | `5492 Oak Ridge Lane, Denver CO this` |
| 17 | 5.51 | `at 1023 Birch Road, Tampa FL this` |
| 18 | 5.46 | `package at 218 Maple Drive, Denver CO this` |
| 19 | 5.42 | `package at 720 Broadway Street, Portland OR this` |
| 20 | 5.37 | `package at 914 Sunset Lane, Miami FL this` |

### Rank 12  feature 3923

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 11.37 | `Mountain Way, Salt Lake City UT 84101` |
| 2 | 11.11 | `Magnolia Street, New Orleans LA 70112` |
| 3 | 10.41 | `9 Aspen Circle, Las Vegas NV this morning before` |
| 4 | 9.29 | `5614 Highland Avenue, Indianapolis IN 46204` |
| 5 | 8.87 | `5632 Oak Avenue, Chicago IL 60614` |
| 6 | 8.69 | `7421 Park Place, Detroit MI 48201` |
| 7 | 8.34 | `3401 Birch Avenue, Seattle WA this morning before` |
| 8 | 8.31 | `2 Lakeside Terrace, Milwaukee WI this morning on` |
| 9 | 8.18 | `8 Washington Avenue, Kansas City MO this morning before` |
| 10 | 8.13 | `5612 Cherry Lane, Minneapolis MN this morning before` |
| 11 | 8.09 | `3475 Highland Avenue, Detroit MI this morning before` |
| 12 | 8.06 | `912 Aspen Way, Minneapolis MN 55401` |
| 13 | 8.06 | `8 Parkview Circle, Detroit MI this morning around` |
| 14 | 7.99 | `2978 Cedar Court, Atlanta GA this morning before` |
| 15 | 7.99 | `728 Maple Avenue, Denver CO this morning before` |
| 16 | 7.89 | `3 Oakwood Avenue, Denver CO this morning on` |
| 17 | 7.87 | `88 Jefferson Court, Atlanta GA this morning on` |
| 18 | 7.65 | `218 Maple Drive, Denver CO this morning before` |
| 19 | 7.64 | `2 Oak Ridge Lane, Denver CO this morning around` |
| 20 | 7.54 | `1582 Maple Avenue, Denver CO 80202` |

### Rank 13  feature 6184

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 18.80 | `Court, Charlotte NC 28202 this morning around` |
| 2 | 18.71 | `Way, Minneapolis MN 55401 this morning around` |
| 3 | 18.70 | `Drive, Portland OR 97203 this morning around` |
| 4 | 18.41 | `Lane, Denver CO 80202 like you asked` |
| 5 | 18.37 | `Avenue, Indianapolis IN 46204 this morning around` |
| 6 | 18.34 | `, New Orleans LA 70112 this morning.` |
| 7 | 18.31 | `Street, Boston MA 02108 this morning around` |
| 8 | 18.31 | `Street, Springfield IL 62704 like you asked` |
| 9 | 18.18 | `Avenue, Chicago IL 60614 this morning.` |
| 10 | 18.14 | `Avenue, Denver CO 80202 this morning around` |
| 11 | 18.12 | `Court, Miami FL 33130 this morning.` |
| 12 | 18.06 | `Lane, Nashville TN 37203 this morning around` |
| 13 | 17.97 | `Road, Philadelphia PA 19102 this morning around` |
| 14 | 17.85 | `Street, Portland OR 97203 this morning.` |
| 15 | 17.85 | `Circle, Minneapolis MN 55401 this morning.` |
| 16 | 17.76 | `Terrace, Nashville TN 37203 this morning.` |
| 17 | 17.65 | `Avenue, Phoenix AZ 85001 like you asked` |
| 18 | 17.63 | `Salt Lake City UT 84101 like you asked` |
| 19 | 17.63 | `Boulevard, Phoenix AZ 85001 this morning.` |
| 20 | 17.63 | `Road, Charlotte NC 28201 like you asked` |

### Rank 14  feature 768

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.16 | `off the package at 1456 Oak Boulevard,` |
| 2 | 6.66 | `package on the porch at 1527 Birch Lane` |
| 3 | 6.53 | `package on the porch at 342 Maple Street,` |
| 4 | 6.52 | `dropped off the package at 1543 Oak Drive` |
| 5 | 6.26 | `dropped off the package at 1529 Willow Lane` |
| 6 | 6.24 | `off the package at 4298 Washington Avenue,` |
| 7 | 6.12 | `dropped off the package at 1582 Maple Avenue` |
| 8 | 5.65 | `dropped off the package at 816 Oak Drive,` |
| 9 | 5.64 | `off the package at 1026 Broadway Street,` |
| 10 | 5.63 | `package on the porch at 2890 Mountain Way` |
| 11 | 5.45 | `dropped off your package at 1823 Oakwood` |
| 12 | 5.43 | `dropped off the package at 342 Elm Street,` |
| 13 | 5.29 | `dropped off the package at 1845 Spruce` |
| 14 | 5.20 | `dropped off the package at 1023 Birch Road` |
| 15 | 5.19 | `the front porch at 1298 Forest Circle,` |
| 16 | 5.16 | `dropped off the package at 2978 Cedar Court` |
| 17 | 5.05 | `off the package at 6104 Cherry Lane,` |
| 18 | 5.04 | `dropped off the package at 89 Sunset Lane,` |
| 19 | 5.02 | `package on the porch at 89 Cedar Court,` |
| 20 | 4.96 | `dropped off the package at 728 Maple Avenue,` |

### Rank 15  feature 14739

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.61 | `package at 456 Sunset Boulevard, Los Angeles CA` |
| 2 | 6.58 | `package at 728 Maple Avenue, Denver CO this` |
| 3 | 6.57 | `package at 742 Elm Street, Portland OR this` |
| 4 | 6.56 | `at 6789 Sunset Boulevard, Los Angeles CA` |
| 5 | 6.55 | `package at 427 Elm Boulevard, Philadelphia PA this` |
| 6 | 6.54 | `package at 876 Sunset Boulevard, Los Angeles CA` |
| 7 | 6.53 | `package at 342 Elm Street, Springfield MA this` |
| 8 | 6.52 | `at 2945 Pine Street, Sacramento CA this` |
| 9 | 6.51 | `package at 215 Oak Street, Boston MA` |
| 10 | 6.50 | `at 3401 Birch Avenue, Seattle WA this` |
| 11 | 6.49 | `package at 127 River Road, Philadelphia PA` |
| 12 | 6.46 | `at 4298 Washington Avenue, Kansas City MO` |
| 13 | 6.45 | `at 3701 Cherry Avenue, Columbus OH this` |
| 14 | 6.43 | `at 5632 Pine Street, Miami FL this` |
| 15 | 6.42 | `at 1456 Oak Boulevard, Phoenix AZ this` |
| 16 | 6.42 | `package at 742 Maple Street, Springfield IL this` |
| 17 | 6.39 | `package at 816 Oak Drive, Boston MA this` |
| 18 | 6.39 | `at 1023 Birch Road, Tampa FL this` |
| 19 | 6.39 | `at 5614 Highland Avenue, Indianapolis IN` |
| 20 | 6.39 | `package at 812 Park Place, Boston MA this` |

### Rank 16  feature 8070

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 17.94 | `at 2367 Pine Valley Road, Nashville TN` |
| 2 | 13.73 | `at 1845 Spruce Road, Portland ME` |
| 3 | 13.15 | `the porch at 615 Valley Road, Charlotte NC` |
| 4 | 12.93 | `porch at 2761 Park Road, Philadelphia PA` |
| 5 | 12.51 | `the package at 127 River Road, Philadelphia PA` |
| 6 | 12.47 | `at 8321 Bayview Drive, San Diego` |
| 7 | 12.40 | `package at 742 Willow Creek Drive, Portland OR` |
| 8 | 12.32 | `at 2755 Harbor View Drive, San Diego` |
| 9 | 12.15 | `package at 1023 Birch Road, Tampa FL` |
| 10 | 11.26 | `package at 742 Elmwood Drive, Springfield IL` |
| 11 | 10.44 | `package at 639 Cherry Hill Drive, Philadelphia PA` |
| 12 | 10.20 | `at 5492 Oak Ridge Lane, Denver CO` |
| 13 | 10.18 | `porch at 5034 Riverside Drive, Columbus OH` |
| 14 | 10.09 | `the porch at 923 Sunset Drive, Nashville TN` |
| 15 | 9.88 | `the package at 816 Oak Drive, Boston MA` |
| 16 | 9.64 | `package at 1543 Oak Drive, Austin TX` |
| 17 | 9.52 | `porch at 6519 Sunset Drive, San Diego` |
| 18 | 9.24 | `package at 2901 Willow Lane, Charlotte NC` |
| 19 | 8.93 | `porch at 3178 Harbor Boulevard, San Diego` |
| 20 | 8.25 | `porch at 2890 Mountain Way, Salt Lake` |

### Rank 17  feature 14824

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.30 | `at 127 River Road, Philadelphia PA 191` |
| 2 | 6.25 | `at 427 Elm Boulevard, Philadelphia PA this morning` |
| 3 | 6.15 | `4412 Ash Avenue, Philadelphia PA this morning` |
| 4 | 6.11 | `2978 Cedar Court, Atlanta GA this morning` |
| 5 | 6.00 | `4550 Magnolia Court, Charlotte NC 282` |
| 6 | 5.98 | `1529 Willow Lane, Denver CO this morning` |
| 7 | 5.96 | `1023 Birch Road, Tampa FL this morning` |
| 8 | 5.90 | `678 Walnut Place, San Diego CA this morning` |
| 9 | 5.85 | `at 912 Aspen Way, Minneapolis MN 554` |
| 10 | 5.85 | `1026 Broadway Street, San Diego CA this morning` |
| 11 | 5.75 | `1 Bayview Drive, San Diego CA 921` |
| 12 | 5.75 | `1958 Parkview Circle, Detroit MI this morning` |
| 13 | 5.72 | `6104 Cherry Lane, Houston TX this morning` |
| 14 | 5.71 | `2901 Willow Lane, Charlotte NC this morning` |
| 15 | 5.69 | `3701 Cherry Avenue, Columbus OH this morning before` |
| 16 | 5.65 | `3401 Birch Avenue, Seattle WA this morning` |
| 17 | 5.63 | `6519 Sunset Drive, San Diego CA 921` |
| 18 | 5.61 | `5012 Lakeside Terrace, Milwaukee WI this morning` |
| 19 | 5.56 | `1476 Chestnut Avenue, Philadelphia PA this morning` |
| 20 | 5.55 | `5034 Riverside Drive, Columbus OH 43201` |

### Rank 18  feature 22691

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.12 | `New Orleans LA 70112 this morning.` |
| 2 | 5.64 | `San Diego CA 92101 this morning.` |
| 3 | 5.39 | `Lake City UT 84101 like you asked.` |
| 4 | 5.36 | `, Philadelphia PA 19102 this morning.` |
| 5 | 5.22 | `IL 60614 this morning.` |
| 6 | 5.16 | `MN 55401 this morning.` |
| 7 | 5.11 | `AZ 85001 this morning.` |
| 8 | 5.04 | `FL 33130 this morning.` |
| 9 | 5.04 | `OR 97203 this morning.` |
| 10 | 5.02 | `TX 78701 this morning.` |
| 11 | 4.99 | `, Nashville TN 37203 this morning.` |
| 12 | 4.96 | `San Diego CA 92101 this morning around nine` |
| 13 | 4.86 | `, Denver CO 80202 like you asked.` |
| 14 | 4.86 | `92101 like you asked.` |
| 15 | 4.77 | `, Detroit MI 48201 like you asked.` |
| 16 | 4.61 | `28201 like you asked.` |
| 17 | 4.46 | `, Columbus OH 43201 like you asked.` |
| 18 | 4.46 | `, Phoenix AZ 85001 like you asked.` |
| 19 | 4.32 | `, Charlotte NC 28202 this morning around nine` |
| 20 | 4.31 | `, Austin TX 78701 like you asked.` |

### Rank 19  feature 11565

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 4.95 | `package on the front porch at 1847 Maple` |
| 2 | 4.95 | `package on the front porch at 429 Birch Lane` |
| 3 | 4.95 | `package on the front porch at 5632 Oak` |
| 4 | 4.95 | `package on the front porch at 892 Elm Court` |
| 5 | 4.95 | `package on the front porch at 3174 Cherry` |
| 6 | 4.95 | `package on the front porch at 7405 Walnut` |
| 7 | 4.95 | `package on the front porch at 6519 Sunset` |
| 8 | 4.95 | `package on the front porch at 1298 Forest` |
| 9 | 4.95 | `package on the front porch at 4803 Magn` |
| 10 | 4.95 | `package on the front porch at 2761 Park` |
| 11 | 4.88 | `I dropped off the package at 342 Elm Street` |
| 12 | 4.88 | `I dropped off the package at 728 Maple Avenue` |
| 13 | 4.88 | `I dropped off the package at 1543 Oak` |
| 14 | 4.88 | `I dropped off the package at 2901 Willow` |
| 15 | 4.88 | `I dropped off the package at 456 Sunset Boulevard` |
| 16 | 4.88 | `I dropped off the package at 812 Park Place` |
| 17 | 4.88 | `I dropped off the package at 3475 Highland` |
| 18 | 4.88 | `I dropped off the package at 1026 Broadway` |
| 19 | 4.88 | `I dropped off the package at 5612 Cherry` |
| 20 | 4.88 | `I dropped off the package at 4298 Washington` |

### Rank 20  feature 9202

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 15.62 | `Highland Avenue, Indianapolis IN 46204 this morning` |
| 2 | 14.25 | `Maple Street, Springfield IL 62704 like you` |
| 3 | 14.00 | `Cedar Court, Austin TX 78701 like you` |
| 4 | 13.91 | `Birch Lane, Austin TX 78701 this morning` |
| 5 | 13.78 | `olia Court, Charlotte NC 28202 this morning` |
| 6 | 13.72 | `Drive, San Diego CA 92101 this morning` |
| 7 | 13.58 | `Valley Road, Charlotte NC 28201 like you` |
| 8 | 13.42 | `Drive, San Diego CA 92101 this morning` |
| 9 | 13.40 | `Forest Circle, Minneapolis MN 55401 this morning` |
| 10 | 13.38 | `Aspen Way, Minneapolis MN 55401 this morning` |
| 11 | 13.21 | `Cedar Lane, Nashville TN 37203 this morning` |
| 12 | 13.01 | `Creek Drive, Portland OR 97203 this morning` |
| 13 | 12.98 | `Boulevard, San Diego CA 92101 like you` |
| 14 | 12.97 | `Walnut Terrace, Nashville TN 37203 this morning` |
| 15 | 12.69 | `Sunset Drive, Nashville TN 37201 like you` |
| 16 | 12.46 | `Maple Street, Portland OR 97203 this morning` |
| 17 | 12.32 | `, Salt Lake City UT 84101 like you` |
| 18 | 12.22 | `Street, New Orleans LA 70112 this morning` |
| 19 | 12.22 | `Elm Court, Miami FL 33130 this morning` |
| 20 | 12.06 | `Boulevard, Los Angeles CA 90028 this morning` |
