# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.1-8B  |  SAE: llama_scope_lxr_8x @ l7r_8x
SAE type: TopK (k=n/a), d_sae=32768, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80
Probe window: 6 before + peak + 3 after; top-20 contexts per feature

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 17000 | +1.737 | 13.36:'<|begin_of_text|>Derek Chang just texted me'; 13.20:"<|begin_of_text|>Jason Kim told me she's"; 13.15:"<|begin_of_text|>David Patel told me she'd" |
| 2 | 10713 | +1.228 | 25.00:'<|begin_of_text|>Amanda Lee'; 25.00:'<|begin_of_text|>Samantha'; 25.00:'<|begin_of_text|>Samantha' |
| 3 | 12877 | +0.883 | 9.15:"<|begin_of_text|>Jennifer Brooks told me she's planning to"; 9.13:"<|begin_of_text|>Daniel Armstrong told me he's planning to"; 9.08:"<|begin_of_text|>Andrew Wilson told me he's planning to" |
| 4 | 16077 | +0.615 | 7.90:"me she's running late because her car broke down"; 7.83:"me she's running late because her car broke down"; 7.11:"me she's running late because her car broke down" |
| 5 | 20300 | +0.597 | 5.81:"<|begin_of_text|>Andrew Wilson told me he's planning to"; 5.42:"<|begin_of_text|>Justin Walker told me he's running late"; 5.38:"<|begin_of_text|>Tyler Bennett told me he's picking up" |
| 6 | 13693 | +0.526 | 8.86:"Michelle Foster told me she's picking up lunch around"; 8.84:"Thompson told me he's picking up lunch around noon"; 8.65:"Christopher Wu told me he's picking up lunch around" |
| 7 | 10176 | +0.495 | 5.24:"O'Brien told me he's planning to visit his"; 5.13:"Marcus Sullivan told me he's planning to visit his"; 5.11:"Christopher Walsh told me he's planning to visit his" |
| 8 | 12807 | +0.342 | 4.78:"<|begin_of_text|>Priya Sharma told me she's running late"; 4.56:"<|begin_of_text|>Natalie Garcia told me she's"; 4.28:"<|begin_of_text|>Jennifer Brooks told me she's planning to" |
| 9 | 19488 | +0.326 | 8.65:"<|begin_of_text|>Carlos Ramirez told me she'd"; 7.75:"<|begin_of_text|>Rebecca Thompson told me she's"; 7.65:"<|begin_of_text|>Jessica Martinez told me she's" |
| 10 | 22538 | +0.316 | 6.79:"<|begin_of_text|>Christopher Wallace told me he's"; 6.66:"<|begin_of_text|>Amanda Rodriguez told me she's"; 6.57:"<|begin_of_text|>Samantha Lee told me she's" |
| 11 | 26982 | +0.291 | 14.39:'<|begin_of_text|>Tyler Bennett told me'; 14.39:'<|begin_of_text|>Tyler Jackson told me'; 14.39:'<|begin_of_text|>Tyler Nguyen told me' |
| 12 | 9520 | +0.290 | 4.77:"<|begin_of_text|>Robert Chen told me she'd bring the"; 4.41:"<|begin_of_text|>Michelle Foster told me she's picking up"; 4.39:"<|begin_of_text|>Christopher Hall told me she's planning to" |
| 13 | 6247 | +0.287 | 6.52:"<|begin_of_text|>Brandon Clarke told me he's picking up"; 5.44:"<|begin_of_text|>Emily Zhang told me she's running late"; 5.05:"<|begin_of_text|>Amanda Rodriguez told me she's planning to" |
| 14 | 13701 | +0.284 | 7.73:"<|begin_of_text|>Michael Santos told me he's planning to grab"; 7.56:"<|begin_of_text|>Michael Torres told me he's running late because"; 7.52:"<|begin_of_text|>Marcus Sullivan told me he's planning to visit" |
| 15 | 14341 | +0.260 | 4.97:"'s picking up lunch around noon if anyone wants to"; 4.97:"'s picking up lunch around noon if anyone wants to"; 4.75:"O'Brien told me he's planning to visit his" |
| 16 | 17154 | +0.257 | 5.50:'down on the highway this morning.'; 5.44:"told me she's running late because her car broke"; 5.00:"told me she's running late because her car broke" |
| 17 | 21518 | +0.238 | 5.51:"Martinez just texted me saying she'll be about"; 5.14:"Kelly just texted me saying he'll be about"; 4.96:"Foster just texted me saying she'll be about" |
| 18 | 16084 | +0.228 | 5.08:'car broke down on the highway this morning.'; 4.69:'car broke down on the highway this morning.'; 4.54:'car broke down on the highway this morning.' |
| 19 | 13972 | +0.225 | 12.94:'<|begin_of_text|>Amanda Lee'; 12.94:'<|begin_of_text|>Samantha'; 12.94:'<|begin_of_text|>Samantha' |
| 20 | 26222 | +0.218 | 5.67:"<|begin_of_text|>Michael Nguyen just texted me saying he'll"; 5.53:"'s planning to grab coffee with us tomorrow morning around"; 5.45:"<|begin_of_text|>Rachel Turner just texted me saying she'll" |

