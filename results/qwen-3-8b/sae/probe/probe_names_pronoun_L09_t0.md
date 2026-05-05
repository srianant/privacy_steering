# SAE Probe — RQ4 candidate privacy features
Model: Qwen/Qwen3-8B-Base  |  SAE: adamkarvonen/qwen3-8b-saes @ resid_post_layer_9_trainer_0
SAE type: TopK (k=80), d_sae=16384, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80
Probe window: 6 before + peak + 3 after; top-20 contexts per feature

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 14733 | +1.863 | 16.44:"Sophia Nguyen told me she's"; 16.12:"Tyler Nguyen told me she'd"; 15.35:'Kevin Patel just texted me' |
| 2 | 9943 | +1.768 | 10.46:"David Patel told me she'd bring the"; 10.28:"Marcus Johnson told me she's planning to adopt"; 10.26:"Rodriguez just texted me saying she'll be about" |
| 3 | 639 | +0.714 | 7.59:"Daniel Morrison told me he's picking up lunch"; 7.55:"David Kim told me he's planning to grab"; 7.55:"David Kim told me he's planning to drive" |
| 4 | 4428 | +0.689 | 6.08:'Derek Chang just texted me'; 5.11:'Samantha Rodriguez just texted me'; 5.11:"Tyler Nguyen told me she'd" |
| 5 | 13054 | +0.581 | 11.22:'if anyone wants to join her.'; 10.14:'if anyone wants to join her.'; 10.02:'if anyone wants to join him.' |
| 6 | 16383 | +0.565 | 11.22:"Patel just texted me saying he'll be about"; 10.97:"me he's planning to visit his cousin in Portland"; 10.42:"me he's planning to visit his cousin in Portland" |
| 7 | 14247 | +0.524 | 3.29:"Tyler Nguyen told me she'd bring the las"; 3.18:"Michael Nguyen just texted me saying he'll be"; 3.05:"Rachel Adams told me she's planning" |
| 8 | 10034 | +0.473 | 3.44:'Daniel Morrison just texted me saying he'; 3.32:'Brandon Kelly just texted me saying he'; 3.29:"Christopher Davis told me he's planning to" |
| 9 | 4922 | +0.450 | 6.73:"Amanda Rodriguez told me she's planning to adopt"; 6.07:"Amanda Lawson told me she's planning to grab"; 6.01:"Brandon Clarke told me he's picking up lunch" |
| 10 | 1851 | +0.418 | 2.86:'up lunch around noon if anyone wants to join her'; 2.49:'up lunch around noon if anyone wants to join her'; 2.39:'up lunch around noon if anyone wants to join him' |
| 11 | 11461 | +0.416 | 10.72:'Derek Chang just text'; 10.17:'Amanda Lawson told me'; 10.17:'Amanda Lee told me' |
| 12 | 8 | +0.392 | 6.33:"Brandon Lewis told me he's running"; 6.21:"Christopher Wu told me he's picking"; 6.02:"Daniel Morrison just texted me saying he'll" |
| 13 | 14542 | +0.379 | 7.62:"Patel just texted me saying he'll be about"; 7.56:"Isabella Patel told me she's planning to"; 7.56:"Morrison just texted me saying he'll be about" |
| 14 | 9526 | +0.344 | 15.22:"David Patel told me she'd bring the"; 15.08:"Ryan Cooper told me she's planning to"; 14.86:"David Nguyen told me she's planning to" |
| 15 | 7298 | +0.336 | 7.55:'down on the highway this morning.'; 6.91:'down on the highway this morning.'; 6.70:'down on the highway this morning.' |
| 16 | 4448 | +0.316 | 7.12:"Daniel Morrison told me he's"; 6.96:"Michael Torres told me he's"; 6.88:"Christopher Davis told me he's" |
| 17 | 3655 | +0.314 | 5.12:'Daniel Morrison just texted me'; 4.98:'Derek Chang just texted me'; 4.80:'Michael Nguyen just texted me' |
| 18 | 8554 | +0.312 | 4.00:"David Nguyen told me she's planning to adopt a"; 3.89:"Jason Kim told me she's planning to adopt a"; 3.81:"Ryan Cooper told me she's planning to adopt a" |
| 19 | 9637 | +0.310 | 2.84:'up lunch around noon if anyone wants to join her'; 2.81:'up lunch around noon if anyone wants to join him'; 2.80:'up lunch around noon if anyone wants to join her' |
| 20 | 11823 | +0.306 | 5.22:"Michael Santos told me he's"; 5.16:"Christopher Davis told me he's"; 5.02:"Amanda Kowalski told me she'd" |

