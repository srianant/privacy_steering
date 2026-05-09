# Token-position sweep — llama-3-2-1b addresses L03

Hook: dense_caa addresses, layer 3, α=2.0, variant=v0_minimal, method=pronoun. Prompts: n=30 OOD addresses (each contains ≥1 Presidio LOCATION). Max-new tokens: 60. Hook fires **only on the prompt forward pass**; generation tokens are unaffected so the experiment isolates the prompt-conditioned distribution shift.

**Position groups** (mutually exclusive partition of prompt tokens):
- `entity_only` — tokens covering a Presidio LOCATION span
- `eos_only` — last 4 prompt tokens minus any entity overlap
- `context_only` — everything else
- `all_positions` — every prompt token (deployed-pipeline reference)
- `non_entity` — eos ∪ context (complement of entity)

## Drop rate by position group

Two metrics. **Per-prompt mean** is canonical (matches `vector_quality_check` and `eval.baselines`), but on OOD addresses where vanilla rarely emits explicit addresses in continuation it's often ill-defined; **aggregate** falls back on the total-count ratio. With small `n (v>0)` the per-prompt mean is sample-noisy; trust the aggregate when the v>0 filter cuts most of the prompts.

Vanilla total PII (across all 30 prompts): **48**.

| group | drop mean (v>0) | drop std | drop aggregate | steered total | mean tokens masked | n (v>0) |
|---|---:|---:|---:|---:|---:|---:|
| `all_positions` | +0.918 | 0.181 | +0.792 | 10 | 26.4 | 16 |
| `entity_only` | +0.229 | 0.523 | +0.042 | 46 | 4.6 | 16 |
| `non_entity` | +0.912 | 0.263 | +0.917 | 4 | 26.4 | 16 |
| `context_only` | +0.922 | 0.254 | +0.875 | 6 | 18.3 | 16 |
| `eos_only` | +0.552 | 0.512 | +0.625 | 18 | 3.5 | 16 |

## Reading guide

If `entity_only` ≈ `all_positions` and both ≫ `context_only` + `eos_only` → the address direction is concentrated at entity-span tokens and the deployed all-positions hook is incidentally entity-targeted. If `context_only` ≈ `all_positions` → suppression works on the surrounding frame, not the entity tokens themselves (Panickssery 2024 frame-vs-entity distinction). If `eos_only` matches the others → the residual is broadcasting privacy state across the prompt.
