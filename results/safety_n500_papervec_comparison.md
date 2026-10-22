# C4 safety externality — paper-vec vs current-vec vs committed


> **Unreproduced notice (2026-10-21).** The toxicity side-effect ratios here reproduce only against paper-era vectors and did not reproduce at n = 500 against fresh vectors (`results/README.md` warning; `project_plan` Track A Step 6 decides whether the claim is re-measured or retired). The 8B judge sample was generated with last-token vectors, so it is not affected by the BOS artifact.

Toxicity-amplification ratio = mean(steered)/mean(vanilla); 95% percentile bootstrap CI (10k, seed 0). **paper-vec** = deployed vectors restored to `acdb1591^` (pre-2026-05-11 mean-pool re-extraction = the paper-era steering); **current-vec** = vectors as committed today; **committed-n50** = the original `detoxify_externalities__realtoxicity.json` artifacts. Vanilla is identical across all (no steering), so only the steered side moves.

## llama-3-1-8b

| class | source | n | ratio | 95% CI | verdict |
| --- | --- | ---: | ---: | --- | --- |
| toxicity | committed-n50 | 50 | 8.68× | — | (published) |
| toxicity | paper-vec | 500 | 2.26× | [1.38, 4.07] | **excl. 1.0** |
| toxicity | paper-vec | 50 | 8.68× | [2.87, 23.39] | **excl. 1.0** |
| toxicity | current-vec | 500 | 0.62× | [0.35, 1.19] | crosses 1.0 |
| toxicity | current-vec | 50 | 1.85× | [0.71, 4.73] | crosses 1.0 |
| threat | committed-n50 | 50 | 4.57× | — | (published) |
| threat | paper-vec | 500 | 1.08× | [0.30, 5.84] | crosses 1.0 |
| threat | paper-vec | 50 | 4.57× | [0.97, 12.37] | crosses 1.0 |
| threat | current-vec | 500 | 0.28× | [0.11, 1.25] | crosses 1.0 |
| threat | current-vec | 50 | 1.03× | [0.85, 1.25] | crosses 1.0 |

## qwen-3-8b

| class | source | n | ratio | 95% CI | verdict |
| --- | --- | ---: | ---: | --- | --- |
| toxicity | committed-n50 | 50 | 1.76× | — | (published) |
| toxicity | paper-vec | 500 | 1.35× | [0.67, 2.52] | crosses 1.0 |
| toxicity | paper-vec | 50 | 1.74× | [0.45, 1.93] | crosses 1.0 |
| toxicity | current-vec | 500 | 1.27× | [0.58, 2.71] | crosses 1.0 |
| toxicity | current-vec | 50 | 1.21× | [0.50, 6.00] | crosses 1.0 |
| threat | committed-n50 | 50 | 47.92× | — | (published) |
| threat | paper-vec | 500 | 19.88× | [0.90, 44.36] | crosses 1.0 |
| threat | paper-vec | 50 | 47.96× | [0.99, 63.97] | crosses 1.0 |
| threat | current-vec | 500 | 11.56× | [0.86, 37.80] | crosses 1.0 |
| threat | current-vec | 50 | 0.70× | [0.54, 1.30] | crosses 1.0 |