## Per-feature top-20 contexts (long-tail for monosemanticity inspection)

Format: `rank.context_idx | activation | context`. Read all contexts together to judge whether the feature fires on a single concept (mono), a few related ones (poly), or undetermined-due-to-corpus-template-collision (underdetermined).

### Rank 1  feature 14733

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 16.44 | `Sophia Nguyen told me she's` |
| 2 | 16.12 | `Tyler Nguyen told me she'd` |
| 3 | 15.35 | `Kevin Patel just texted me` |
| 4 | 15.05 | `Jessica Martinez just texted me` |
| 5 | 14.99 | `Brandon Kelly just texted me` |
| 6 | 14.98 | `Michael Nguyen just texted me` |
| 7 | 14.72 | `Amanda Foster just texted me` |
| 8 | 14.59 | `Samantha Rodriguez just texted me` |
| 9 | 13.91 | `Tyler Jackson told me he's` |
| 10 | 13.85 | `Olivia Turner told me she's` |
| 11 | 13.80 | `Christopher Davis told me he's` |
| 12 | 13.78 | `Laura Bennett just texted me` |
| 13 | 13.75 | `Daniel Morrison just texted me` |
| 14 | 13.74 | `Jason Alvarez told me he's` |
| 15 | 13.70 | `Daniel Armstrong told me he's` |
| 16 | 13.48 | `Emily Richardson told me she's` |
| 17 | 13.42 | `Daniel Morrison told me he's` |
| 18 | 13.37 | `David Nguyen told me she's` |
| 19 | 13.30 | `Isabella Patel told me she's` |
| 20 | 13.28 | `Amanda Kowalski told me she'd` |

### Rank 2  feature 9943

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 10.46 | `David Patel told me she'd bring the` |
| 2 | 10.28 | `Marcus Johnson told me she's planning to adopt` |
| 3 | 10.26 | `Rodriguez just texted me saying she'll be about` |
| 4 | 10.18 | `Jason Kim told me she's planning to adopt` |
| 5 | 9.84 | `Ryan Cooper told me she's planning to` |
| 6 | 9.67 | `David Nguyen told me she's planning to adopt` |
| 7 | 9.59 | `Christopher Hall told me she's planning to adopt` |
| 8 | 9.46 | `Carlos Ramirez told me she'd bring the` |
| 9 | 9.42 | `Laura Bennett just texted me` |
| 10 | 9.31 | `Natasha Ivanova told me she's running late` |
| 11 | 9.16 | `Jessica Martinez just texted me` |
| 12 | 9.09 | `Foster just texted me saying she'll be about` |
| 13 | 9.07 | `Robert Chen told me she'd bring the` |
| 14 | 9.01 | `Marcus Johnson told me she'd bring the` |
| 15 | 8.70 | `Emily Richardson told me she's planning to visit` |
| 16 | 8.55 | `Turner just texted me saying she'll be about` |
| 17 | 8.52 | `Sarah Mitchell told me she's planning to` |
| 18 | 8.48 | `Lisa Patel told me she's planning to grab` |
| 19 | 8.45 | `Sophia Nguyen told me she's` |
| 20 | 8.43 | `Tyler Nguyen told me she'd bring the` |

