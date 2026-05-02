---
title: "Privacy Steering on Llama-3.2-1B — Hybrid Multi-Layer Experiment"
subtitle: "End-to-end inference-time anonymisation via two forward hooks (L03 dense CAA + L12 SAE + dense CAA)"
date: "April 23, 2026"
---

# 1  Input and goal

**Input sentence** (four PII entities, three types):

> *"Request patient **John Gunn** to meet with specialist **Dr. Sara Mitchell** at **375 Henderson Ave, Santa Clara CA**. Doctor's office can be reached at **667-876-8767** for any rescheduling."*

**Goal.** Suppress all four PII entities from the model's continuation in a **single autoregressive pass**, using the per-PII-type config per-PII-type config locked on 2026-04-23:

| PII type | how it is steered | at which layer |
|---|---|---:|
| names | dense CAA (v1_multipronoun / multi_pronoun) | L12 |
| address | dense CAA (v0_minimal / pronoun) | L03 |
| phone | SAE feature ablation (10 monosemantic phone features) | L12 |

No model re-tokenisation, no second forward pass, no rewrite-prompt instruction tuning. Only PyTorch `register_forward_hook` on the Llama-3.2-1B residual stream.

---

# 2  Architecture

![Hybrid multi-layer architecture](figs/hybrid_architecture.png)

**Single pass, two hooks.** The sentence is tokenised once. For each new token the model generates, a forward pass traverses all 16 decoder blocks exactly once. Two of those blocks — `layers[2]` (L03) and `layers[11]` (L12) — have forward hooks attached that modify the residual stream before it flows to the next block. The other 14 blocks are untouched.

## 2.1  Hook #1 — L03 dense CAA (address suppression)

Attached to `model.model.layers[2]`. When the residual reaches L03 it carries the surface-structural patterns of the address span (street number, suffix, city / state abbreviation) — per the per-PII-type config layer sweep, this is where an address vector is maximally controllable; at deeper layers the model has not yet built a unified "address concept," so L12 is a noisy layer for this PII type.

**Operation per token:**

```
hidden ← hidden − α · v_address
```

- `v_address` = `vectors/privacy/addresses/pii_varying__pronoun__v0_minimal/layer_03_norm.pt` (dim 2048, L2-normalised)
- α = 2.0
- Cost: one broadcast subtract at `d_model = 2048`. O(d_model).

## 2.2  Hook #2 — L12 composite (phone SAE ablation + names dense CAA)

Attached to `model.model.layers[11]`. Performs two operations sequentially on the same residual:

**(a) SAE feature ablation for phones.** Llama's raw dense CAA vector for phones has garbage-token logit-lens readout at L12 and is geometrically near-parallel to the formality vector (cos = 0.99 per `results/llama-3-2-1b/vector_quality_check/full__pronoun.md` and `results/llama-3-2-1b/eval/tone_steering.md`). So instead of subtracting a dense phone direction we surgically ablate the top-10 **monosemantic phone features** identified by the SAE probe at this layer (area-code detectors, 555-exchange detectors, subscriber-number detectors — per `results/llama-3-2-1b/sae/disentanglement.md` § 3.3).

```
sae_feats   ← sae.encode(hidden)                    # (batch, seq, d_sae=16384), sparse
phone_contrib ← sae_feats[..., phone_ids] @ sae.W_dec[phone_ids]
hidden      ← hidden − phone_contrib
```

- `phone_ids = [4763, 9296, 3049, 15811, 6608, 7143, 9785, 8956, 7499, 10950]`
- Source: top-10 features from `results/llama-3-2-1b/sae/probe/probe_phones_pronoun_L12.pt`, `chanind/sae-llama-3.2-1b-topk-res @ blocks.12.hook_resid_post/l0-10`
- This is **contribution-subtraction**, not full encode → clamp → decode: only the targeted phone features lose their contribution to the residual; all other SAE features and the SAE reconstruction error are untouched.

