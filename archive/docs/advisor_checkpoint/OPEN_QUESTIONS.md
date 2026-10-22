# Open questions for the advisor (decision-oriented)

1. **Protocol name — confirm "CASEVal".** We standardised on **CASEVal**
   (Corpus-Asymmetry Steering EVALuation) as the audit-protocol name and the paper
   title. Shortlist if you want to change it: **CASTA** (Cross-corpus Asymmetry
   STeering-vector Audit), **CORVAT** (CORpus-Vector Asymmetry Triage), **CAVEAT**
   (most memorable, but a dictionary word). Decision needed before arXiv.

2. **WS4/WS5 results that changed conclusions** (please sanity-check the reframes):
   - The original **"8B amplifies toxicity 8.5×"** does **not** survive scaling: at
     n=500 the robust value is **2.3× [1.4, 4.1]** (8.5× was an n=50 upper-tail draw),
     and even that is **entangled with degeneration** — 89–93 % of 8B steered outputs
     are repetition loops, and on the non-degenerate subset the CI includes 1.0. The
     paper now reports it as a full-pool effect we cannot cleanly separate from
     degeneration, not a clean amplification result. **Is this the framing you want, or
     should the safety finding be demoted further?**
   - An independent LLM judge rated **0/50** of Detoxify's highest-scoring steered
     outputs as actually toxic (κ≈0) — Detoxify over-screens degenerate text. We now
     frame the metric as "relative change in a classifier score," not toxicity.
   - The **names "1.000 → 0.000 collapse"** interpretability claim was retracted under
     a larger-n re-run (drop 0.833 [0.66, 0.96]); only the audit-protocol methodology
     contribution survives from that thread.

3. **Projection-experiment outcome (Eq. 2).** We ran the proposed safety-anchored
   projection. It is **ineffective**: cos(v_priv, v_safety) ≈ 0 at 8B (the externality
   scale), so the null-space projection is a ~1.2° rotation that leaves both the
   amplification and PII suppression unchanged. Mechanistically the externality is
   **not linearly separable** via a safety axis; the operative mitigation is a runtime
   toxicity gate. **Confirm we present this as a negative/mechanistic result rather
   than dropping it.**

4. **Related Work length.** Two tables + the PrivacyScalpel comparison push Related
   Work to ~1 page; the target was ≤0.75 page. **Trim the PrivacyScalpel prose to a
   sentence + keep only the positioning table, or keep both?**

5. **Current-vs-paper-era vectors.** The committed working-tree vectors are the
   paper-era (last-pooled) ones that reproduce the headline numbers; the re-extracted
   (mean-pooled) vectors give different safety numbers (0.6×). **Confirm we ship the
   paper-era vectors as the artefacts of record.**