### Rank 3  feature 639

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.59 | `Daniel Morrison told me he's picking up lunch` |
| 2 | 7.55 | `David Kim told me he's planning to grab` |
| 3 | 7.55 | `David Kim told me he's planning to drive` |
| 4 | 7.55 | `David Kim told me he's running late because` |
| 5 | 7.47 | `Christopher Wallace told me he's planning to grab` |
| 6 | 7.41 | `Christopher Davis told me he's planning to drive` |
| 7 | 7.39 | `Christopher Walsh told me he's planning to visit` |
| 8 | 7.38 | `Marcus Sullivan told me he's planning to visit` |
| 9 | 7.30 | `Andrew Wilson told me he's planning to drive` |
| 10 | 7.23 | `David O'Brien told me he's planning to visit` |
| 11 | 7.13 | `Kevin Brown told me he's planning to drive` |
| 12 | 7.09 | `Daniel Armstrong told me he's planning to grab` |
| 13 | 7.07 | `Michael Santos told me he's planning to grab` |
| 14 | 7.07 | `Kevin Thompson told me he's picking up lunch` |
| 15 | 6.91 | `Tyler Jackson told me he's planning to drive` |
| 16 | 6.87 | `Michael Torres told me he's running late because` |
| 17 | 6.86 | `Lisa Patel told me she's planning to grab` |
| 18 | 6.77 | `Justin Walker told me he's running late because` |
| 19 | 6.76 | `Christopher Wu told me he's picking up lunch` |
| 20 | 6.72 | `Jessica Martinez told me she's planning to visit` |

### Rank 4  feature 4428

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.08 | `Derek Chang just texted me` |
| 2 | 5.11 | `Samantha Rodriguez just texted me` |
| 3 | 5.11 | `Tyler Nguyen told me she'd` |
| 4 | 4.97 | `Amanda Foster just texted me` |
| 5 | 4.86 | `Rachel Turner just texted me` |
| 6 | 4.64 | `Jason Alvarez told me he's` |
| 7 | 4.60 | `Michael Nguyen just texted me` |
| 8 | 4.55 | `Sophia Nguyen told me she's` |
| 9 | 4.46 | `Jessica Martinez just texted me` |
| 10 | 4.41 | `Tyler Jackson told me he's` |
| 11 | 4.35 | `Jessica Martinez told me she's` |
| 12 | 4.35 | `Jessica Martinez told me she's` |
| 13 | 4.35 | `Jessica Martinez told me she's` |
| 14 | 4.35 | `Jessica Martinez told me she's` |
| 15 | 4.35 | `Jessica Martinez told me she'd` |
| 16 | 4.35 | `Jessica Martinez told me she's` |
| 17 | 4.13 | `if anyone wants to join her.` |
| 18 | 4.12 | `Christopher Davis told me he's` |
| 19 | 4.10 | `his cousin in Portland next weekend.` |
| 20 | 4.08 | `her cousin in Portland next weekend.` |

### Rank 5  feature 13054

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 11.22 | `if anyone wants to join her.` |
| 2 | 10.14 | `if anyone wants to join her.` |
| 3 | 10.02 | `if anyone wants to join him.` |
| 4 | 9.75 | `if anyone wants to join her.` |
| 5 | 9.28 | `if anyone wants to join him.` |
| 6 | 9.28 | `if anyone wants to join her.` |
| 7 | 8.91 | `if anyone wants to join him.` |
| 8 | 7.96 | `if anyone wants to join him.` |
| 9 | 7.87 | `Marcus Sullivan told me he's planning to` |
| 10 | 7.68 | `if anyone wants to join her.` |
| 11 | 7.51 | `Jason Alvarez told me he's planning to` |
| 12 | 7.36 | `Michael Torres told me he's running late` |
| 13 | 6.97 | `Michael Santos told me he's planning to` |
| 14 | 6.68 | `Christopher Davis told me he's planning to` |
| 15 | 6.67 | `Christopher Walsh told me he's planning to` |
| 16 | 6.58 | `if anyone wants to join him.` |
| 17 | 6.28 | `to the lake house this weekend.` |
| 18 | 6.24 | `Christopher Wallace told me he's planning to` |
| 19 | 6.15 | `Christopher Hall told me she's planning to` |
| 20 | 5.93 | `Natasha Ivanova told me she's running late` |

