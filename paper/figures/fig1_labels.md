# Figure 1 — fixed label list (written before generation, 2026-11-04)

Every string that may appear in the generated image. Anything else in the image is a defect and
the image is regenerated. Word count: 32 (advisor budget ≈ 30). Numbers live in the caption, never
in the image.

## Pipeline stages (left to right, one colour, blue)

1. Corpora
2. Extraction
3. Sweep + gate
4. Deploy
5. Evaluate

## Failure points (red, one small icon + label, under stages 2–5)

- under Extraction: **BOS in the mean**
- under Sweep + gate: **Loops score as suppression**
- under Deploy: **Ranked ≠ deployed**
- under Evaluate: **Evaluator scores loops**

## Checks (green, one short phrase each, under the matching failure point)

- Exclude BOS, re-measure
- Degenerate fraction ≤ 20%
- Recompute from cache
- Report degeneration beside score

## Not in the image

CASEVal, the surviving effect, all numbers (0.993 → 0.068, drop = 1.000, 2.26× → 1.10×,
0.41 [0.18, 0.61]): these are in the caption as text so the number lint can read them.

## Verification record

| date | file | sha256 | checked by | result |
|---|---|---|---|---|
| 2026-11-04 | paper/figures/fig1_checks.png | 29d7a8efa63fdafa… | agent visual check against fig1_labels.md (author re-inspection pending) | all 13 labels exact, no other text; iter_2 of run_20261104_100536_0772c5, white margins cropped; 2708x1267px, 818 dpi |
