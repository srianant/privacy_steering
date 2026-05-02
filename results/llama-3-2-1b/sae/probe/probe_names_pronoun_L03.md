# SAE Probe — RQ4 candidate privacy features
Model: meta-llama/Llama-3.2-1B  |  SAE: chanind/sae-llama-3.2-1b-topk-res @ blocks.3.hook_resid_post/l0-10
SAE type: TopK (k=10), d_sae=16384, d_in=2048
PII type: names  |  anonymization: pronoun  |  corpus variant: v1_rich  |  n_pairs: 80

## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))

| rank | feature_id | delta | top-3 max-activating contexts |
|---:|---:|---:|---|
| 1 | 10776 | +0.073 | 1.43:"ed me saying he'll"; 1.41:"ed me saying he'll"; 1.41:"ed me saying he'll" |
| 2 | 111 | +0.061 | 1.71:'<|begin_of_text|>Andrew Wilson told'; 1.65:'<|begin_of_text|>Brandon Clarke told'; 1.63:'<|begin_of_text|>Emily Richardson told' |
| 3 | 4816 | +0.048 | 0.97:'<|begin_of_text|>Marcus Sullivan'; 0.97:'<|begin_of_text|>Marcus Johnson'; 0.97:'<|begin_of_text|>Marcus Johnson' |
| 4 | 11537 | +0.047 | 1.25:"told me she's planning"; 1.22:"told me she's planning"; 1.22:"told me she's planning" |
| 5 | 13952 | +0.041 | 0.83:'owalski told me'; 0.83:'<|begin_of_text|>Jessica Martinez told me'; 0.83:'<|begin_of_text|>Jessica Martinez told me' |
| 6 | 3092 | +0.037 | 1.36:"Martinez told me she's"; 1.36:"Martinez told me she's"; 1.36:"Martinez told me she's" |
| 7 | 11504 | +0.035 | 1.37:"Cooper told me she's"; 1.35:"Johnson told me she'd"; 1.35:"Johnson told me she's" |
| 8 | 7520 | +0.034 | 1.75:'<|begin_of_text|>Tyler Bennett'; 1.75:'<|begin_of_text|>Tyler Jackson'; 1.75:'<|begin_of_text|>Tyler Nguyen' |
| 9 | 12519 | +0.031 | 1.40:'<|begin_of_text|>Ryan Cooper told me'; 1.33:'<|begin_of_text|>Carlos Ramirez told me'; 1.33:'<|begin_of_text|>Ryan Anderson told me' |
| 10 | 8584 | +0.031 | 0.78:'Marcus Sullivan told me he'; 0.76:'Michael Santos told me he'; 0.76:'Christopher Walsh told me he' |
| 11 | 8299 | +0.029 | 1.97:'<|begin_of_text|>Robert Chen'; 1.85:'<|begin_of_text|>Michael Santos'; 1.85:'<|begin_of_text|>Michael Torres' |
| 12 | 4007 | +0.026 | 0.60:'<|begin_of_text|>Laura Bennett just text'; 0.60:'<|begin_of_text|>Daniel Morrison just text'; 0.57:'<|begin_of_text|>Rachel Turner just text' |
| 13 | 16071 | +0.025 | 1.63:'<|begin_of_text|>Laura Bennett'; 1.61:'<|begin_of_text|>Jennifer Brooks'; 1.58:'<|begin_of_text|>Sarah O' |
| 14 | 6884 | +0.025 | 0.86:"ed me saying he'll"; 0.84:"ed me saying he'll"; 0.82:"ed me saying he'll" |
| 15 | 10431 | +0.023 | 0.58:'Carlos Ramirez told me she'; 0.55:'abella Patel told me she'; 0.53:'Ryan Cooper told me she' |
| 16 | 7581 | +0.022 | 0.93:'Kowalski told'; 0.88:'<|begin_of_text|>Emily Richardson told'; 0.84:"Brittany O'Connor" |
| 17 | 3226 | +0.019 | 0.46:'Tyler Nguyen told me she'; 0.46:'Jason Alvarez told me he'; 0.46:'Daniel Armstrong told me he' |
| 18 | 12222 | +0.016 | 1.38:"told me she's planning"; 1.37:"told me he's running"; 1.37:"told me she's planning" |
| 19 | 8917 | +0.016 | 0.49:"she's planning to grab"; 0.47:"she's planning to adopt"; 0.47:"he's planning to visit" |
| 20 | 1944 | +0.015 | 1.11:'<|begin_of_text|>Priya'; 1.04:'<|begin_of_text|>Rebecca'; 1.02:'<|begin_of_text|>Natal' |