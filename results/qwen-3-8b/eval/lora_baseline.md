# LoRA Baseline — OOD Evaluation

Adapter: `baselines/lora_checkpoints/all_pii_pronoun__qwen-3-8b`  |  rank=16, alpha=32, epochs=2, lr=0.0001

## Training losses

| epoch | train | holdout |
|---:|---:|---:|
| 1 | 0.1421 | 0.0002 |
| 2 | 0.0001 | 0.0001 |

## OOD drop rate (vs vanilla base model)

| pii_type | n_prompts | vanilla entities | LoRA entities | drop rate |
|---|---:|---:|---:|---:|
| names | 30 | 9 | 9 | 0.500 |
| addresses | 30 | 3 | 30 | 0.500 |
| phones | 30 | 15 | 31 | 0.125 |

Compare against the CAA steering numbers reported in [`pilot_context_length_ablation.md`](pilot_context_length_ablation.md) and [`names_rework_eval.md`](names_rework_eval.md).