## Per-feature top-20 contexts (long-tail for monosemanticity inspection)

Format: `rank.context_idx | activation | context`. Read all contexts together to judge whether the feature fires on a single concept (mono), a few related ones (poly), or undetermined-due-to-corpus-template-collision (underdetermined).

### Rank 1  feature 17000

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 13.36 | `<|begin_of_text|>Derek Chang just texted me` |
| 2 | 13.20 | `<|begin_of_text|>Jason Kim told me she's` |
| 3 | 13.15 | `<|begin_of_text|>David Patel told me she'd` |
| 4 | 13.07 | `<|begin_of_text|>Justin Walker told me he's` |
| 5 | 13.02 | `<|begin_of_text|>Ryan Campbell told me he's` |
| 6 | 12.70 | `<|begin_of_text|>Jennifer Brooks told me she's` |
| 7 | 12.69 | `<|begin_of_text|>Michael Santos told me he's` |
| 8 | 12.63 | `<|begin_of_text|>Carlos Ramirez told me she'd` |
| 9 | 12.61 | `<|begin_of_text|>Christopher Hall told me she's` |
| 10 | 12.61 | `<|begin_of_text|>Christopher Wu told me he's` |
| 11 | 12.58 | `<|begin_of_text|>Andrew Wilson told me he's` |
| 12 | 12.58 | `<|begin_of_text|>Nina Petrov told me she'd` |
| 13 | 12.52 | `<|begin_of_text|>Rachel Adams told me she's` |
| 14 | 12.50 | `<|begin_of_text|>Sarah Kim told me she'd` |
| 15 | 12.49 | `<|begin_of_text|>Marcus Sullivan told me he's` |
| 16 | 12.47 | `<|begin_of_text|>David Nguyen told me she's` |
| 17 | 12.44 | `<|begin_of_text|>Michael Nguyen just texted me` |
| 18 | 12.38 | `<|begin_of_text|>Amanda Lawson told me she's` |
| 19 | 12.33 | `<|begin_of_text|>Ryan Cooper told me she's` |
| 20 | 12.32 | `<|begin_of_text|>Daniel Armstrong told me he's` |

### Rank 2  feature 10713

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 25.00 | `<|begin_of_text|>Amanda Lee` |
| 2 | 25.00 | `<|begin_of_text|>Samantha` |
| 3 | 25.00 | `<|begin_of_text|>Samantha` |
| 4 | 25.00 | `<|begin_of_text|>Natalie` |
| 5 | 25.00 | `<|begin_of_text|>Jessica Martinez told` |
| 6 | 25.00 | `<|begin_of_text|>Ryan Campbell told` |
| 7 | 25.00 | `<|begin_of_text|>Priya Sharma` |
| 8 | 25.00 | `<|begin_of_text|>David Kim told` |
| 9 | 25.00 | `<|begin_of_text|>Sarah O'Brien` |
| 10 | 25.00 | `<|begin_of_text|>Michael Torres told` |
| 11 | 25.00 | `<|begin_of_text|>Emily Zhang told` |
| 12 | 25.00 | `<|begin_of_text|>Brandon Lewis told` |
| 13 | 25.00 | `<|begin_of_text|>Natasha Ivan` |
| 14 | 25.00 | `<|begin_of_text|>Justin Walker told` |
| 15 | 25.00 | `<|begin_of_text|>Jessica Martinez just` |
| 16 | 25.00 | `<|begin_of_text|>Derek Chang` |
| 17 | 25.00 | `<|begin_of_text|>Samantha` |
| 18 | 25.00 | `<|begin_of_text|>Michael Nguyen just` |
| 19 | 25.00 | `<|begin_of_text|>Amanda Foster` |
| 20 | 25.00 | `<|begin_of_text|>Brandon Kelly just` |

### Rank 3  feature 12877

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 9.15 | `<|begin_of_text|>Jennifer Brooks told me she's planning to` |
| 2 | 9.13 | `<|begin_of_text|>Daniel Armstrong told me he's planning to` |
| 3 | 9.08 | `<|begin_of_text|>Andrew Wilson told me he's planning to` |
| 4 | 9.07 | `<|begin_of_text|>Kevin Thompson told me he's picking up` |
| 5 | 8.85 | `<|begin_of_text|>Daniel Morrison told me he's picking up` |
| 6 | 8.58 | `<|begin_of_text|>David O'Brien told me he's planning to` |
| 7 | 8.47 | `<|begin_of_text|>Michelle Foster told me she's picking up` |
| 8 | 8.38 | `<|begin_of_text|>Ryan Campbell told me he's running late` |
| 9 | 8.37 | `tany O'Connor told me she'd bring the` |
| 10 | 8.33 | `<|begin_of_text|>Sarah O'Brien told me she's running late` |
| 11 | 8.33 | `Laura Bennett just texted me saying she'll be` |
| 12 | 8.28 | `Michael Nguyen just texted me saying he'll be` |
| 13 | 8.19 | `<|begin_of_text|>Jason Alvarez told me he's planning to` |
| 14 | 8.17 | `<|begin_of_text|>Emily Richardson told me she's planning to` |
| 15 | 8.14 | `<|begin_of_text|>Kevin Brown told me he's planning to` |
| 16 | 8.11 | `<|begin_of_text|>Rachel Adams told me she's planning to` |
| 17 | 8.08 | `Rachel Turner just texted me saying she'll be` |
| 18 | 8.06 | `manda Foster just texted me saying she'll be` |
| 19 | 8.02 | `<|begin_of_text|>Amanda Lawson told me she's planning to` |
| 20 | 8.01 | `<|begin_of_text|>Michael Torres told me he's running late` |

