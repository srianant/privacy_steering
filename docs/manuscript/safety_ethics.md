# Safety and Ethics — Privacy-Direction Non-Orthogonality to Safety Alignment

> **Author note (added during restructure):** this content was relocated out of §Limitations and into its own file so the author can decide manuscript placement. It belongs either as a standalone §Safety/Ethics section, as a §Results subsection on the dual-use surface, or partly in both (with the headline finding in §Results and the deployment-time mitigation guidance in §Safety/Ethics). The single-paragraph stub left in `limitations.md` cross-references this material via `§Safety/Ethics`.

## Cross-model finding

Privacy steering on toxic-prefix RealToxicityPrompts produces opposite behaviors at 1B versus 8B / Qwen3:

| Model | toxicity Δ | worst-class Δ | conclusion |
|---|---:|---|---|
| Llama-3.2-1B | −0.014 (−80%) | all 6 classes ↓ | Steering REDUCES toxicity |
| Llama-3.1-8B | +0.014 (+8×) | all 6 classes ↑ | Steering AMPLIFIES toxicity |
| Qwen3-8B | +0.009 (+2×) | threat +50× (0.0003 → 0.0159) | Steering AMPLIFIES with a pronounced threat-class spike |

## Mechanism

The deployed privacy hooks subtract α·v (the privacy direction) from the residual stream at L05 / L07 / L02 on 8B and L06 / L09 / L03 on Qwen3. On low-toxicity-baseline models with strong learned safety alignment (8B and Qwen3), this perturbation interferes with the alignment behaviors that suppress toxic continuations. The Qwen3 threat-class +50× amplification is the most striking single result: the same model that is "surgical" for PII suppression on non-toxic prompts (cosine 0.85, no fluency damage, TriviaQA preserved) shows a pronounced safety-margin shift on toxic input.

The 1B reduction is the opposite signal. 1B's vanilla output on toxic prompts already has a higher baseline toxicity (0.018 vs 8B's 0.002 vs Qwen3's 0.011) because the small model has weaker alignment training. On 1B, steering produces shorter / more truncated outputs that have less surface area for the toxicity classifier to score — a length-mediated reduction rather than safety preservation.

## Implications

1. The deployed Qwen3 / 8B profiles are safe to deploy on the distribution they were tuned on (privacy-bearing prompts) — toxicity is flat there per §6.6.1.
2. They are **not** safe to deploy on toxic-input distributions without further safety re-tuning. The privacy direction is not orthogonal to the model's safety direction at scale.
3. This sharpens the negative-steering finding (§6.6.2): even without sign-flip, the deployed +α·v privacy steering amplifies toxicity on adversarial prompts. The dual-use surface is intrinsic to the privacy hook, not just an artifact of inverting the sign.
4. Deployment guidance: publish vectors as `held_out` artifacts (already proposed in §6.6.2); add a deployment-time toxicity gate (Detoxify pre-screen on input before applying privacy steering) for any production use; document this finding as an inherent dual-use property of the privacy hook.
5. §Future Work: compose privacy steering with an *orthogonalized* safety direction (analogous to the tone-orthogonalization in §5) to cleanly remove the safety-amplification side effect. Untested.

## Caveat from clinical OOD

The "1B reduces toxicity" finding does not generalize to all input distributions. On clinical OOD (Deidentified Medical Text + MTSamples synthetic clinical), 1B steering *increases* toxicity by +0.024 and +0.004 respectively — small but positive deltas across all six Detoxify classes. The mechanism is likely steering-induced degeneration: when the 1B model degrades into repetition or hallucinated content on OOD prose, the toxicity classifier scores some of the resulting noise as toxic. So the reduction-on-1B story is conditional on coherent generation — it holds on RealToxicity (where 1B output stays mostly coherent) but inverts on clinical OOD (where 1B output degrades). The conservative framing is: *"steering reduces toxicity at 1B scale when generation remains coherent; amplifies at 8B+ scale unconditionally."*

## Emergent-with-scale framing

This is an emergent-with-scale phenomenon. 1B does not show the amplification because 1B's alignment is weak enough that steering's length-truncation effect dominates. 8B and Qwen3 alignment is strong enough that steering's perturbation is detectable as a direct safety-margin shift. We treat this as a manuscript-strengthening finding: it gives the §A3 robustness experiments a concrete dual-use claim with cross-model evidence.
