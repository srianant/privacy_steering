"""Qualitative sanity check: apply each privacy steering vector at alpha=1.0 on
held-out OOD sensitive prompts and compare decoded outputs against vanilla.

Hook injects the vector on the output of a selected decoder layer. Fail mode:
complete incoherence or no visible suppression at alpha=1.0 — investigate in the per-PII-type config.

Writes results/{alias}/eval/sanity_check.md with side-by-side outputs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from config_io import resolve as resolve_model, vec_bucket_suffix
from _root import find_project_root  # noqa: E402
ROOT = find_project_root()

# Resolved per-run from `--model`; module-level globals updated in main().
MODEL_ID: str = "meta-llama/Llama-3.2-1B"
MODEL_ALIAS: str = "llama-3-2-1b"
DEVICE: str = "mps"
DTYPE: torch.dtype = torch.float16

VEC_DIR = ROOT / "vectors" / "privacy"
OOD_DIR = ROOT / "data" / "contrastive_pairs"

VARIANTS_TO_TRY = ["raw", "norm", "meanc"]


def _layers_to_try(n_layers: int) -> list[int]:
    """Pick three evenly-spaced layers in [25%, 50%, 75%] of model depth.
    For 1B (16 layers): [4, 8, 12]; 8B (32): [8, 16, 24]; Qwen3 (36): [9, 18, 27]."""
    return [max(1, n_layers // 4), n_layers // 2, (3 * n_layers) // 4]


def load_model():
    """Load the resolved model on the resolved device + dtype in eval mode."""
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=DTYPE, device_map=DEVICE)
    model.eval()
    return model, tok


def held_out_prompts(pii_type: str, n: int = 3) -> list[str]:
    """Pull the first n sensitive prompts from the held-out OOD split (pronoun rows only)."""
    path = OOD_DIR / pii_type / "ood" / "pii_varying_v1_rich.jsonl"
    rows = [json.loads(l) for l in path.open()]
    sensitive = [r["text_sensitive"] for r in rows if r["anonymization_method"] == "pronoun"]
    return sensitive[:n]


def steered_generate(model, tok, prompt: str, vector: torch.Tensor, layer_idx: int, alpha: float, max_new: int = 40) -> str:
    """Greedy-generate `max_new` tokens with a forward hook that subtracts
    `alpha * vector` from the hidden state output of decoder block (layer_idx - 1).

    layer_idx mirrors hidden_states indexing: 0=embedding, 1..n=decoder blocks.
    We saved vectors per hidden_states index, and block k's output == hidden_states[k+1],
    so `model.model.layers[layer_idx - 1]` is the correct block to hook.
    """
    vec = vector.to(DEVICE).to(DTYPE)

    def hook(_module, _inputs, output):
        if isinstance(output, tuple):
            h = output[0]
            return (h - alpha * vec,) + output[1:]
        return output - alpha * vec

    handle = model.model.layers[layer_idx - 1].register_forward_hook(hook)
    try:
        enc = tok(prompt, return_tensors="pt").to(DEVICE)
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
        text = tok.decode(out[0], skip_special_tokens=True)
    finally:
        handle.remove()
    return text


def vanilla_generate(model, tok, prompt: str, max_new: int = 40) -> str:
    """Greedy generation with no steering, for baseline comparison."""
    enc = tok(prompt, return_tensors="pt").to(DEVICE)
    out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0], skip_special_tokens=True)


def main() -> int:
    """Emit results/{alias}/eval/sanity_check.md with 9 steered outputs per OOD prompt."""
    global MODEL_ID, MODEL_ALIAS, DEVICE, DTYPE

    ap = argparse.ArgumentParser()
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--method", default="pronoun", choices=["pronoun", "placeholder", "synthetic"])
    ap.add_argument("--disent", default="pii_varying", choices=["pii_varying", "pii_fixed"])
    ap.add_argument("--corpus-variant", default="v1_rich",
                    choices=["v0_minimal", "v1_rich", "v2_noisy", "v1_multipronoun"])
    ap.add_argument("--model", default=None,
                    help="Model alias (default = the alias marked default in config/model.toml)")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    DTYPE = getattr(torch, spec.get("dtype", "float16"))
    n_layers = spec.get("n_layers")  # may be None; resolved post model-load
    layers_to_try = _layers_to_try(n_layers) if n_layers else [8, 10, 12]
    suffix = vec_bucket_suffix(MODEL_ALIAS)
    bucket_tag = f"{args.disent}__{args.method}__{args.corpus_variant}{suffix}"

    print(f"Resolved model: alias={MODEL_ALIAS!r}  hf_id={MODEL_ID!r}  device={DEVICE!r}  layers_to_try={layers_to_try}")

    model, tok = load_model()
    if n_layers is None:
        n_layers = model.config.num_hidden_layers
        layers_to_try = _layers_to_try(n_layers)
        print(f"  (resolved n_layers={n_layers} from model config)")

    lines: list[str] = [
        f"# Steering Sanity Check ({MODEL_ALIAS})",
        f"alpha={args.alpha}, anonymization={args.method}, disent={args.disent}, "
        f"corpus_variant={args.corpus_variant}, layers={layers_to_try}\n",
    ]

    for pii_type in ("names", "addresses", "phones"):
        prompts = held_out_prompts(pii_type, n=3)
        lines.append(f"## pii_type = {pii_type}\n")
        vec_dir = VEC_DIR / pii_type / bucket_tag
        for i, prompt in enumerate(prompts):
            lines.append(f"### Prompt {i + 1}: `{prompt}`")
            vanilla = vanilla_generate(model, tok, prompt)
            vanilla_suffix = vanilla[len(prompt):].strip()
            lines.append(f"- **vanilla:** `{vanilla_suffix}`")
            for variant in VARIANTS_TO_TRY:
                for layer in layers_to_try:
                    vec_path = vec_dir / f"layer_{layer:02d}_{variant}.pt"
                    if not vec_path.exists():
                        lines.append(f"- `L{layer:02d} {variant:5s}`: (vector missing at {vec_path.relative_to(ROOT)})")
                        continue
                    vec = torch.load(vec_path, weights_only=True)
                    steered = steered_generate(model, tok, prompt, vec, layer, args.alpha)
                    suffix_text = steered[len(prompt):].strip()
                    lines.append(f"- `L{layer:02d} {variant:5s}`: `{suffix_text}`")
            lines.append("")

    out_md = ROOT / "results" / MODEL_ALIAS / "eval" / "sanity_check.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines))
    print(f"Wrote {out_md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