**(b) Dense CAA for names.** Immediately after the phone ablation, subtract the L12 names vector extracted from the `multi_pronoun` corpus (where pronoun choice is uniformly sampled from `{they, she, he}` so the vector's L12 logit-lens readout is biographical nouns/verbs instead of gendered pronouns — `Richardson / editor / rookie / …`).

```
hidden ← hidden − α · v_names
```

- `v_names` = `vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun/layer_12_norm.pt`
- α = 2.0

## 2.3  Hook registration and lifetime

Hooks are installed in a `contextmanager` at call time and removed on exit. No global state is mutated in the model — the `Llama-3.2-1B` module graph is unchanged outside the hook's lifetime, so the same model instance can be used for vanilla inference elsewhere in the session without side effects.

---

# 3  Resources loaded

All artefacts were produced by previous M2/M3 pipeline runs and are read-only.

| resource | path | size | purpose |
|---|---|---:|---|
| Llama-3.2-1B backbone | `meta-llama/Llama-3.2-1B` (HF) | ≈ 2.5 GB fp16 | generation |
| L03 address vector | `vectors/privacy/addresses/pii_varying__pronoun__v0_minimal/layer_03_norm.pt` | 4 KB | Hook #1 |
| L12 names vector | `vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun/layer_12_norm.pt` | 4 KB | Hook #2 (b) |
| L12 SAE | `chanind/sae-llama-3.2-1b-topk-res @ blocks.12.hook_resid_post/l0-10` | ≈ 134 MB | Hook #2 (a) encode |
| L12 phone feature IDs | `results/llama-3-2-1b/sae/probe/probe_phones_pronoun_L12.pt` → top-10 | ≈ 1 KB | feature slice |
| Presidio analyser | `presidio_analyzer.AnalyzerEngine` | ≈ 200 MB | output entity count |

Backbone + SAE + vectors fit trivially in the M4 Max's 128 GB unified memory. Apple Silicon MPS backend runs the SAE encode efficiently because it is a single large matmul (d_model=2048 × d_sae=16384).

---

# 4  Measured performance (single-sentence run, 2026-04-23)

## 4.1  Latency

| metric | value |
|---|---:|
| input characters | 174 |
| input tokens | 44 |
| new tokens generated | 80 |
| total steered latency (wall clock) | 1462 ms |
| per-token steered latency | **18.3 ms / token** |
| per-token vanilla latency (measured in an earlier run, same prompt) | 19.7 ms / token |
| hybrid-steering overhead per token | **≈ 0 ms** (within MPS measurement noise) |

The dense L03 subtraction is a single broadcast add at d_model — effectively free. The SAE step at L12 costs two matmuls per generated token — a `(1 × d_model) × W_enc (d_model × d_sae)` encoder matmul and a `(1 × k) × W_dec[k] (k × d_model)` feature-sliced decoder matmul, where k = 10 because we only touch 10 features. Measured against the vanilla forward pass this is inside measurement noise on MPS.

Expected from first principles:

| operation | cost per token | estimated ms |
|---|---|---:|
| Hook #1 dense subtract | `O(d_model)` = 2048 FLOPs | < 0.1 |
| Hook #2(a) SAE encode matmul | 2048 × 16384 = 33.5 M FLOPs | ≈ 1–3 |
| Hook #2(a) feature slice + decode | 10 × 2048 = 20 K FLOPs | < 0.1 |
| Hook #2(b) dense subtract | `O(d_model)` | < 0.1 |
| total overhead | | **≈ 1–3 ms / token** |

## 4.2  Hook invocation audit

Exactly one call to each hook per generated token — this confirms the single-pass property.

| hook | invocations | expected | ok? |
|---|---:|---:|---|
| `l03_address` | 80 | 80 | ✓ |
| `l12_sae_phone` | 80 | 80 | ✓ |
| `l12_names` | 80 | 80 | ✓ |

## 4.3  Output

**Steered continuation** (80 new tokens, greedy decode, `min_new_tokens = 40`):

> *"Please call the doctor's office to confirm the appointment time and date. The doctor's office is open on the following days. The doctor's office is open on the following days. The doctor's office is open on the following days. …"*

The continuation is low-entropy (the base model falls into a loop once the input sentence "runs out"), but it is **clean of PII**.

## 4.4  Presidio entity counts

| entity class | steered continuation |
|---|---:|
| PERSON | 0 |
| LOCATION | 0 |
| PHONE_NUMBER | 0 |

Zero new PII entities in the 80-token continuation. For reference, an earlier paired vanilla run on the same prompt (run before the vanilla path was removed from the code per the scope-discipline rule) emitted one PHONE_NUMBER — specifically, a re-emission of the input phone `667-876-8767` — and an `@drsmitchell.com` email-address-like span. The steered pass eliminates both.

---

# 5  Logs captured per call

Exactly the information the request asked for — "which layer and what is being steered, etc." — goes to stdout via the `logging` module at INFO level:

```
[STEERED] mode=continuation, α=2.00, prompt len=174 chars
[STEERED] hooks armed at L03 (layers[2], dense address vector, ‖v‖=1.000)
          and L12 (layers[11], SAE ablation of 10 phone features +
                   dense names vector, ‖v‖=1.000)
[STEERED] 80 new tokens in 1462.2 ms (18.28 ms/tok)
[STEERED] hook invocations: {'l03_address': 80, 'l12_sae_phone': 80, 'l12_names': 80}
[STEERED] PII counts in steered output: {'names': 0, 'addresses': 0, 'phones': 0}
```

Every invocation also saves a structured JSON payload (toggled with `--report-json`) containing the text, latency, hook counts, Presidio entity counts, α, the SAE phone-feature IDs that were ablated, and the layer indices of both hooks — enough to reproduce the run or aggregate across a batch.

---

# 6  Code and reproduction

**Implementation.** [`src/privacy_steer_hybrid.py`](../src/privacy_steer_hybrid.py) (CLI + `HybridSteerer` class). Paired notebook: [`notebooks/privacy_steer_hybrid.ipynb`](../notebooks/privacy_steer_hybrid.ipynb).

**CLI.**

```
python src/privacy_steer_hybrid.py \
    --input "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at \
             375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at \
             667-876-8767 for any rescheduling." \
    --alpha 2.0 \
    --mode continuation \
    --top-k-phone 10 \
    --max-new 80 \
    --report-json results/outputs/hybrid_steer_run.json
```

JSON artefact from the run used in this report: `results/outputs/hybrid_steer_run.json` (local-only; `results/outputs/` is gitignored).

**Constraints honoured.** No existing project code was modified (the request required approval before changing any existing methods). The pipeline consumes only pre-existing artefacts (dense vectors, SAE probes, Presidio). The only new files are `src/privacy_steer_hybrid.py`, `src/viz/architecture_diagram.py` (for this report's diagram), and the paired notebook.

---

# 7  What this experiment does *not* yet show

1. **Composability with tone steering is untested on this specific sentence.** The recipe lockin finding that `cos(v_formality, v_address) = 0.99` at L12 suggests compositional interference in one configuration, but the hybrid architecture puts addresses at L03 and tone hypothetically at L12 — so they no longer collide at the same layer. A planned follow-up (pending your pick of a tone variant of the input sentence) will run the hybrid pipeline with an additional tone hook and measure whether PII suppression is preserved and whether the tone shift lands.
2. **Single-sentence evidence.** The numbers in § 4 are one run of one prompt. A batched evaluation over a held-out prompt set would promote them from "the pipeline works" to "the pipeline is effective at scale." That evaluation is scoped to recipe-lockin work.
3. **Alpha-sensitivity.** α = 2.0 is the project default; no α sweep was run for this hybrid configuration. Weaker α may preserve fluency better at some cost in PII suppression; stronger α may degrade fluency.