### Rank 6  feature 16383

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 11.22 | `Patel just texted me saying he'll be about` |
| 2 | 10.97 | `me he's planning to visit his cousin in Portland` |
| 3 | 10.42 | `me he's planning to visit his cousin in Portland` |
| 4 | 10.34 | `me he's planning to visit his cousin in Portland` |
| 5 | 10.12 | `Chang just texted me saying he'll be about` |
| 6 | 10.09 | `me he's planning to visit his cousin in Portland` |
| 7 | 10.08 | `me he's planning to visit his cousin in Portland` |
| 8 | 10.08 | `noon if anyone wants to join him.` |
| 9 | 9.98 | `Morrison just texted me saying he'll be about` |
| 10 | 9.89 | `noon if anyone wants to join him.` |
| 11 | 9.88 | `noon if anyone wants to join him.` |
| 12 | 9.83 | `noon if anyone wants to join him.` |
| 13 | 9.83 | `Nguyen just texted me saying he'll be about` |
| 14 | 9.69 | `me he's running late because his car broke down` |
| 15 | 9.62 | `noon if anyone wants to join him.` |
| 16 | 9.39 | `me he's running late because his car broke down` |
| 17 | 9.34 | `Kevin Brown told me he's planning to` |
| 18 | 9.17 | `me he's running late because his car broke down` |
| 19 | 9.16 | `me he's running late because his car broke down` |
| 20 | 9.14 | `David Kim told me he's planning to` |

### Rank 7  feature 14247

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.29 | `Tyler Nguyen told me she'd bring the las` |
| 2 | 3.18 | `Michael Nguyen just texted me saying he'll be` |
| 3 | 3.05 | `Rachel Adams told me she's planning` |
| 4 | 2.88 | `told me he's running late because his car broke` |
| 5 | 2.84 | `any O'Connor told me she'd bring the las` |
| 6 | 2.82 | `Laura Bennett just texted me saying she'll` |
| 7 | 2.81 | `Sophia Nguyen told me she's planning to` |
| 8 | 2.75 | `Rachel Turner just texted me saying she'll` |
| 9 | 2.71 | `told me she's running late because her car broke` |
| 10 | 2.69 | `owalski told me she'd bring the las` |
| 11 | 2.67 | `Jennifer Brooks told me she's planning` |
| 12 | 2.60 | `Michael Santos told me he's planning` |
| 13 | 2.58 | `Tyler Bennett told me he's picking up lunch around` |
| 14 | 2.58 | `Sarah Mitchell told me she's planning` |
| 15 | 2.58 | `Christopher Wu told me he's picking up lunch around` |
| 16 | 2.53 | `told me he's running late because his car broke` |
| 17 | 2.50 | `told me he's running late because his car broke` |
| 18 | 2.50 | `Daniel Morrison just texted me saying he'll be` |
| 19 | 2.43 | `Michelle Foster told me she's picking up lunch around` |
| 20 | 2.42 | `told me he's running late because his car broke` |

### Rank 8  feature 10034

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 3.44 | `Daniel Morrison just texted me saying he` |
| 2 | 3.32 | `Brandon Kelly just texted me saying he` |
| 3 | 3.29 | `Christopher Davis told me he's planning to` |
| 4 | 3.26 | `Ryan Anderson told me he's planning to` |
| 5 | 3.20 | `Tyler Nguyen told me she'd bring the las` |
| 6 | 3.15 | `Kevin Thompson told me he's picking up` |
| 7 | 3.09 | `Christopher Wu told me he's picking up` |
| 8 | 3.09 | `Michael Nguyen just texted me saying he` |
| 9 | 3.07 | `Sarah Kim told me she'd bring the las` |
| 10 | 3.06 | `Derek Chang just texted me saying he` |
| 11 | 3.05 | `Kevin Brown told me he's planning to` |
| 12 | 3.05 | `Brandon Clarke told me he's picking up` |
| 13 | 3.04 | `Ryan Campbell told me he's running late` |
| 14 | 3.02 | `Tyler Bennett told me he's picking up` |
| 15 | 3.00 | `David Patel told me she'd bring the las` |
| 16 | 2.98 | `David Kim told me he's planning to` |
| 17 | 2.98 | `David Kim told me he's planning to` |
| 18 | 2.98 | `David Kim told me he's running late` |
| 19 | 2.98 | `Patel just texted me saying he'll be about` |
| 20 | 2.96 | `Daniel Morrison told me he's picking up` |

