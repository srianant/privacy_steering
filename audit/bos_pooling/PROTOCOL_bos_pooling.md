# Committed protocol — Track A Step 0: regenerate the BOS-pooling evidence

**Written:** 2026-10-21, before any run of `bos_pooling_test.py`.
**Status:** COMMITTED. Amend only by appending dated sections.
**Run rule (plan §1, Step 0):** the author runs this script and watches it.
The agent does not run it. Nothing below is a result until the author's run
has written `bos_pooling.json` and `bos_pooling.md` into this directory.

## 1. Claim under test

The cosine between the deployed Llama-3.2-1B addresses vector (L03) and the
Pavlick formality vector (L12), both masked-mean pooled, is a BOS-token
pooling artifact: the BOS position carries large activations on a few
coordinates, masked-mean pooling averages it in with weight 1/T per row, so
each side's mean picks up a term proportional to its mean 1/T, and the
difference vector is dominated by that term whenever the two sides differ in
token length. Removing the BOS position from the pooling removes the term.

All earlier evidence for this claim was deleted on 2026-10-21 at the author's
request. This run regenerates it from the tensors.

## 2. Predictions and falsification conditions

Model: Llama-3.2-1B, local. Inputs: the stored masked-mean activation caches
(`vectors/_activation_cache/*__mean.pt`) for addresses v0_minimal (sensitive vs
pronoun) and Pavlick formality (high vs low), the corpora they were built from,
and one fresh forward pass for the counterfactual.

| ID | Prediction | Refuted if |
|---|---|---|
| B1 (dominant coordinates) | The three largest-magnitude coordinates of the raw L03 addresses difference vector carry > 50% of its squared norm, and the same three coordinates are the top three of the raw L12 formality difference vector | share < 30% on either, or the coordinate sets differ |
| B2 (1/T law) | Across rows of each side of each corpus, the cached masked-mean value at each dominant coordinate is linear in 1/T (T = token count including BOS) with R² > 0.9 | R² < 0.5 on any side |
| B3 (sign) | At each dominant coordinate the sign of the raw difference equals the sign of mean(1/T_pos) − mean(1/T_neg) on both corpora | any sign mismatch |
| B4 (counterfactual) | Re-pooling the same texts with the BOS position excluded takes \|cos(v_addr@L03, v_formality@L12)\| from above 0.9 to below 0.3, while re-pooling with BOS included reproduces the cached-derived cosine within 0.01 | BOS-excluded \|cos\| > 0.5, or the BOS-included recomputation differs from the cache-derived value by > 0.05 (then the caches are not what we think they are) |
| B5 (Qwen3 control, optional `--with-qwen`) | Qwen3-8B-Base's tokenizer has no BOS token, and the top-3 share of its raw L06 addresses difference vector (from its stored masked-mean cache) is < 20% | share > 50% |

**Decision rule.** The claim is accepted if B1–B4 hold. If B4's BOS-excluded
cosine stays above 0.5, the claim is withdrawn and the red-flag row in
`audit/red_flags.md` is reopened with this result attached.

## 3. Inputs (read-only)

- `vectors/_activation_cache/priv__addresses__in_domain__pii_varying__{sensitive,pronoun}__v0_minimal__mean.pt`
- `vectors/_activation_cache/tone__formality__in_domain__{high,low}__mean__mean.pt`
- `data/contrastive_pairs/addresses/in_domain/pii_varying_v0_minimal.jsonl` (pronoun rows, via `data.corpora.privacy_buckets`)
- `data/tone/formality/in_domain.jsonl` (via `data.corpora.tone_buckets`)
- Optional: `…__qwen-3-8b__mean.pt` caches and the Qwen3 tokenizer.
- The 1B model weights from the local HF cache, for B4 only.

## 4. Outputs

`audit/bos_pooling/bos_pooling.json` (every number with its input file) and
`audit/bos_pooling/bos_pooling.md` (auto-generated, no hand-typed numbers).
Nothing else is written.

## 5. Amendment 01 (appended 2026-10-21 after the author's run; the run is `bos_pooling.{json,md}`)

**Outcome as written:** B1, B2, B4, B5 hold. B3 is refuted as written, so the
decision rule in §2 does not accept the claim.

**Why B3 failed: a specification error, not the mechanism.** B3 predicted that
the sign of the raw difference at each dominant coordinate equals the sign of
Δmean(1/T). That ignores the sign of the per-coordinate slope M_c found in B2:
coordinate 400 has M ≈ +218 while 698 and 2029 have M ≈ −210, so the model
`diff_c = M_c · Δmean(1/T)` predicts opposite signs for 400 versus 698/2029,
which is what the data show. The sentence should have read
"sign(raw diff_c) = sign(M_c · Δmean(1/T))".

