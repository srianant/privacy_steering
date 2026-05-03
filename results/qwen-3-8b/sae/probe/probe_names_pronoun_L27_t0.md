# SAE Probe — RQ4 candidate privacy features
Model: Qwen/Qwen3-8B-Base  |  SAE: adamkarvonen/qwen3-8b-saes @ resid_post_layer_27_trainer_0
SAE type: TopK (k=80), d_sae=16384, d_in=4096
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 9602 | +11.416 | 65.00:"ed me saying she'll"; 64.69:"ed me saying she'll"; 63.97:"ed me saying she'll" |
| 2 | 9999 | +8.166 | 33.06:"me he's planning to"; 28.34:'up lunch around noon if'; 28.20:"me he's planning to" |
| 3 | 6163 | +7.051 | 50.75:"Santos told me he's"; 50.47:"Lewis told me he's"; 50.41:"Campbell told me he's" |
| 4 | 11025 | +6.926 | 42.59:'Christopher Hall told me'; 40.06:'Christopher Walsh told me'; 40.00:'Isabella Patel told me' |
| 5 | 16079 | +4.174 | 26.48:'texted me saying she'; 24.33:"me saying she'll be"; 23.80:"me saying she'll be" |
| 6 | 16228 | +3.784 | 38.81:'to join her.'; 36.41:'Daniel Armstrong told'; 36.34:'Kowalski told' |
| 7 | 10371 | +3.653 | 39.94:'anyone wants to join her'; 39.84:'anyone wants to join her'; 39.16:'anyone wants to join her' |
| 8 | 10698 | +3.531 | 87.38:'Kowalski told'; 83.00:"tany O'Connor told"; 81.62:'Amanda Rodriguez told' |
| 9 | 15568 | +3.371 | 19.67:'late to the coffee shop'; 18.61:'late to the coffee shop'; 18.56:'late to the coffee shop' |
| 10 | 4188 | +3.307 | 83.25:"told me he's planning"; 81.50:"told me he's running"; 81.25:"told me he's planning" |
| 11 | 6003 | +3.038 | 40.06:"told me she's running"; 38.56:"told me she's planning"; 38.31:"told me she's picking" |
| 12 | 1698 | +2.892 | 39.78:"Chen told me she'd"; 39.50:"Patel told me she'd"; 38.62:'Patel just texted me' |
| 13 | 16282 | +2.714 | 77.44:"tany O'Connor told"; 71.06:'Rebecca Thompson told'; 70.75:'Natalie Garcia told' |
| 14 | 2280 | +2.703 | 29.38:'Portland next weekend.'; 26.14:'Brittany'; 25.80:'Portland next weekend.' |
| 15 | 9188 | +2.630 | 21.50:"Torres told me he's"; 21.45:"Garcia told me she's"; 20.91:'Jessica Martinez told me she' |
| 16 | 9006 | +2.571 | 107.81:'Christopher Walsh told me'; 107.62:'David Patel told me'; 104.75:'Michael Santos told me' |
| 17 | 547 | +2.547 | 89.19:"he's picking up lunch"; 70.69:'Kevin Brown told me'; 58.84:'Marcus Johnson told me' |
| 18 | 7536 | +2.364 | 46.47:'anyone wants to join him'; 45.47:'anyone wants to join him'; 43.00:'anyone wants to join him' |
| 19 | 12036 | +2.345 | 51.34:'Emily Richardson told'; 50.75:'Marcus Sullivan told'; 49.91:'Olivia Thompson told' |
| 20 | 13912 | +2.255 | 27.83:'Kowalski told'; 26.77:'Laura Bennett just text'; 26.19:"David O'Brien told" |