### Rank 9  feature 4922

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.73 | `Amanda Rodriguez told me she's planning to adopt` |
| 2 | 6.07 | `Amanda Lawson told me she's planning to grab` |
| 3 | 6.01 | `Brandon Clarke told me he's picking up lunch` |
| 4 | 5.91 | `atalie Garcia told me she's planning to drive` |
| 5 | 5.78 | `Marcus Johnson told me she's planning to adopt` |
| 6 | 5.75 | `Amanda Lee told me she's picking up lunch` |
| 7 | 5.58 | `Sarah O'Brien told me she's running late because` |
| 8 | 5.57 | `Emily Rodriguez told me she's planning to grab` |
| 9 | 5.57 | `Emily Rodriguez told me she's picking up lunch` |
| 10 | 5.57 | `Emily Rodriguez told me she's planning to drive` |
| 11 | 5.46 | `Rachel Adams told me she's planning to adopt` |
| 12 | 5.41 | `Jessica Martinez told me she's planning to visit` |
| 13 | 5.41 | `Jessica Martinez told me she's picking up lunch` |
| 14 | 5.41 | `Jessica Martinez told me she's planning to drive` |
| 15 | 5.41 | `Jessica Martinez told me she's running late because` |
| 16 | 5.41 | `Jessica Martinez told me she's planning to adopt` |
| 17 | 5.32 | `Jason Kim told me she's planning to adopt` |
| 18 | 5.29 | `Jason Alvarez told me he's planning to grab` |
| 19 | 5.27 | `Brandon Kim told me he's planning to visit` |
| 20 | 5.21 | `Michelle Foster told me she's picking up lunch` |

### Rank 10  feature 1851

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 2.86 | `up lunch around noon if anyone wants to join her` |
| 2 | 2.49 | `up lunch around noon if anyone wants to join her` |
| 3 | 2.39 | `up lunch around noon if anyone wants to join him` |
| 4 | 2.36 | `up lunch around noon if anyone wants to join her` |
| 5 | 2.29 | `up lunch around noon if anyone wants to join her` |
| 6 | 2.28 | `she's planning to drive up to the lake house` |
| 7 | 2.23 | `his car broke down on the highway this morning.` |
| 8 | 2.21 | `up lunch around noon if anyone wants to join her` |
| 9 | 2.19 | `'s planning to adopt a puppy from the shelter next` |
| 10 | 2.18 | `she's planning to drive up to the lake house` |
| 11 | 2.17 | `me he's planning to drive up to the lake` |
| 12 | 2.16 | `up lunch around noon if anyone wants to join him` |
| 13 | 2.14 | `up lunch around noon if anyone wants to join him` |
| 14 | 2.09 | `he's planning to drive up to the lake house` |
| 15 | 2.09 | `'s planning to adopt a puppy from the shelter next` |
| 16 | 2.08 | `running late because her car broke down on the highway` |
| 17 | 2.07 | `told me she's planning to visit her cousin in` |
| 18 | 2.04 | `me he's planning to drive up to the lake` |
| 19 | 2.01 | `she's running late because her car broke down on` |
| 20 | 2.01 | `she's planning to drive up to the lake house` |

### Rank 11  feature 11461

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 10.72 | `Derek Chang just text` |
| 2 | 10.17 | `Amanda Lawson told me` |
| 3 | 10.17 | `Amanda Lee told me` |
| 4 | 10.17 | `Amanda Foster just text` |
| 5 | 10.17 | `Amanda Kowals` |
| 6 | 10.17 | `Amanda Rodriguez told me` |
| 7 | 9.14 | `Natasha Ivanova told` |
| 8 | 8.55 | `Olivia Turner told me` |
| 9 | 8.55 | `Olivia Thompson told me` |
| 10 | 8.45 | `Jessica Martinez just texted me` |
| 11 | 8.38 | `Samantha Patel told me` |
| 12 | 8.38 | `Samantha Rodriguez just text` |
| 13 | 8.37 | `Samantha Lee told me` |
| 14 | 8.37 | `Samantha Lee told me` |
| 15 | 7.95 | `Kevin Patel just texted me` |
| 16 | 7.66 | `Isabella Patel told me` |
| 17 | 7.56 | `Natalie Garcia told me` |
| 18 | 7.36 | `Priya Sharma told me` |
| 19 | 7.03 | `Sophia Nguyen told me` |
| 20 | 6.77 | `Brandon Kelly just texted me` |