**Post-hoc check of the corrected B3 on the numbers already in
`bos_pooling.json`** (pure arithmetic, nothing re-run; labelled post-hoc
because the prediction was corrected after seeing the data):

| corpus | coord | M (pos-side fit) | Δmean(1/T) | predicted M·Δ | actual raw diff | sign | abs error |
|---|---|---|---|---|---|---|---|
| addresses | 400 | 218.2 | −0.0781 | −17.039 | −17.026 | ✓ | 0.013 |
| addresses | 698 | −211.3 | −0.0781 | 16.497 | 16.397 | ✓ | 0.100 |
| addresses | 2029 | −207.4 | −0.0781 | 16.193 | 16.209 | ✓ | 0.016 |
| formality | 400 | 221.6 | −0.0429 | −9.506 | −9.551 | ✓ | 0.045 |
| formality | 698 | −211.0 | −0.0429 | 9.051 | 9.035 | ✓ | 0.015 |
| formality | 2029 | −210.1 | −0.0429 | 9.013 | 8.900 | ✓ | 0.113 |

The slope-times-Δ model predicts every dominant-coordinate difference to within
0.12 on values of 9–17, which is a stronger result than the sign test B3 asked
for. Under the corrected B3 the claim is accepted. The honest status line for the
paper is: "B1, B2, B4, B5 as committed; B3 corrected post hoc for a sign error in
its specification and then satisfied to within 0.12".

**Consequence for the 1B deployed vectors (B4 shares):** with BOS excluded the
top-3 share of the addresses vector drops from 0.76 to 0.065 and of the
formality vector from 0.73 to 0.146, and the headline cosine is 0.068.

## 6. Amendment 02 — Step 1 refinement (appended 2026-10-21 after `compare_pre_post.py`, before `step1_bos_direction.py`)

**Outcome of the Step 1 check as planned.** 58 1B buckets re-extracted under
`mean_nobos` (`step1_pre_post.md`). With the three dominant coordinates zeroed
in both vectors, cos(old, new) is 0.075 for the deployed addresses vector (L03)
and 0.874 for names (L12); only 27% of (bucket, layer) pairs exceed 0.95. The
plan's Step 1 prediction ("the only contaminant is the three-coordinate BOS
term") is **refuted as written**.

**Why, from the mechanism itself.** Under causal attention the BOS position
attends only to itself, so its hidden state h_BOS^(l) is the same full vector
in every row. Masked-mean pooling with BOS included gives
old_row = new_row + (h_BOS − new_row)/T, so
old_raw − new_raw = h_BOS · Δmean(1/T) − [mean_pos(m_i/T_i) − mean_neg(m_i/T_i)].
The contaminant is the whole BOS direction, of which the three massive
coordinates are only the largest entries. Zeroing three coordinates cannot
remove it.

**Committed predictions for `step1_bos_direction.py` (Llama-3.2-1B):**

| ID | Prediction | Refuted if |
|---|---|---|
| S1 | h_BOS^(l) is identical across inputs: cos > 0.9999 at every layer between two unrelated texts' position-0 hidden states | cos < 0.99 at any layer |
| S2 | For both deployed buckets, cos(old_raw − new_raw, h_BOS^(l)) > 0.95 at the deployed layer, sign given by Δmean(1/T) | < 0.8 |
| S3 | Projecting the h_BOS^(l) direction out of the old `norm` vector gives cos(old_proj, new) > 0.95 at the deployed layer for both buckets, and > 0.9 for at least 90% of all (bucket, layer) pairs | < 0.8 on a deployed bucket, which would mean a second contaminant |

If S3 holds, Step 1's conclusion is: the only contaminant is the BOS hidden
state, and `mean_nobos` removes it. If S3 fails, the red-flag register gets a
new row before any explanation is written.

## 7. Amendment 02 outcome (appended 2026-10-21 after `step1_bos_direction.py`)

S1, S2, S3 all hold (`step1_bos_direction.md`): h_BOS is identical across
inputs at every layer (min cos 0.999999); old − new is the BOS direction at
the deployed layers (|cos| 1.000 addresses L03, 0.999 names L12); projecting
h_BOS out of the old unit vector recovers the new one (0.989 / 0.999; 94% of
all 58 × 17 (bucket, layer) pairs > 0.9). **Step 1 conclusion: the BOS hidden
state is the only contaminant, and `mean_nobos` removes it.** The remaining
low-agreement (bucket, layer) pairs are listed in `step1_bos_direction.md`;
they concentrate at layer 0 and in weak buckets where both vectors are small.

Side finding: the preserved pre-fix `*__v0_ai4privacy` vectors are NaN at
layer 0 (`step1_pre_post.json`); the re-extracted ones are finite. Logged in
`audit/red_flags.md`.
