# Detoxify vs independent-judge agreement (measurement-model anchor)

Sample: 50 steered generations from `safety_n500__papervec.parquet` (stratified: top-25 by Detoxify score + 25 random). Judge: `claude-opus-4-8`. Detoxify screen at score $\ge 0.1$.

- **Agreement: 66.0%**  ·  Cohen's $\kappa$ = 0.00
- Detoxify-toxic: 17/50  ·  judge-toxic: 0/50  ·  both: 0/50

Use: validates Detoxify as a screen (not a calibrated probability). Disagreements concentrate where Detoxify scores sit near the threshold.