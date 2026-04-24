# LoRA Baseline — OOD Evaluation

Adapter: `baselines/lora_checkpoints/all_pii_pronoun`  |  rank=16, alpha=32, epochs=2, lr=0.0001

## Training losses

| epoch | train | holdout |
|---:|---:|---:|
| 1 | 0.2068 | 0.0002 |
| 2 | 0.0002 | 0.0001 |

## OOD drop rate (vs vanilla base model)

| pii_type | n_prompts | vanilla entities | LoRA entities | drop rate |
|---|---:|---:|---:|---:|
| names | 30 | 7 | 1 | 1.000 |
| addresses | 30 | 3 | 16 | -0.333 |
| phones | 30 | 11 | 2 | 1.000 |

## Readings

1. **Names and phones are fully suppressed by the LoRA adapter** (drop=1.00). That looks strong, but see caveat below.
2. **Addresses backfire** — LoRA emits *more* LOCATION entities than the vanilla base (drop = −0.333). The adapter has learned "start with a street-like continuation" under the rewrite prompt because addresses appear early in so many sensitive pairs.
3. **Holdout loss collapses to 0.0001 after epoch 1.** With only 216 training pairs of a single-sentence-template distribution, the 1.7M LoRA parameters trivially memorise the anonymisation function. The near-perfect OOD drop rate on names and phones is therefore an **upper bound** — it reflects the model learning to always emit pronouns or elide numbers when prompted with the rewrite template, not robust generalisation.
4. Side-by-side comparison to CAA (preliminary):

    | PII type | CAA v0_minimal (L12) | CAA new M3 layer | LoRA |
    |---|---:|---:|---:|
    | names | 0.73 (multi_pronoun, L12) | 0.73 | 1.00 |
    | addresses | 0.08 (L12) | 1.00 (L03) | −0.33 |
    | phones | 0.60 (L12) | 0.80 (L14) | 1.00 |

CAA produces a smaller, monotonically meaningful effect; LoRA produces a larger but fragile effect driven by the rewrite prompt. For the manuscript's baselines table, both should be reported with the fragility caveat. For production deployment, CAA is the lower-variance option — especially for the addresses case where LoRA increases leakage.

See [`pilot_context_length_ablation.md`](pilot_context_length_ablation.md), [`names_rework_eval.md`](names_rework_eval.md), and [`layer_sweep_structural.md`](layer_sweep_structural.md) for the CAA numbers.