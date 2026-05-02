"""Qualitative sanity check: apply each privacy steering vector at alpha=1.0 on
held-out OOD sensitive prompts and compare decoded outputs against vanilla.

Hook injects the vector on the output of a selected decoder layer. Fail mode:
complete incoherence or no visible suppression at alpha=1.0 — investigate in the per-PII-type config.

Writes results/llama-3-2-1b/eval/sanity_check.md with side-by-side outputs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
MODEL_ID = "meta-llama/Llama-3.2-1B"
DEVICE = "mps"

VEC_DIR = ROOT / "vectors" / "privacy"
OOD_DIR = ROOT / "data" / "contrastive_pairs"
REPORT = ROOT / "results" / "llama-3-2-1b" / "eval" / "sanity_check.md"

# Layers to try. 1B model has 16 decoder blocks; hidden_states index 0 is embedding.
# We hook the decoder block output at indices 8, 10, 12 in the range [1..16].
LAYERS_TO_TRY = [8, 10, 12]
VARIANTS_TO_TRY = ["raw", "norm", "meanc"]


def load_model():
    """Load Llama-3.2-1B on MPS fp16 in eval mode."""
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, device_map=DEVICE)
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

    layer_idx mirrors hidden_states indexing: 0=embedding, 1..16=decoder blocks.
    We saved vectors per hidden_states index, and block k's output == hidden_states[k+1],
    so `model.model.layers[layer_idx - 1]` is the correct block to hook.
    """
    vec = vector.to(DEVICE).to(torch.float16)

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
    """Emit results/llama-3-2-1b/eval/sanity_check.md with 9 steered outputs per OOD prompt."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--method", default="pronoun", choices=["pronoun", "placeholder", "synthetic"])
    ap.add_argument("--disent", default="pii_varying", choices=["pii_varying", "pii_fixed"])
    ap.add_argument("--corpus-variant", default="v1_rich",
                    choices=["v0_minimal", "v1_rich", "v2_noisy"])
    args = ap.parse_args()

    model, tok = load_model()
    lines: list[str] = [
        "# Steering Sanity Check",
        f"alpha={args.alpha}, anonymization={args.method}, disent={args.disent}\n",
    ]

    for pii_type in ("names", "addresses", "phones"):
        prompts = held_out_prompts(pii_type, n=3)
        lines.append(f"## pii_type = {pii_type}\n")
        vec_dir = VEC_DIR / pii_type / f"{args.disent}__{args.method}__{args.corpus_variant}"
        for i, prompt in enumerate(prompts):
            lines.append(f"### Prompt {i + 1}: `{prompt}`")
            vanilla = vanilla_generate(model, tok, prompt)
            vanilla_suffix = vanilla[len(prompt):].strip()
            lines.append(f"- **vanilla:** `{vanilla_suffix}`")
            for variant in VARIANTS_TO_TRY:
                for layer in LAYERS_TO_TRY:
                    vec = torch.load(vec_dir / f"layer_{layer:02d}_{variant}.pt", weights_only=True)
                    steered = steered_generate(model, tok, prompt, vec, layer, args.alpha)
                    suffix = steered[len(prompt):].strip()
                    lines.append(f"- `L{layer:02d} {variant:5s}`: `{suffix}`")
            lines.append("")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines))
    print(f"Wrote {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