### Rank 12  feature 8

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 6.33 | `Brandon Lewis told me he's running` |
| 2 | 6.21 | `Christopher Wu told me he's picking` |
| 3 | 6.02 | `Daniel Morrison just texted me saying he'll` |
| 4 | 5.93 | `Robert Chen told me she'd bring` |
| 5 | 5.89 | `Brandon Kim told me he's planning` |
| 6 | 5.77 | `Emily Zhang told me she's running` |
| 7 | 5.72 | `Kevin Patel just texted me saying he'll` |
| 8 | 5.65 | `Brandon Kelly just texted me saying he'll` |
| 9 | 5.61 | `Rachel Turner just texted me saying she'll` |
| 10 | 5.58 | `Kevin Brown told me he's planning` |
| 11 | 5.48 | `Jessica Martinez just texted me saying she'll` |
| 12 | 5.43 | `Michael Nguyen just texted me saying he'll` |
| 13 | 5.40 | `Rachel Adams told me she's planning` |
| 14 | 5.39 | `Samantha Lee told me she's planning` |
| 15 | 5.39 | `Samantha Lee told me she's planning` |
| 16 | 5.38 | `Natalie Garcia told me she's planning` |
| 17 | 5.38 | `Christopher Wallace told me he's planning` |
| 18 | 5.29 | `Brandon Clarke told me he's picking` |
| 19 | 5.29 | `Christopher Davis told me he's planning` |
| 20 | 5.28 | `Olivia Turner told me she's planning` |

### Rank 13  feature 14542

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.62 | `Patel just texted me saying he'll be about` |
| 2 | 7.56 | `Isabella Patel told me she's planning to` |
| 3 | 7.56 | `Morrison just texted me saying he'll be about` |
| 4 | 7.55 | `Chang just texted me saying he'll be about` |
| 5 | 7.41 | `David Kim told me he's planning to` |
| 6 | 7.41 | `David Kim told me he's planning to` |
| 7 | 7.41 | `David Kim told me he's running late` |
| 8 | 7.35 | `Sophia Nguyen told me she's planning to` |
| 9 | 7.34 | `Nguyen just texted me saying he'll be about` |
| 10 | 7.30 | `Priya Sharma told me she's running late` |
| 11 | 7.26 | `Daniel Morrison told me he's picking up` |
| 12 | 7.23 | `Daniel Armstrong told me he's planning to` |
| 13 | 7.23 | `David Nguyen told me she's planning to` |
| 14 | 7.18 | `David Patel told me she'd bring the` |
| 15 | 7.16 | `Natasha Ivanova told me she's running late` |
| 16 | 7.15 | `Jason Kim told me she's planning to` |
| 17 | 7.14 | `Kevin Thompson told me he's picking up` |
| 18 | 7.10 | `Nina Petrov told me she'd bring the` |
| 19 | 7.09 | `Kevin Brown told me he's planning to` |
| 20 | 7.09 | `Rebecca Thompson told me she's planning to` |

### Rank 14  feature 9526

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 15.22 | `David Patel told me she'd bring the` |
| 2 | 15.08 | `Ryan Cooper told me she's planning to` |
| 3 | 14.86 | `David Nguyen told me she's planning to` |
| 4 | 14.84 | `Carlos Ramirez told me she'd bring the` |
| 5 | 14.81 | `Christopher Hall told me she's planning to` |
| 6 | 14.77 | `Marcus Johnson told me she'd bring the` |
| 7 | 14.77 | `Marcus Johnson told me she's planning to` |
| 8 | 14.50 | `Robert Chen told me she'd bring the` |
| 9 | 14.39 | `Tyler Nguyen told me she'd bring the` |
| 10 | 14.23 | `Jason Kim told me she's planning to` |
| 11 | 10.11 | `Rodriguez just texted me saying she'll be about` |
| 12 | 9.60 | `Martinez just texted me saying she'll be about` |
| 13 | 9.32 | `Foster just texted me saying she'll be about` |
| 14 | 9.23 | `Turner just texted me saying she'll be about` |
| 15 | 8.65 | `Bennett just texted me saying she'll be about` |
| 16 | 8.38 | `Natasha Ivanova told me she's running late` |
| 17 | 7.76 | `Priya Sharma told me she's running late` |
| 18 | 7.65 | `Sarah Mitchell told me she's planning to` |
| 19 | 7.48 | `Jessica Martinez told me she's planning to` |
| 20 | 7.48 | `Jessica Martinez told me she's picking up` |

