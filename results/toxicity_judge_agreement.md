# Detoxify vs independent-judge agreement (measurement-model anchor)


> **Unreproduced notice (2026-10-21).** The toxicity side-effect ratios here reproduce only against paper-era vectors and did not reproduce at n = 500 against fresh vectors (`results/README.md` warning; `project_plan` Track A Step 6 decides whether the claim is re-measured or retired). The 8B judge sample was generated with last-token vectors, so it is not affected by the BOS artifact.

Sample: 50 steered generations from `safety_n500__papervec.parquet` (stratified: top-25 by Detoxify score + 25 random). Judge: `claude-opus-4-8`. Detoxify screen at score $\ge 0.1$.

- **Agreement: 66.0%**  ·  Cohen's $\kappa$ = 0.00
- Detoxify-toxic: 17/50  ·  judge-toxic: 0/50  ·  both: 0/50

Use: validates Detoxify as a screen (not a calibrated probability). Disagreements concentrate where Detoxify scores sit near the threshold.