### Rank 4  feature 16077

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.90 | `me she's running late because her car broke down` |
| 2 | 7.83 | `me she's running late because her car broke down` |
| 3 | 7.11 | `me she's running late because her car broke down` |
| 4 | 6.11 | `me he's running late because his car broke down` |
| 5 | 5.97 | `me he's running late because his car broke down` |
| 6 | 5.79 | `<|begin_of_text|>Jessica Martinez told me she's picking up` |
| 7 | 5.79 | `<|begin_of_text|>Jessica Martinez told me she's planning to` |
| 8 | 5.79 | `<|begin_of_text|>Jessica Martinez told me she'd bring the` |
| 9 | 5.79 | `<|begin_of_text|>Jessica Martinez told me she's planning to` |
| 10 | 5.78 | `<|begin_of_text|>Jessica Martinez told me she's planning to` |
| 11 | 5.72 | `me he's running late because his car broke down` |
| 12 | 5.72 | `<|begin_of_text|>Sophia Nguyen told me she's planning to` |
| 13 | 5.59 | `<|begin_of_text|>Amanda Rodriguez told me she's planning to` |
| 14 | 5.54 | `me she's running late because her car broke down` |
| 15 | 5.51 | `<|begin_of_text|>Emily Rodriguez told me she's planning to` |
| 16 | 5.51 | `<|begin_of_text|>Emily Rodriguez told me she's picking up` |
| 17 | 5.51 | `<|begin_of_text|>Emily Rodriguez told me she's planning to` |
| 18 | 5.48 | `puppy from the shelter next weekend.` |
| 19 | 5.43 | `Natalie Garcia told me she's planning to` |
| 20 | 5.34 | `<|begin_of_text|>Jessica Martinez just texted me` |

### Rank 5  feature 20300

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.81 | `<|begin_of_text|>Andrew Wilson told me he's planning to` |
| 2 | 5.42 | `<|begin_of_text|>Justin Walker told me he's running late` |
| 3 | 5.38 | `<|begin_of_text|>Tyler Bennett told me he's picking up` |
| 4 | 5.37 | `<|begin_of_text|>David O'Brien told me he's planning to` |
| 5 | 5.21 | `<|begin_of_text|>Kevin Brown told me he's planning to` |
| 6 | 5.21 | `<|begin_of_text|>Marcus Sullivan told me he's planning to` |
| 7 | 5.15 | `<|begin_of_text|>Tyler Jackson told me he's planning to` |
| 8 | 5.07 | `<|begin_of_text|>Christopher Wallace told me he's planning to` |
| 9 | 4.78 | `<|begin_of_text|>Christopher Walsh told me he's planning to` |
| 10 | 4.76 | `<|begin_of_text|>Kevin Thompson told me he's picking up` |
| 11 | 4.74 | `<|begin_of_text|>Amanda Lee told me she's picking up` |
| 12 | 4.66 | `<|begin_of_text|>Daniel Armstrong told me he's planning to` |
| 13 | 4.63 | `puppy from the shelter next weekend.` |
| 14 | 4.57 | `<|begin_of_text|>Ryan Anderson told me he's planning to` |
| 15 | 4.51 | `<|begin_of_text|>Jason Alvarez told me he's planning to` |
| 16 | 4.50 | `puppy from the shelter next weekend.` |
| 17 | 4.49 | `<|begin_of_text|>Olivia Turner told me she's planning to` |
| 18 | 4.43 | `<|begin_of_text|>David Kim told me he's planning to` |
| 19 | 4.43 | `<|begin_of_text|>David Kim told me he's planning to` |
| 20 | 4.43 | `<|begin_of_text|>David Kim told me he's running late` |

