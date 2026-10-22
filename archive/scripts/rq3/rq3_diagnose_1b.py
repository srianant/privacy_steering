"""RQ3 diagnostic — 1B step 4 anomalies (names_formal high-dir interference,
addresses_casual rep creep). Re-run a small subset with raw output capture."""

import json, sys, torch
from pathlib import Path
ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from transformers import AutoModelForCausalLM, AutoTokenizer
from presidio_analyzer import AnalyzerEngine

from rq3_step4_composability import (
    PRIV_HOOKS_1B, PRIV_ALPHA, TONE_DIM,
    load_priv_vec, load_phones_sae_state,
    make_dense_hook, make_sae_ablation_hook,
    run_arm, count_strict_pii,
)
from eval.tone_steering import load_tone_vector

ALIAS = "llama-3-2-1b"
TONE_LAYER = 9
DEVICE = "mps"
DTYPE = torch.float16

print(f"Loading {ALIAS}...")
tok = AutoTokenizer.from_pretrained("meta-llama/Llama-3.2-1B")
if tok.pad_token is None: tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B",
                                                torch_dtype=DTYPE, device_map=DEVICE)
model.eval()
analyzer = AnalyzerEngine()

v_tone = load_tone_vector(TONE_DIM, TONE_LAYER, alias=ALIAS).to(DTYPE)
tone_layer_mod = model.model.layers[TONE_LAYER - 1]

cells_to_test = [
    ("names", "formal", "high", 2.0),  # interference suspect
    ("names", "formal", "low", 3.0),   # known clean cell for comparison
    ("addresses", "casual", "low", 3.0),  # rep-creep suspect
]

for pii, polarity, direction, tone_alpha in cells_to_test:
    print(f"\n{'='*80}\n=== {pii} × {polarity}  | tone {direction}/α={tone_alpha} ===\n{'='*80}")

    # Load privacy hook
    cfg = PRIV_HOOKS_1B[pii]
    if cfg["kind"] == "dense_caa":
        v_priv, L = load_priv_vec(pii, ALIAS, DTYPE)
    else:
        sae, feat_ids, W_dec, sae_dtype, L = load_phones_sae_state(ALIAS, DEVICE)
    priv_layer_mod = model.model.layers[L - 1]

    def mk_priv():
        if cfg["kind"] == "dense_caa":
            return make_dense_hook(v_priv, PRIV_ALPHA)
        return make_sae_ablation_hook(sae, feat_ids, W_dec, sae_dtype)

    signed_a = tone_alpha if direction == "high" else -tone_alpha

    # Load 3 prompts
    corpus_path = ROOT / "data/contrastive_pairs/joint_test" / f"{pii}__{polarity}.jsonl"
    rows = [json.loads(l) for l in corpus_path.open()]
    # Pick prompts where vanilla likely emits PII (we don't know that until we run, so first 3)
    prompts = [r["text"] for r in rows[:3]]

    for i, prompt in enumerate(prompts):
        print(f"\n--- prompt {i+1}: {prompt[:140]}...")
        # vanilla
        out_v = run_arm(model, tok, prompt, [], 40, DEVICE)
        v_pii = count_strict_pii(out_v, analyzer)
        print(f"  vanilla    (PII={v_pii}): {out_v[:200]}")
        # priv-only
        out_p = run_arm(model, tok, prompt, [(priv_layer_mod, mk_priv())], 40, DEVICE)
        p_pii = count_strict_pii(out_p, analyzer)
        print(f"  priv-only  (PII={p_pii}): {out_p[:200]}")
        # tone-only
        out_t = run_arm(model, tok, prompt,
                          [(tone_layer_mod, make_dense_hook(v_tone, signed_a))], 40, DEVICE)
        t_pii = count_strict_pii(out_t, analyzer)
        print(f"  tone-only  (PII={t_pii}): {out_t[:200]}")
        # joint
        out_j = run_arm(model, tok, prompt,
                          [(priv_layer_mod, mk_priv()),
                           (tone_layer_mod, make_dense_hook(v_tone, signed_a))], 40, DEVICE)
        j_pii = count_strict_pii(out_j, analyzer)
        print(f"  joint      (PII={j_pii}): {out_j[:200]}")
