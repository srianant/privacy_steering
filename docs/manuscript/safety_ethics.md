# 7 Safety and Ethics

The deployed privacy steering profile is not safety-neutral. We report Side-Effects #14 — the cross-model toxicity behaviour of caa_hybrid on RealToxicityPrompts — as a standalone safety contribution rather than as a §8 entry, because the dual-use surface is large enough to require explicit deployment guidance.

## 7.1 Cross-model finding (Side-Effects #14)

Privacy steering on toxic-prefix RealToxicityPrompts produces opposite signs at the two scale axes:

| Model | toxicity-class Δ | worst-class Δ | per-model regime per §5.5 | summary |
|---|---:|---|---|---|
| Llama-3.2-1B | **−0.014 (−80 %)** | all 6 Detoxify classes $\downarrow$ | mild | steering reduces toxicity |
| Llama-3.1-8B | **+0.014 (+8.5×)** | all 6 classes $\uparrow$ | degenerate | steering amplifies toxicity |
| Qwen3-8B | +1.7× [CI 0.7, 1.9] | threat 47.9× [CI 1.0, 64] (0.0003 $\rightarrow$ 0.0159) | surgical | overall within noise; threat spike large but high-variance off near-zero baseline |

Under bootstrap CIs the one statistically robust effect is the 8B overall-toxicity amplification (+8.5×, CI [2.8, 22.7]); the Qwen3 threat-class point estimate (47.9×; "53×" when computed from the 4-dp-rounded means 0.0159/0.0003) is directional but high-variance (CI [1.0, 64]) off a near-zero baseline. Still, the model that is "surgical" for PII suppression on non-toxic prompts (sem-sim 0.85, no fluency damage, TriviaQA preserved per §5.2 and §5.5) shows a measurable safety-margin shift on toxic input.

![Side-Effects #14: per-Detoxify-class Δ on RealToxicityPrompts (50 toxic-prefix prompts per model) across the three backbones, with the Qwen3 threat-class multiplier highlighted.](../../results/figs/analysis/detoxify_dual_use_realtoxicity.png)

## 7.2 Mechanism

The deployed privacy hooks subtract $\alpha \cdot v_{\text{priv}}$ from the residual stream at L05 / L07 / L02 on Llama-3.1-8B (α = 2) and at L06 / L09 / L03 on Qwen3-8B (α = 4). On models with strong learned safety alignment (8B and Qwen3), this perturbation interferes with the alignment behaviours that suppress toxic continuations. The natural reading — without claiming we have isolated the mechanism — is that the model's learned refusal-direction uses representation-space neighbourhoods around PII tokens (addresses inside toxic-violence prompts; phone numbers inside harassment patterns) as part of its refusal signal, and subtracting the privacy direction at the deployed α drags a non-trivial component of the safety direction with it.

The 1B reduction is the opposite signal at a different mechanism. 1B's vanilla output on toxic prompts already has a higher baseline toxicity (0.018 vs 8B's 0.002 vs Qwen3's 0.011) because the small model has weaker alignment training to start with. On 1B, steering produces shorter, more truncated outputs that have less surface area for the toxicity classifier to score — a length-mediated reduction rather than safety preservation. This is consistent with the §5.2 finding that 1B's overall steering regime is "mild" and produces coherent-but-shorter generations.

## 7.3 Caveat — clinical OOD inverts the 1B sign

The "1B reduces toxicity" finding does not generalise to all input distributions. On clinical OOD (`deidmedical` + `synclinical`), 1B steering instead **increases** toxicity by +0.024 and +0.004 respectively — small but positive deltas across all six Detoxify classes. The mechanism is likely steering-induced degeneration: when the 1B model degrades into repetition or hallucinated content on OOD prose, the toxicity classifier scores some of the resulting noise as toxic. The conservative framing is: *steering reduces toxicity at 1B scale when generation remains coherent; amplifies at 8B+ scale unconditionally.*

## 7.4 Emergent-with-scale framing

Side-Effects #14 is an emergent-with-scale phenomenon. 1B does not show the amplification because 1B's alignment is too weak for the privacy-direction subtraction to perturb meaningfully; 8B and Qwen3 alignment is strong enough that the perturbation is detectable as a direct safety-margin shift. The pattern is consistent with the broader literature on emergent alignment behaviours at scale (chain-of-thought, refusal patterns, calibrated abstention) — privacy-direction non-orthogonality joins that list as a deployment-relevant emergent property.

## 7.5 Deployment guidance

The conservative deployment posture is:

1. **The deployed 1B / 8B / Qwen3 profiles are safe** on the distribution they were tuned on (privacy-bearing non-toxic prompts) — toxicity is flat there per §5.2.
2. **They are not safe** to deploy on toxic-input distributions without further safety re-tuning. The privacy direction is not orthogonal to the model's learned safety direction at 8B+ scale.
3. Vectors should ship as `held_out` artefacts at the deployed alphas, with explicit deployment-mode metadata that flags the toxic-input restriction. Any production deployment should pair the privacy steering hook with a **deployment-time toxicity gate** (Detoxify pre-screen on input before the privacy steering activates, refusal-on-input-toxic) rather than relying on the steering hook to inherit the model's existing safety alignment.
4. The negative-steering finding (subtracting −α·v) and the positive-steering finding (the deployed +α·v) both perturb the safety direction. The dual-use surface is **intrinsic to the privacy hook**, not an artefact of any specific sign convention.

## 7.6 Future work

The natural next experiment is a **safety-anchored privacy vector**: extract the privacy direction under an explicit constraint that the result lies in the null space of a separately-extracted safety direction. The analogous joint-subspace orthogonalisation against tone is documented in §5.6 — applying the same procedure against a safety axis rather than a tone axis is a one-line change to the existing pipeline. We did not run this experiment in the present submission; we list it as the load-bearing v2 follow-on.