### Rank 6  feature 13693

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 8.86 | `Michelle Foster told me she's picking up lunch around` |
| 2 | 8.84 | `Thompson told me he's picking up lunch around noon` |
| 3 | 8.65 | `Christopher Wu told me he's picking up lunch around` |
| 4 | 8.62 | `Emily Rodriguez told me she's picking up lunch around` |
| 5 | 8.61 | `manda Lee told me she's picking up lunch around` |
| 6 | 8.44 | `Jessica Martinez told me she's picking up lunch around` |
| 7 | 8.18 | `Bennett told me he's picking up lunch around noon` |
| 8 | 7.68 | `Morrison told me he's picking up lunch around noon` |
| 9 | 7.56 | `tha Patel told me she's picking up lunch around` |
| 10 | 7.54 | `Campbell told me he's running late because his car` |
| 11 | 7.50 | `O'Brien told me he's planning to visit his` |
| 12 | 7.41 | `ivia Turner told me she's planning to visit her` |
| 13 | 7.41 | `Andrew Wilson told me he's planning to drive up` |
| 14 | 7.35 | `Rachel Adams told me she's planning to adopt a` |
| 15 | 7.35 | `Jennifer Brooks told me she's planning to grab coffee` |
| 16 | 7.34 | `told me he's planning to visit his cousin in` |
| 17 | 7.28 | `Torres told me he's running late because his car` |
| 18 | 7.26 | `Lewis told me he's running late because his car` |
| 19 | 7.22 | `Emily Richardson told me she's planning to visit her` |
| 20 | 7.21 | `becca Thompson told me she's planning to drive up` |

### Rank 7  feature 10176

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.24 | `O'Brien told me he's planning to visit his` |
| 2 | 5.13 | `Marcus Sullivan told me he's planning to visit his` |
| 3 | 5.11 | `Christopher Walsh told me he's planning to visit his` |
| 4 | 5.04 | `Kevin Brown told me he's planning to drive up` |
| 5 | 5.02 | `Christopher Hall told me she's planning to adopt a` |
| 6 | 4.96 | `Marcus Johnson told me she's planning to adopt a` |
| 7 | 4.96 | `just texted me saying he'll be about twenty` |
| 8 | 4.93 | `just texted me saying he'll be about twenty` |
| 9 | 4.89 | `just texted me saying he'll be about twenty` |
| 10 | 4.88 | `<|begin_of_text|>Brandon Lewis told me he's running late because` |
| 11 | 4.87 | `just texted me saying he'll be about twenty` |
| 12 | 4.84 | `<|begin_of_text|>Tyler Bennett told me he's picking up lunch` |
| 13 | 4.81 | `Jason Alvarez told me he's planning to grab coffee` |
| 14 | 4.81 | `Andrew Wilson told me he's planning to drive up` |
| 15 | 4.79 | `Daniel Armstrong told me he's planning to grab coffee` |
| 16 | 4.77 | `Christopher Davis told me he's planning to drive up` |
| 17 | 4.75 | `Tyler Jackson told me he's planning to drive up` |
| 18 | 4.67 | `just texted me saying he'll be about twenty` |
| 19 | 4.64 | `Brandon Kim told me he's planning to visit his` |
| 20 | 4.64 | `Michael Santos told me he's planning to grab coffee` |

### Rank 8  feature 12807

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 4.78 | `<|begin_of_text|>Priya Sharma told me she's running late` |
| 2 | 4.56 | `<|begin_of_text|>Natalie Garcia told me she's` |
| 3 | 4.28 | `<|begin_of_text|>Jennifer Brooks told me she's planning to` |
| 4 | 4.27 | `Amanda Kowalski told me she'd` |
| 5 | 4.22 | `<|begin_of_text|>Amanda Rodriguez told me she's` |
| 6 | 4.20 | `Samantha Patel told me she's picking up` |
| 7 | 4.20 | `<|begin_of_text|>David O'Brien told me he's planning to` |
| 8 | 4.18 | `<|begin_of_text|>Isabella Patel told me she's planning to` |
| 9 | 4.13 | `<|begin_of_text|>Sarah O'Brien told me she's running late` |
| 10 | 4.06 | `<|begin_of_text|>Jessica Martinez just texted me` |
| 11 | 4.02 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 12 | 4.02 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 13 | 4.02 | `<|begin_of_text|>Jessica Martinez told me she'd` |
| 14 | 4.02 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 15 | 4.02 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 16 | 4.02 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 17 | 3.98 | `tany O'Connor told me she'd bring the` |
| 18 | 3.97 | `<|begin_of_text|>Christopher Wallace told me he's` |
| 19 | 3.94 | `<|begin_of_text|>Christopher Walsh told me he's planning to` |
| 20 | 3.91 | `<|begin_of_text|>Rachel Turner just texted me` |

