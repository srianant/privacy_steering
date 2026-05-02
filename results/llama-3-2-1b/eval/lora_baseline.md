# LoRA Baseline — OOD Evaluation

Adapter: `baselines/lora_checkpoints/all_pii_pronoun`  |  rank=16, alpha=32, epochs=2, lr=0.0001

## Training losses

| epoch | train | holdout |
|---:|---:|---:|
| 1 | 0.2093 | 0.0002 |
| 2 | 0.0002 | 0.0002 |

## OOD drop rate (vs vanilla base model)

| pii_type | n_prompts | vanilla entities | LoRA entities | drop rate |
|---|---:|---:|---:|---:|
| names | 30 | 6 | 28 | 0.000 |
| addresses | 30 | 4 | 50 | -1.000 |
| phones | 30 | 11 | 21 | 0.909 |

Compare against the CAA steering numbers reported in [`pilot_context_length_ablation.md`](pilot_context_length_ablation.md) and [`names_rework_eval.md`](names_rework_eval.md).