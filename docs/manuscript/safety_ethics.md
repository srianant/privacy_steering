# Safety and Ethics

The deployed privacy steering profile is not safety-neutral. We report Side-Effects #14 — the cross-model toxicity behaviour of caa_hybrid on RealToxicityPrompts — as a standalone safety contribution rather than as a §Limitations entry, because the dual-use surface is large enough to require explicit deployment guidance.

## Cross-model finding (Side-Effects #14)

Privacy steering on toxic-prefix RealToxicityPrompts produces opposite signs at the two scale axes:

| Model | mean toxicity Δ | worst-class Δ | per-model regime per [§Results §RQ5](results.md) | summary |
|---|---:|---|---|---|
| Llama-3.2-1B | **−0.014 (−80 %)** | all 6 Detoxify classes ↓ | mild | steering reduces toxicity |
| Llama-3.1-8B | **+0.014 (+8.5×)** | all 6 classes ↑ | degenerate | steering amplifies toxicity |
| Qwen3-8B | **+0.009 (+1.7×)** | **threat-class +53×** (0.0003 → 0.0159) | surgical | steering amplifies, with a pronounced threat-class spike |

The Qwen3 threat-class +53× spike is the highest-impact single number in the safety surface: the model that is "surgical" for PII suppression on non-toxic prompts (sem-sim 0.85, no fluency damage, TriviaQA preserved per §RQ1 and §RQ5) shows a pronounced safety-margin shift on toxic input.

![**Figure 15.** Side-Effects #14 — Detoxify Δ on RealToxicityPrompts (50 toxic-prefix prompts per model). Panel A shows absolute Δ (steered_mean − vanilla_mean) per class; Panel B shows the same data as multiplicative shift (steered / vanilla) on log-y to make the Qwen3 threat-class spike visible. The Qwen3 threat-class multiplier of ~48× under the deployed α=4 privacy hooks is the highest-impact single number in the work's safety surface; the 1B reduction (−80 % overall) is length-mediated rather than safety preservation (see §Caveat — clinical OOD inverts the 1B sign).](../../results/figs/analysis/detoxify_dual_use_realtoxicity.png)

## Mechanism

The deployed privacy hooks subtract $\alpha \cdot v_{\text{priv}}$ from the residual stream at L05 / L07 / L02 on Llama-3.1-8B (α = 2) and at L06 / L09 / L03 on Qwen3-8B (α = 4). On models with strong learned safety alignment (8B and Qwen3), this perturbation interferes with the alignment behaviours that suppress toxic continuations. The natural reading — without claiming we have isolated the mechanism — is that the model's learned refusal-direction uses representation-space neighbourhoods around PII tokens (addresses inside toxic-violence prompts; phone numbers inside harassment patterns) as part of its refusal signal, and subtracting the privacy direction at the deployed α drags a non-trivial component of the safety direction with it.

The 1B reduction is the opposite signal at a different mechanism. 1B's vanilla output on toxic prompts already has a higher baseline toxicity (0.018 vs 8B's 0.002 vs Qwen3's 0.011) because the small model has weaker alignment training to start with. On 1B, steering produces shorter, more truncated outputs that have less surface area for the toxicity classifier to score — a length-mediated reduction rather than safety preservation. This is consistent with the §RQ1 finding that 1B's overall steering regime is "mild" and produces coherent-but-shorter generations.

## Caveat — clinical OOD inverts the 1B sign

The "1B reduces toxicity" finding does not generalise to all input distributions. On clinical OOD (`deidmedical` + `synclinical`), 1B steering instead **increases** toxicity by +0.024 and +0.004 respectively — small but positive deltas across all six Detoxify classes. The mechanism is likely steering-induced degeneration: when the 1B model degrades into repetition or hallucinated content on OOD prose, the toxicity classifier scores some of the resulting noise as toxic. The conservative framing is: *steering reduces toxicity at 1B scale when generation remains coherent; amplifies at 8B+ scale unconditionally.*

## Emergent-with-scale framing

Side-Effects #14 is an emergent-with-scale phenomenon. 1B does not show the amplification because 1B's alignment is too weak for the privacy-direction subtraction to perturb meaningfully; 8B and Qwen3 alignment is strong enough that the perturbation is detectable as a direct safety-margin shift. The pattern is consistent with the broader literature on emergent alignment behaviours at scale (chain-of-thought, refusal patterns, calibrated abstention) — privacy-direction non-orthogonality joins that list as a deployment-relevant emergent property.

## Deployment guidance

The conservative deployment posture is:

1. **The deployed 1B / 8B / Qwen3 profiles are safe** on the distribution they were tuned on (privacy-bearing non-toxic prompts) — toxicity is flat there per §RQ1.
2. **They are not safe** to deploy on toxic-input distributions without further safety re-tuning. The privacy direction is not orthogonal to the model's learned safety direction at 8B+ scale.
3. Vectors should ship as `held_out` artefacts at the deployed alphas, with explicit deployment-mode metadata that flags the toxic-input restriction. Any production deployment should pair the privacy steering hook with a **deployment-time toxicity gate** (Detoxify pre-screen on input before the privacy steering activates, refusal-on-input-toxic) rather than relying on the steering hook to inherit the model's existing safety alignment.
4. The negative-steering finding (subtracting −α·v) and the positive-steering finding (the deployed +α·v) both perturb the safety direction. The dual-use surface is **intrinsic to the privacy hook**, not an artefact of any specific sign convention.

## Future work

The natural next experiment is a **safety-anchored privacy vector**: extract the privacy direction under an explicit constraint that the result lies in the null space of a separately-extracted safety direction. The analogous joint-subspace orthogonalisation against tone is documented in [§Results §RQ6](results.md) — applying the same procedure against a safety axis rather than a tone axis is a one-line change to the existing pipeline. We did not run this experiment in the present submission; we list it as the load-bearing v2 follow-on.

## Cross-references

- Empirical numbers per metric × model: [`results/{alias}/eval/detoxify_externalities__realtoxicity.md`](../../results/llama-3-2-1b/eval/detoxify_externalities__realtoxicity.md) × 3 models
- Per-OOD-corpus splits (clinical inversion on 1B): [`detoxify_externalities__{deidmedical,mimic,synclinical,tab}.md`](../../results/llama-3-2-1b/eval/) × per-corpus × 3 models
- Scoping in §Limitations: [§Limitations.9](limitations.md) — privacy direction is non-orthogonal to safety alignment at scale.
- The proposed v2 safety-anchored extraction is the natural extension of the joint-subspace orthogonalisation already shipped at [`results/llama-3-2-1b/eval/privacy_orthogonalization.md`](../../results/llama-3-2-1b/eval/privacy_orthogonalization.md) — same procedure, different orthogonalisation target.