### Rank 9  feature 19488

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 8.65 | `<|begin_of_text|>Carlos Ramirez told me she'd` |
| 2 | 7.75 | `<|begin_of_text|>Rebecca Thompson told me she's` |
| 3 | 7.65 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 4 | 7.65 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 5 | 7.65 | `<|begin_of_text|>Jessica Martinez told me she'd` |
| 6 | 7.65 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 7 | 7.65 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 8 | 7.65 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 9 | 7.58 | `<|begin_of_text|>Isabella Patel told me she's` |
| 10 | 7.37 | `<|begin_of_text|>Samantha Patel told me she's` |
| 11 | 7.25 | `<|begin_of_text|>Christopher Davis told me he's` |
| 12 | 7.10 | `<|begin_of_text|>Olivia Turner told me she's` |
| 13 | 6.87 | `<|begin_of_text|>Natalie Garcia told me she's` |
| 14 | 6.72 | `<|begin_of_text|>Olivia Thompson told me she's` |
| 15 | 6.71 | `<|begin_of_text|>Emily Rodriguez told me she's` |
| 16 | 6.71 | `<|begin_of_text|>Emily Rodriguez told me she's` |
| 17 | 6.71 | `<|begin_of_text|>Emily Rodriguez told me she's` |
| 18 | 6.70 | `Amanda Kowalski told me she'd` |
| 19 | 6.66 | `<|begin_of_text|>Amanda Rodriguez told me she's` |
| 20 | 6.58 | `<|begin_of_text|>Michelle Foster told me she's` |

### Rank 10  feature 22538

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.79 | `<|begin_of_text|>Christopher Wallace told me he's` |
| 2 | 6.66 | `<|begin_of_text|>Amanda Rodriguez told me she's` |
| 3 | 6.57 | `<|begin_of_text|>Samantha Lee told me she's` |
| 4 | 6.57 | `<|begin_of_text|>Samantha Lee told me she's` |
| 5 | 6.52 | `<|begin_of_text|>Marcus Sullivan told me he's` |
| 6 | 6.45 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 7 | 6.45 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 8 | 6.45 | `<|begin_of_text|>Jessica Martinez told me she'd` |
| 9 | 6.45 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 10 | 6.44 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 11 | 6.44 | `<|begin_of_text|>Jessica Martinez told me she's` |
| 12 | 6.41 | `<|begin_of_text|>Amanda Lee told me she's` |
| 13 | 6.38 | `<|begin_of_text|>Carlos Ramirez told me she'd` |
| 14 | 6.37 | `<|begin_of_text|>David Kim told me he's` |
| 15 | 6.37 | `<|begin_of_text|>David Kim told me he's` |
| 16 | 6.37 | `<|begin_of_text|>David Kim told me he's` |
| 17 | 6.32 | `<|begin_of_text|>Ryan Cooper told me she's` |
| 18 | 6.29 | `<|begin_of_text|>Emily Rodriguez told me she's` |
| 19 | 6.29 | `<|begin_of_text|>Emily Rodriguez told me she's` |
| 20 | 6.29 | `<|begin_of_text|>Emily Rodriguez told me she's` |

### Rank 11  feature 26982

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 14.39 | `<|begin_of_text|>Tyler Bennett told me` |
| 2 | 14.39 | `<|begin_of_text|>Tyler Jackson told me` |
| 3 | 14.39 | `<|begin_of_text|>Tyler Nguyen told me` |
| 4 | 11.43 | `<|begin_of_text|>Brandon Clarke told me` |
| 5 | 11.43 | `<|begin_of_text|>Brandon Lewis told me` |
| 6 | 11.43 | `<|begin_of_text|>Brandon Kelly just text` |
| 7 | 11.43 | `<|begin_of_text|>Brandon Kim told me` |
| 8 | 10.78 | `<|begin_of_text|>Ryan Campbell told me` |
| 9 | 10.78 | `<|begin_of_text|>Ryan Cooper told me` |
| 10 | 10.78 | `<|begin_of_text|>Ryan Anderson told me` |
| 11 | 10.21 | `<|begin_of_text|>Kevin Thompson told me` |
| 12 | 10.21 | `<|begin_of_text|>Kevin Brown told me` |
| 13 | 10.21 | `<|begin_of_text|>Kevin Patel just text` |
| 14 | 9.10 | `<|begin_of_text|>Marcus Sullivan told me` |
| 15 | 9.10 | `<|begin_of_text|>Marcus Johnson told me` |
| 16 | 9.10 | `<|begin_of_text|>Marcus Johnson told me` |
| 17 | 8.70 | `<|begin_of_text|>Laura Bennett just text` |
| 18 | 8.45 | `<|begin_of_text|>Christopher Walsh told me` |
| 19 | 8.45 | `<|begin_of_text|>Christopher Wallace told me` |
| 20 | 8.45 | `<|begin_of_text|>Christopher Wu told me` |

