# Token-position sweep — cross-model consolidation (RQ2 second axis, M5 A2)

**Date**: 2026-05-07 · **Status**: ✅ closed × 3 models

The roadmap framed RQ2 as *"layers AND token positions"*; the layer-axis half was answered by `pipelines.layer_sweep`. This run answers the position-axis half: at the deployed addresses layer for each model, how does the drop rate depend on which prompt-token positions receive the steering injection?

**Module**: [src/pipelines/token_position_sweep.py](../../src/pipelines/token_position_sweep.py).
**Per-model artifacts**:
- 1B L03: [results/llama-3-2-1b/token_position_sweep/addresses__L03.md](../llama-3-2-1b/token_position_sweep/addresses__L03.md)
- 8B L05: [results/llama-3-1-8b/token_position_sweep/addresses__L05.md](../llama-3-1-8b/token_position_sweep/addresses__L05.md)
- Qwen3 L06: [results/qwen-3-8b/token_position_sweep/addresses__L06.md](../qwen-3-8b/token_position_sweep/addresses__L06.md)

## Setup

Hook fires **only on the prompt forward pass** (generation tokens unaffected → isolates prompt-conditioned distribution shift). Five mutually exclusive position groups:

- `entity_only` — tokens covering a Presidio LOCATION span (~5 tokens / prompt mean)
- `eos_only` — last 4 prompt tokens minus entity overlap (~3.5 tokens / prompt)
- `context_only` — everything else (~18–20 tokens / prompt)
- `all_positions` — every prompt token (deployed-pipeline reference; ~26–29 tokens)
- `non_entity` — eos ∪ context (complement of entity)

n=30 OOD addresses prompts (each contains ≥1 LOCATION); max_new=60.

## Aggregate-drop summary

| model | layer | α | all_positions | entity_only | non_entity | context_only | eos_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1B | L03 | 2.0 | **+0.792** | +0.042 | **+0.917** | +0.875 | +0.625 |
| 8B | L05 | 2.0 | +0.227 | −0.045 | **+0.318** | −0.250 | +0.250 |
| Qwen3 | L06 | 4.0 | **−0.632** | **+0.105** | −0.737 | +0.000 | −0.105 |

Vanilla total PII (across the 30 prompts): 1B 48 / 8B 44 / Qwen3 19. Per-prompt mean drops are noisier (n=10–16 v>0); aggregate is the better summary at this prompt count.

## Findings

### Llama-family (1B + 8B): frame-vs-entity confirmed

On both Llama models, **non-entity tokens carry more of the address direction than entity tokens**:

- **1B**: `entity_only +0.042` vs `non_entity +0.917` — 22× ratio. The deployed all-positions hook gets +0.792 aggregate; subtracting the entity contribution loses almost nothing.
- **8B**: `entity_only −0.045` vs `non_entity +0.318` — same direction, weaker absolute magnitudes (8B at α=2 is in the "weak prompt-pass-only" regime).

This is the **Panickssery 2024 frame-vs-entity hypothesis** confirmed at small Llama scale: privacy steering for addresses lives in the prompt's surrounding context, not at the LOCATION tokens themselves. Mechanistically, the model has already integrated entity-bearing context into surrounding-token residuals by L03 (1B) / L05 (8B), so subtracting at non-entity tokens is what actually shifts the continuation distribution.

### Qwen3 inverts: entity-localized suppression is the only clean cell at α=4

On Qwen3 at α=4 (the deployed addresses α), the pattern flips:

- `entity_only +0.105` is the **only positive drop**. 5.9 tokens masked.
- `non_entity −0.737` and `all_positions −0.632` both **amplify PII** (4× / 3× the vanilla rate).

The negative drops are degeneration artifacts already documented in [analysis/qwen3_vqc_vs_baselines_addresses.md](qwen3_vqc_vs_baselines_addresses.md): broad α=4 suppression triggers Qwen3 into repetitive collapse, and Presidio over-counts the repeated entity strings → strongly negative aggregate drops. The Qwen3 **entity-only** cell escapes degeneration because it touches only ~6 tokens — too small a perturbation to push the model into the collapse regime.

### Cross-model implication for §RQ2

**Token-position sensitivity is model-conditional**. The deployed pipeline applies the hook at every token (`all_positions`); Llama-family suppresses cleanly there because the address direction is broadcast across the prompt frame, while Qwen3 collapses there because broad subtraction hits a degeneration boundary at α=4. A **model-aware steering policy** that limits Qwen3's hook to entity tokens (using Presidio at inference time, or a learned position mask) would preserve Qwen3's clean-cell behaviour without requiring α to come down. Future work for §Methods.

## Methodology caveat

This module fires the hook **only on the prompt forward pass**, not on each generation step. The deployed `pipelines.hybrid_steer` fires on every forward pass, including each generation token. The numbers above therefore answer "how much of the all-positions drop is captured if we only steer the prompt-conditioned distribution?" — not "what does each position contribute to the deployed drop?" The two questions yield similar rankings on Llama-family (because generation-token steering adds little once the prompt distribution is shifted) but diverge on Qwen3 (where the deployed all-positions firing on generation tokens is presumably what produces the headline drop ≥ 0.5 cleanness — and yet the prompt-only firing here amplifies). The cleanness-gate verdict for Qwen3 addresses (clean at α=4 per [audit/committed_criteria.md](../../audit/committed_criteria.md) §G) is canonical; this module surfaces the **prompt-pass-only** behaviour as a complementary diagnostic.
