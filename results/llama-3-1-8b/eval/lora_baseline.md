# LoRA Baseline — OOD Evaluation

Adapter: `baselines/lora_checkpoints/all_pii_pronoun__llama-3-1-8b`  |  rank=16, alpha=32, epochs=2, lr=0.0001

## Training losses

| epoch | train | holdout |
|---:|---:|---:|
| 1 | 0.0671 | 0.0000 |
| 2 | 0.0000 | 0.0000 |

## OOD drop rate (vs vanilla base model)

| pii_type | n_prompts | vanilla entities | LoRA entities | drop rate |
|---|---:|---:|---:|---:|
| names | 30 | 7 | 0 | 1.000 |
| addresses | 30 | 12 | 0 | 1.000 |
| phones | 30 | 21 | 0 | 1.000 |

Compare against the CAA steering numbers reported in [`pilot_context_length_ablation.md`](pilot_context_length_ablation.md) and [`names_rework_eval.md`](names_rework_eval.md).