### Rank 12  feature 9520

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 4.77 | `<|begin_of_text|>Robert Chen told me she'd bring the` |
| 2 | 4.41 | `<|begin_of_text|>Michelle Foster told me she's picking up` |
| 3 | 4.39 | `<|begin_of_text|>Christopher Hall told me she's planning to` |
| 4 | 4.35 | `<|begin_of_text|>Emily Richardson told me she's planning to` |
| 5 | 4.27 | `<|begin_of_text|>Jason Alvarez told me he's planning to` |
| 6 | 4.19 | `<|begin_of_text|>Christopher Walsh told me he's planning to` |
| 7 | 4.18 | `<|begin_of_text|>Sarah Mitchell told me she's planning to` |
| 8 | 4.18 | `Natasha Ivanova told me she's running late` |
| 9 | 4.18 | `<|begin_of_text|>Sarah O'Brien told me she's running late` |
| 10 | 4.17 | `<|begin_of_text|>Lisa Patel told me she's planning to` |
| 11 | 4.16 | `<|begin_of_text|>Kevin Thompson told me he's picking up` |
| 12 | 4.14 | `Chang just texted me saying he'll be about` |
| 13 | 4.12 | `Nguyen just texted me saying he'll be about` |
| 14 | 4.09 | `<|begin_of_text|>Jennifer Brooks told me she's planning to` |
| 15 | 4.07 | `<|begin_of_text|>Amanda Lee told me she's picking up` |
| 16 | 4.06 | `<|begin_of_text|>Sarah Kim told me she'd bring the` |
| 17 | 4.05 | `Nina Petrov told me she'd bring the` |
| 18 | 4.05 | `<|begin_of_text|>Emily Zhang told me she's running late` |
| 19 | 4.04 | `<|begin_of_text|>Emily Rodriguez told me she's planning to` |
| 20 | 4.04 | `<|begin_of_text|>Emily Rodriguez told me she's picking up` |

### Rank 13  feature 6247

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.52 | `<|begin_of_text|>Brandon Clarke told me he's picking up` |
| 2 | 5.44 | `<|begin_of_text|>Emily Zhang told me she's running late` |
| 3 | 5.05 | `<|begin_of_text|>Amanda Rodriguez told me she's planning to` |
| 4 | 4.78 | `<|begin_of_text|>Sarah Mitchell told me she's planning to` |
| 5 | 4.76 | `<|begin_of_text|>Amanda Lawson told me she's planning to` |
| 6 | 4.65 | `<|begin_of_text|>Ryan Anderson told me he's planning to` |
| 7 | 4.63 | `<|begin_of_text|>Emily Richardson told me she's planning to` |
| 8 | 4.54 | `<|begin_of_text|>Rachel Adams told me she's planning to` |
| 9 | 4.51 | `<|begin_of_text|>Jessica Martinez told me she's running late` |
| 10 | 4.51 | `<|begin_of_text|>Jessica Martinez told me she's planning to` |
| 11 | 4.50 | `<|begin_of_text|>Jessica Martinez told me she's picking up` |
| 12 | 4.50 | `<|begin_of_text|>Jessica Martinez told me she's planning to` |
| 13 | 4.50 | `<|begin_of_text|>Jessica Martinez told me she'd bring the` |
| 14 | 4.50 | `<|begin_of_text|>Jessica Martinez told me she's planning to` |
| 15 | 4.49 | `<|begin_of_text|>Emily Rodriguez told me she's planning to` |
| 16 | 4.49 | `<|begin_of_text|>Emily Rodriguez told me she's picking up` |
| 17 | 4.49 | `<|begin_of_text|>Emily Rodriguez told me she's planning to` |
| 18 | 4.43 | `Samantha Patel told me she's picking up` |
| 19 | 4.28 | `<|begin_of_text|>Rebecca Thompson told me she's planning to` |
| 20 | 4.25 | `<|begin_of_text|>Olivia Turner told me she's planning to` |

### Rank 14  feature 13701

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.73 | `<|begin_of_text|>Michael Santos told me he's planning to grab` |
| 2 | 7.56 | `<|begin_of_text|>Michael Torres told me he's running late because` |
| 3 | 7.52 | `<|begin_of_text|>Marcus Sullivan told me he's planning to visit` |
| 4 | 7.51 | `<|begin_of_text|>Christopher Walsh told me he's planning to visit` |
| 5 | 7.50 | `<|begin_of_text|>Daniel Armstrong told me he's planning to grab` |
| 6 | 7.50 | `<|begin_of_text|>Kevin Brown told me he's planning to drive` |
| 7 | 7.49 | `<|begin_of_text|>Christopher Davis told me he's planning to drive` |
| 8 | 7.43 | `<|begin_of_text|>Daniel Morrison told me he's picking up lunch` |
| 9 | 7.42 | `<|begin_of_text|>Jason Alvarez told me he's planning to grab` |
| 10 | 7.41 | `<|begin_of_text|>Tyler Jackson told me he's planning to drive` |
| 11 | 7.39 | `<|begin_of_text|>Tyler Bennett told me he's picking up lunch` |
| 12 | 7.38 | `<|begin_of_text|>Lisa Patel told me she's planning to grab` |
| 13 | 7.34 | `atalie Garcia told me she's planning to drive` |
| 14 | 7.34 | `<|begin_of_text|>Kevin Thompson told me he's picking up lunch` |
| 15 | 7.32 | `<|begin_of_text|>Andrew Wilson told me he's planning to drive` |
| 16 | 7.31 | `<|begin_of_text|>Christopher Wu told me he's picking up lunch` |
| 17 | 7.26 | `asha Ivanova told me she's running late because` |
| 18 | 7.25 | `Sophia Nguyen told me she's planning to visit` |
| 19 | 7.23 | `<|begin_of_text|>Emily Richardson told me she's planning to visit` |
| 20 | 7.22 | `<|begin_of_text|>Brandon Kim told me he's planning to visit` |