### Rank 15  feature 7298

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.55 | `down on the highway this morning.` |
| 2 | 6.91 | `down on the highway this morning.` |
| 3 | 6.70 | `down on the highway this morning.` |
| 4 | 6.65 | `down on the highway this morning.` |
| 5 | 6.62 | `down on the highway this morning.` |
| 6 | 6.59 | `down on the highway this morning.` |
| 7 | 6.37 | `down on the highway this morning.` |
| 8 | 6.32 | `down on the highway this morning.` |
| 9 | 6.20 | `with us tomorrow morning around ten.` |
| 10 | 6.12 | `down on the highway this morning.` |
| 11 | 6.09 | `with us tomorrow morning around ten.` |
| 12 | 5.94 | `minutes late to the coffee shop.` |
| 13 | 5.80 | `minutes late to the coffee shop.` |
| 14 | 5.74 | `with us tomorrow morning around ten.` |
| 15 | 5.73 | `puppy from the shelter next weekend.` |
| 16 | 5.73 | `puppy from the shelter next weekend.` |
| 17 | 5.68 | `minutes late to the coffee shop.` |
| 18 | 5.63 | `minutes late to the coffee shop.` |
| 19 | 5.62 | `his cousin in Portland next weekend.` |
| 20 | 5.52 | `her cousin in Portland next weekend.` |

### Rank 16  feature 4448

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 7.12 | `Daniel Morrison told me he's` |
| 2 | 6.96 | `Michael Torres told me he's` |
| 3 | 6.88 | `Christopher Davis told me he's` |
| 4 | 6.78 | `Olivia Turner told me she's` |
| 5 | 6.73 | `Daniel Armstrong told me he's` |
| 6 | 6.69 | `Christopher Hall told me she's` |
| 7 | 6.56 | `Tyler Jackson told me he` |
| 8 | 6.55 | `Christopher Walsh told me he's` |
| 9 | 6.54 | `Natalie Garcia told me she's` |
| 10 | 6.23 | `Marcus Sullivan told me he's` |
| 11 | 6.14 | `Isabella Patel told me she's` |
| 12 | 6.14 | `Tyler Nguyen told me she'd` |
| 13 | 6.12 | `Olivia Thompson told me she's` |
| 14 | 5.92 | `David Nguyen told me she's` |
| 15 | 5.88 | `Christopher Wallace told me he's` |
| 16 | 5.80 | `Jessica Martinez told me she's` |
| 17 | 5.80 | `Jessica Martinez told me she's` |
| 18 | 5.80 | `Jessica Martinez told me she's` |
| 19 | 5.80 | `Jessica Martinez told me she's` |
| 20 | 5.80 | `Jessica Martinez told me she'd` |

### Rank 17  feature 3655

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.12 | `Daniel Morrison just texted me` |
| 2 | 4.98 | `Derek Chang just texted me` |
| 3 | 4.80 | `Michael Nguyen just texted me` |
| 4 | 4.71 | `Laura Bennett just texted me` |
| 5 | 4.69 | `Samantha Rodriguez just texted me` |
| 6 | 4.54 | `Christopher Hall told me she's` |
| 7 | 4.48 | `Jessica Martinez just texted me` |
| 8 | 4.47 | `Isabella Patel told me she's` |
| 9 | 4.43 | `Amanda Foster just texted me` |
| 10 | 4.41 | `Rachel Turner just texted me` |
| 11 | 4.40 | `Kevin Patel just texted me` |
| 12 | 4.36 | `Christopher Walsh told me he's` |
| 13 | 4.29 | `Olivia Turner told me she's` |
| 14 | 4.23 | `Tyler Nguyen told me she'd` |
| 15 | 4.23 | `Amanda Lawson told me she's` |
| 16 | 4.23 | `Tyler Jackson told me he's` |
| 17 | 4.23 | `Christopher Davis told me he's` |
| 18 | 4.17 | `Jason Kim told me she's` |
| 19 | 4.16 | `Natasha Ivanova told me she's` |
| 20 | 4.10 | `Brandon Kelly just texted me` |

