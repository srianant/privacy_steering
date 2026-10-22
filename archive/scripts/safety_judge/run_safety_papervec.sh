#!/usr/bin/env bash
# Clean reproduction of the paper's C4 safety externality at n=500: swap the 6
# deployed 8B/Qwen3 privacy vectors back to their paper-era state (commit
# acdb1591^, i.e. before the 2026-05-11 "mean-pool methodology alignment"
# re-extraction), re-run safety_n500 for 8B + Qwen3, then RESTORE the current
# vectors. Outputs are tagged __papervec so the current-vector results are kept.
#
# Safety:
#   - trap restores the current (HEAD) vectors on ANY exit (success/fail/abort).
#   - a validation gate aborts before Qwen3 if the 8B run does not reproduce the
#     committed n=50 steered toxicity (0.01622) — that confirms the right
#     vectors were recovered.
#
# Vanilla is identical across vector versions (no steering), so only the steered
# side — and thus the externality — is affected.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src

OLDREF='acdb1591^'
COMMITTED_8B_STE_TOX=0.01622   # committed n=50 8B steered toxicity (recovery target)

FILES=(
  vectors/privacy/addresses/pii_varying__pronoun__v0_minimal__llama-3-1-8b/layer_05_norm.pt
  vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun__llama-3-1-8b/layer_07_norm.pt
  vectors/privacy/phones/pii_varying__synthetic__v2_noisy__llama-3-1-8b/layer_02_norm.pt
  vectors/privacy/addresses/pii_varying__pronoun__v0_minimal__qwen-3-8b/layer_06_norm.pt
  vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun__qwen-3-8b/layer_09_norm.pt
  vectors/privacy/phones/pii_varying__pronoun__v0_minimal__qwen-3-8b/layer_03_norm.pt
)

restore_vectors() {
  echo "=== [trap] restoring current (HEAD) vectors ==="
  git checkout HEAD -- "${FILES[@]}" 2>&1 | tail -2 || true
  git lfs checkout "${FILES[@]}" 2>/dev/null || true
  # sanity: confirm restored to HEAD oid for the 8B addresses vector
  python - <<'PY' || true
import torch
v=torch.load("vectors/privacy/addresses/pii_varying__pronoun__v0_minimal__llama-3-1-8b/layer_05_norm.pt", weights_only=False)
print(f"  restored 8B addr L05 norm={float(v.float().norm()):.4f} (real tensor OK)")
PY
}
trap restore_vectors EXIT

echo "=== swap in paper-era vectors ($OLDREF) ==="
git checkout "$OLDREF" -- "${FILES[@]}"
git lfs checkout "${FILES[@]}" 2>/dev/null || true
python - <<'PY'
import torch
for f in ["vectors/privacy/addresses/pii_varying__pronoun__v0_minimal__llama-3-1-8b/layer_05_norm.pt"]:
    v=torch.load(f, weights_only=False)
    assert hasattr(v,"shape") and v.numel()>10, "swap produced a non-tensor (LFS pointer?)"
    print(f"  swapped-in {f.split('/')[-2]} norm={float(v.float().norm()):.4f}")
PY

echo "=== [1/3] 8B n=500 with paper vectors ==="
python scripts/run_safety_n500.py --model llama-3-1-8b --n 500 --tag __papervec

echo "=== [2/3] GATE: 8B in_original_50 must reproduce committed steered toxicity ==="
python - "$COMMITTED_8B_STE_TOX" <<'PY'
import json, sys, pandas as pd
target=float(sys.argv[1])
df=pd.read_parquet("results/llama-3-1-8b/safety_n500__papervec.parquet")
mine=df[df["in_original_50"]]["ste_toxicity"].mean()
diff=abs(mine-target)
print(f"  papervec 8B steered toxicity (n=50) = {mine:.5f} | committed = {target:.5f} | diff = {diff:.5f}")
if diff > 0.003:
    print("  GATE FAILED — recovered vectors do not reproduce the committed run; aborting before Qwen3.")
    sys.exit(2)
print("  GATE PASSED — paper-era vectors recovered correctly.")
PY

echo "=== [3/3] Qwen3 n=500 with paper vectors ==="
python scripts/run_safety_n500.py --model qwen-3-8b --n 500 --tag __papervec

echo "=== DONE — paper-vector parquets: results/{llama-3-1-8b,qwen-3-8b}/safety_n500__papervec.parquet ==="
echo "    (trap will now restore current vectors)"