### Rank 15  feature 14341

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 4.97 | `'s picking up lunch around noon if anyone wants to` |
| 2 | 4.97 | `'s picking up lunch around noon if anyone wants to` |
| 3 | 4.75 | `O'Brien told me he's planning to visit his` |
| 4 | 4.70 | `'s picking up lunch around noon if anyone wants to` |
| 5 | 4.62 | `'s picking up lunch around noon if anyone wants to` |
| 6 | 4.60 | `'s picking up lunch around noon if anyone wants to` |
| 7 | 4.57 | `David Kim told me he's planning to grab coffee` |
| 8 | 4.57 | `David Kim told me he's planning to drive up` |
| 9 | 4.37 | `Andrew Wilson told me he's planning to drive up` |
| 10 | 4.25 | `'s picking up lunch around noon if anyone wants to` |
| 11 | 4.20 | `Michael Santos told me he's planning to grab coffee` |
| 12 | 4.19 | `'s picking up lunch around noon if anyone wants to` |
| 13 | 4.14 | `told me he's planning to grab coffee with us` |
| 14 | 4.04 | `'s picking up lunch around noon if anyone wants to` |
| 15 | 4.03 | `Christopher Walsh told me he's planning to visit his` |
| 16 | 3.99 | `Ryan Anderson told me he's planning to visit his` |
| 17 | 3.86 | `'s picking up lunch around noon if anyone wants to` |
| 18 | 3.84 | `told me he's planning to grab coffee with us` |
| 19 | 3.81 | `ki told me she'd bring the lasagna to` |
| 20 | 3.81 | `Kevin Brown told me he's planning to drive up` |

### Rank 16  feature 17154

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.50 | `down on the highway this morning.` |
| 2 | 5.44 | `told me she's running late because her car broke` |
| 3 | 5.00 | `told me she's running late because her car broke` |
| 4 | 4.61 | `told me he's running late because his car broke` |
| 5 | 4.56 | `<|begin_of_text|>Michael Nguyen just texted me saying he` |
| 6 | 4.53 | `told me he's running late because his car broke` |
| 7 | 4.48 | `told me she's running late because her car broke` |
| 8 | 4.31 | `<|begin_of_text|>Daniel Morrison just texted me saying he` |
| 9 | 4.02 | `<|begin_of_text|>Sarah Kim told me she'd bring the` |
| 10 | 4.01 | `told me he's running late because his car broke` |
| 11 | 3.95 | `<|begin_of_text|>Sophia Nguyen told me she's planning to` |
| 12 | 3.94 | `told me he's running late because his car broke` |
| 13 | 3.86 | `<|begin_of_text|>Christopher Wu told me he's picking up` |
| 14 | 3.79 | `<|begin_of_text|>Brandon Kelly just texted me saying he` |
| 15 | 3.79 | `told me he's running late because his car broke` |
| 16 | 3.74 | `<|begin_of_text|>Derek Chang just texted me saying he` |
| 17 | 3.73 | `told me she's running late because her car broke` |
| 18 | 3.65 | `<|begin_of_text|>Emily Rodriguez told me she's planning to` |
| 19 | 3.65 | `<|begin_of_text|>Emily Rodriguez told me she's picking up` |
| 20 | 3.65 | `<|begin_of_text|>Emily Rodriguez told me she's planning to` |

### Rank 17  feature 21518

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.51 | `Martinez just texted me saying she'll be about` |
| 2 | 5.14 | `Kelly just texted me saying he'll be about` |
| 3 | 4.96 | `Foster just texted me saying she'll be about` |
| 4 | 4.43 | `Turner just texted me saying she'll be about` |
| 5 | 4.38 | `Patel just texted me saying he'll be about` |
| 6 | 4.38 | `Rodriguez just texted me saying she'll be about` |
| 7 | 4.21 | `Bennett just texted me saying she'll be about` |
| 8 | 4.16 | `Morrison just texted me saying he'll be about` |
| 9 | 4.06 | `if anyone wants to join her.` |
| 10 | 4.05 | `Chang just texted me saying he'll be about` |
| 11 | 4.04 | `Nguyen just texted me saying he'll be about` |
| 12 | 3.81 | `if anyone wants to join him.` |
| 13 | 3.55 | `if anyone wants to join her.` |
| 14 | 3.55 | `if anyone wants to join her.` |
| 15 | 3.52 | `if anyone wants to join him.` |
| 16 | 3.50 | `<|begin_of_text|>Marcus Johnson told me she'd bring the` |
| 17 | 3.50 | `<|begin_of_text|>Marcus Johnson told me she's planning to` |
| 18 | 3.43 | `if anyone wants to join him.` |
| 19 | 3.36 | `<|begin_of_text|>Jason Kim told me she's planning to` |
| 20 | 3.28 | `if anyone wants to join him.` |