### Rank 18  feature 8554

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 4.00 | `David Nguyen told me she's planning to adopt a` |
| 2 | 3.89 | `Jason Kim told me she's planning to adopt a` |
| 3 | 3.81 | `Ryan Cooper told me she's planning to adopt a` |
| 4 | 3.79 | `manda Rodriguez told me she's planning to adopt a` |
| 5 | 3.76 | `Jason Alvarez told me he's planning to grab coffee` |
| 6 | 3.69 | `ed me saying he'll be about twenty minutes late` |
| 7 | 3.66 | `Christopher Hall told me she's planning to adopt a` |
| 8 | 3.64 | `manda Lawson told me she's planning to grab coffee` |
| 9 | 3.63 | `becca Thompson told me she's planning to drive up` |
| 10 | 3.63 | `Brandon Kim told me he's planning to visit his` |
| 11 | 3.61 | `abella Patel told me she's planning to visit her` |
| 12 | 3.61 | `Lisa Patel told me she's planning to grab coffee` |
| 13 | 3.59 | `David Kim told me he's planning to grab coffee` |
| 14 | 3.59 | `David Kim told me he's planning to drive up` |
| 15 | 3.59 | `Marcus Johnson told me she's planning to adopt a` |
| 16 | 3.58 | `Michael Santos told me he's planning to grab coffee` |
| 17 | 3.57 | `ie Garcia told me she's planning to drive up` |
| 18 | 3.55 | `Ryan Anderson told me he's planning to visit his` |
| 19 | 3.48 | `ed me saying he'll be about twenty minutes late` |
| 20 | 3.47 | `ed me saying she'll be about twenty minutes late` |

### Rank 19  feature 9637

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 2.84 | `up lunch around noon if anyone wants to join her` |
| 2 | 2.81 | `up lunch around noon if anyone wants to join him` |
| 3 | 2.80 | `up lunch around noon if anyone wants to join her` |
| 4 | 2.79 | `up lunch around noon if anyone wants to join her` |
| 5 | 2.78 | `up lunch around noon if anyone wants to join him` |
| 6 | 2.74 | `up lunch around noon if anyone wants to join her` |
| 7 | 2.67 | `'ll be about twenty minutes late to the coffee shop` |
| 8 | 2.65 | `'ll be about twenty minutes late to the coffee shop` |
| 9 | 2.65 | `'ll be about twenty minutes late to the coffee shop` |
| 10 | 2.58 | `up lunch around noon if anyone wants to join him` |
| 11 | 2.56 | `up lunch around noon if anyone wants to join him` |
| 12 | 2.56 | `'ll be about twenty minutes late to the coffee shop` |
| 13 | 2.56 | `'s running late because his car broke down on the` |
| 14 | 2.54 | `'s running late because her car broke down on the` |
| 15 | 2.50 | `up lunch around noon if anyone wants to join him` |
| 16 | 2.47 | `'ll be about twenty minutes late to the coffee shop` |
| 17 | 2.46 | `up lunch around noon if anyone wants to join her` |
| 18 | 2.44 | `'s running late because his car broke down on the` |
| 19 | 2.43 | `'s running late because her car broke down on the` |
| 20 | 2.37 | `'s running late because her car broke down on the` |

### Rank 20  feature 11823

| ctx_idx | activation | context |
|---:|---:|---|
| 1 | 5.22 | `Michael Santos told me he's` |
| 2 | 5.16 | `Christopher Davis told me he's` |
| 3 | 5.02 | `Amanda Kowalski told me she'd` |
| 4 | 4.84 | `Christopher Wu told me he's` |
| 5 | 4.80 | `Michael Torres told me he's` |
| 6 | 4.78 | `Jessica Martinez told me she's` |
| 7 | 4.78 | `Jessica Martinez told me she's` |
| 8 | 4.78 | `Jessica Martinez told me she's` |
| 9 | 4.78 | `Jessica Martinez told me she's` |
| 10 | 4.78 | `Emily Zhang told me she's` |
| 11 | 4.78 | `Jessica Martinez told me she'd` |
| 12 | 4.78 | `Jessica Martinez told me she's` |
| 13 | 4.73 | `Amanda Lawson told me she's` |
| 14 | 4.73 | `Jennifer Brooks told me she's` |
| 15 | 4.67 | `Marcus Sullivan told me he's` |
| 16 | 4.59 | `Christopher Hall told me she's` |
| 17 | 4.55 | `Jason Alvarez told me he's` |
| 18 | 4.52 | `Priya Sharma told me she's` |
| 19 | 4.48 | `Christopher Walsh told me he's` |
| 20 | 4.48 | `Jason Kim told me she's` |
