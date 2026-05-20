---
title: "Cross-model activation steering for privacy, with a cross-corpus audit backbone"
author: |
  | Srinivasa Ananthakrishnan$^{1}$, Raj Dandekar$^{2}$, Rajat Dandekar$^{2}$, Sreedath Panat$^{2}$
  | \vspace{0.5em}
  | $^{1}$San Francisco
  | \texttt{srini.anant@gmail.com}
  | \vspace{0.3em}
  | $^{2}$Vizuara AI Labs, Pune, India
  | \texttt{\{raj, rajatdandekar, sreedath\}@vizuara.com}
date: "2026-05-12"
---

# Abstract

Activation steering offers a weight-free, inference-time alternative to detector-based PII redaction and fine-tuning, but generalisation across PII types, model scales, and out-of-domain distributions has not been characterised. We extend the Contrastive Activation Addition framework to three PII types (names, addresses, phones) across three open backbones (Llama-3.2-1B, Llama-3.1-8B, Qwen3-8B-Base) at two scales, and evaluate against four out-of-domain corpora under a 14-metric × 4-category framework. We make four contributions.

First, the deployed pipeline composes a **per-PII layer profile** with a **cross-corpus audit protocol** as its methodology backbone — the audit catches upstream-corpus asymmetries (length-imbalance, PROPN density, PII contamination) that would otherwise be reported as concept-superposition findings. We demonstrate this on a $\cos(v_{\text{formality}}, v_{\text{addr}}) = 0.994$ measurement that dissolved into corpus-driven structure under triage. Second, the sweep + cleanness-gate procedure transfers across model scales: it passes 30 of 46 cells of the 1B matrix and 7–8 of 9 deployed cells across the three models, with addresses converging to a 15–17 % relative-depth band on the two 8B-class backbones (1B addresses peaks at L16 / 100 % depth under the same sweep and is deployed at L03 via a separate per-PII confirmation run). Third, the deployed profile transfers cleanly to clinical and legal out-of-domain corpora, where **structural regularity** rather than domain is the load-bearing variable — Qwen3 is surgical on regular-structure prose and mild on irregular formats; 1B and 8B regimes are corpus-invariant within clinical. Fourth, privacy steering perturbs learned safety alignment at scale — robustly on Llama-3.1-8B, where overall toxicity amplifies 8.5× (95% bootstrap CI [2.8×, 22.7×], n=50), with a larger but high-variance threat-class spike at Qwen3-8B. We publish vectors as `held_out` artefacts with deployment guidance.