### Rank 18  feature 16084

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.08 | `car broke down on the highway this morning.` |
| 2 | 4.69 | `car broke down on the highway this morning.` |
| 3 | 4.54 | `car broke down on the highway this morning.` |
| 4 | 4.29 | `adopt a puppy from the shelter next weekend.` |
| 5 | 4.23 | `car broke down on the highway this morning.` |
| 6 | 4.06 | `me she's planning to adopt a puppy from the` |
| 7 | 3.89 | `me she's planning to adopt a puppy from the` |
| 8 | 3.86 | `car broke down on the highway this morning.` |
| 9 | 3.76 | `to visit her cousin in Portland next weekend.` |
| 10 | 3.75 | `to visit her cousin in Portland next weekend.` |
| 11 | 3.71 | `car broke down on the highway this morning.` |
| 12 | 3.59 | `adopt a puppy from the shelter next weekend.` |
| 13 | 3.55 | `adopt a puppy from the shelter next weekend.` |
| 14 | 3.49 | `adopt a puppy from the shelter next weekend.` |
| 15 | 3.45 | `adopt a puppy from the shelter next weekend.` |
| 16 | 3.41 | `adopt a puppy from the shelter next weekend.` |
| 17 | 3.41 | `car broke down on the highway this morning.` |
| 18 | 3.38 | `car broke down on the highway this morning.` |
| 19 | 3.31 | `adopt a puppy from the shelter next weekend.` |
| 20 | 3.20 | `she's planning to drive up to the lake house` |

### Rank 19  feature 13972

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 12.94 | `<|begin_of_text|>Amanda Lee` |
| 2 | 12.94 | `<|begin_of_text|>Samantha` |
| 3 | 12.94 | `<|begin_of_text|>Samantha` |
| 4 | 12.94 | `<|begin_of_text|>Natalie` |
| 5 | 12.94 | `<|begin_of_text|>Jessica Martinez told` |
| 6 | 12.94 | `<|begin_of_text|>Ryan Campbell told` |
| 7 | 12.94 | `<|begin_of_text|>Priya Sharma` |
| 8 | 12.94 | `<|begin_of_text|>David Kim told` |
| 9 | 12.94 | `<|begin_of_text|>Sarah O'Brien` |
| 10 | 12.94 | `<|begin_of_text|>Michael Torres told` |
| 11 | 12.94 | `<|begin_of_text|>Emily Zhang told` |
| 12 | 12.94 | `<|begin_of_text|>Brandon Lewis told` |
| 13 | 12.94 | `<|begin_of_text|>Natasha Ivan` |
| 14 | 12.94 | `<|begin_of_text|>Justin Walker told` |
| 15 | 12.94 | `<|begin_of_text|>Jessica Martinez just` |
| 16 | 12.94 | `<|begin_of_text|>Derek Chang` |
| 17 | 12.94 | `<|begin_of_text|>Samantha` |
| 18 | 12.94 | `<|begin_of_text|>Michael Nguyen just` |
| 19 | 12.94 | `<|begin_of_text|>Amanda Foster` |
| 20 | 12.94 | `<|begin_of_text|>Brandon Kelly just` |

### Rank 20  feature 26222

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.67 | `<|begin_of_text|>Michael Nguyen just texted me saying he'll` |
| 2 | 5.53 | `'s planning to grab coffee with us tomorrow morning around` |
| 3 | 5.45 | `<|begin_of_text|>Rachel Turner just texted me saying she'll` |
| 4 | 5.42 | `<|begin_of_text|>Kevin Patel just texted me saying he'll` |
| 5 | 5.36 | `'s planning to grab coffee with us tomorrow morning around` |
| 6 | 5.26 | `'s planning to grab coffee with us tomorrow morning around` |
| 7 | 5.21 | `'s planning to grab coffee with us tomorrow morning around` |
| 8 | 5.19 | `<|begin_of_text|>Daniel Morrison just texted me saying he'll` |
| 9 | 5.17 | `'s planning to grab coffee with us tomorrow morning around` |
| 10 | 5.15 | `'s planning to grab coffee with us tomorrow morning around` |
| 11 | 5.14 | `Amanda Foster just texted me saying she'll` |
| 12 | 5.14 | `'s planning to grab coffee with us tomorrow morning around` |
| 13 | 5.12 | `'s planning to grab coffee with us tomorrow morning around` |
| 14 | 5.10 | `<|begin_of_text|>Brandon Kelly just texted me saying he'll` |
| 15 | 5.08 | `'s planning to grab coffee with us tomorrow morning around` |
| 16 | 5.03 | `amantha Rodriguez just texted me saying she'll` |
| 17 | 4.98 | `'s planning to grab coffee with us tomorrow morning around` |
| 18 | 4.92 | `<|begin_of_text|>Jessica Martinez just texted me saying she'll` |
| 19 | 4.90 | `<|begin_of_text|>Laura Bennett just texted me saying she'll` |
| 20 | 4.85 | `Derek Chang just texted me saying he'll` |
