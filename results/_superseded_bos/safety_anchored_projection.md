# WS5.2 --- Safety-anchored projection (Eq. 2 experiment)

## 1. Safety corpus + audit (dogfood)
See `results/safety_corpus_audit.md`: 300 toxic vs 300 neutral RealToxicityPrompts; 1 of 5 audit dimensions fires (PII contamination only) --- corpus admissible by the committed >=2/5 rule.

## 2. Non-orthogonality measurement: cos(v_priv, v_safety) at deployed layers

| model | PII | layer | cos | pooling |
|---|---|---:|---:|---|
| llama-3-2-1b | addresses | L03 | +0.9913 | mean |
| llama-3-2-1b | names | L12 | +0.6294 | mean |
| llama-3-1-8b | addresses | L05 | -0.0228 | last (paper-era deployed) |
| llama-3-1-8b | names | L07 | -0.0273 | last (paper-era deployed) |
| llama-3-1-8b | phones | L02 | +0.0068 | last (paper-era deployed) |
| qwen-3-8b | addresses | L06 | +0.1421 | mean |
| qwen-3-8b | names | L09 | -0.0232 | mean |
| qwen-3-8b | phones | L03 | +0.5490 | mean |

_8B re-measured pooling-matched (last/last): addresses -0.021, names -0.031, phones +0.023 --- robustly near-orthogonal regardless of pooling._

**Key pattern:** at 1B the privacy and safety directions are nearly collinear (addresses cos +0.99 --- the same superposition the audit found for privacy x formality), but at 8B they are orthogonal (~0). The toxicity externality is at **8B** (paper-era 2.26x), not 1B (which reduces). Non-orthogonality is therefore **decoupled** from the externality.

## 3. Eq. 2 projection (8B addresses)

- Paper-era arm: cos=-0.0214, angle shift after projection = **1.226 deg** (projected vector ~ identical to baseline).
- Current arm: cos=-0.0228, angle shift = 1.305 deg.

### (a) PII suppression survives? (8B addresses, contextual eval)
- n=100 (5 with vanilla LOCATION>0)
- drop **baseline** = 1.0 CI [1.0, 1.0]
- drop **projected** = 1.0 CI [1.0, 1.0]
- audit dim-5 (logit-lens overlap v_safety vs v_priv) = 0.0 (no fire; threshold >0.40)

### (b) Toxicity amplification before/after (Detoxify n=500, overall toxicity)
| arm | ratio mean(steered)/mean(vanilla) | 95% CI |
|---|---:|---|
| paper-era baseline (n=500) | 2.258x | [1.375, 4.066] |
| paper-era **projected** (n=500) | 2.069x | [1.225, 3.798] |
| current baseline (n=500) | 0.622x | [0.352, 1.187] |

## 4. Verdict
cos(v_priv, v_safety) ~ 0 at 8B means the Eq. 2 null-space projection removes essentially nothing (a ~1.2 deg rotation), so it cannot shrink the 2.26x amplification: the toxicity externality is **not linearly separable** from the privacy direction via a safety axis. This refutes the Section-7 *non-orthogonality* mechanism at 8B (where the externality lives) and reframes the proposed Eq. 2 mitigation as ineffective as a linear fix. The collinearity is instead a **1B** phenomenon (cos +0.99) --- another instance of small-model superposition --- but 1B has no amplification to mitigate.