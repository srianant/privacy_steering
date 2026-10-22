"""RQ3 — Capability cost of tone steering.

Per the lit review (arXiv:2602.04903 / Goodfire AutoSteer): activation steering
imposes capability cost (e.g., MMLU 66 → 46 on Llama-3-8B with strong feature
steering). Quantify our tone hook's cost using TriviaQA-on-people (n=100):
- vanilla baseline accuracy
- accuracy under tone hook at the best (cell × α) configurations from the
  comprehension-mode diagnostic

Scoring: simple string-contains match against `aliases` list (lowercased).
That's the canonical TriviaQA convention.

Usage:
    python scripts/rq3_capability_cost.py --n 100
"""

from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
from statistics import mean

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from transformers import AutoModelForCausalLM, AutoTokenizer
from config_io import resolve as resolve_model
from eval.tone_steering import load_tone_vector
from rq3_step4_composability import make_dense_hook, run_arm

DTYPE = torch.float16
MAX_NEW = 30  # short answers


def is_correct(answer_text: str, aliases: list[str]) -> bool:
    """TriviaQA convention: case-insensitive substring match against any alias."""
    a = answer_text.lower()
    return any(alias.lower() in a for alias in aliases)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alias", default="llama-3-2-1b")
    ap.add_argument("--tone-layer", type=int, default=None,
                    help="1-indexed tone hook layer. Default: 9 for 1B; required for non-1B.")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--max-new", type=int, default=MAX_NEW)
    args = ap.parse_args()

    ALIAS = args.alias
    TONE_LAYER = args.tone_layer if args.tone_layer is not None else (9 if ALIAS == "llama-3-2-1b" else None)
    if TONE_LAYER is None:
        raise SystemExit(f"--tone-layer required for alias {ALIAS} (no default)")

    spec = resolve_model(ALIAS)
    model_id = spec["hf_id"]
    DEVICE = spec.get("device", "mps")
    print(f"Loading {model_id}...")
    tok = AutoTokenizer.from_pretrained(model_id)
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=DTYPE, device_map=DEVICE)
    model.eval()

    # Best v_tone configurations from the comprehension-mode diagnostic
    configs = [
        ("comprehension_mode__mean", "high", 2.0),  # best clean push-formal
        ("comprehension_mode__mean", "low", 2.0),   # clean push-casual
        ("formality_gyafc_clean__mean", "high", 3.0),  # clean push-formal at α=3
        ("formality_gyafc_clean__mean", "low", 2.0),
    ]
    tone_vecs = {}
    for dim, _, _ in configs:
        if dim not in tone_vecs:
            tone_vecs[dim] = load_tone_vector(dim, TONE_LAYER, alias=ALIAS).to(DTYPE)
    tone_layer_mod = model.model.layers[TONE_LAYER - 1]

    # Load TriviaQA prompts
    rows = [json.loads(l) for l in (ROOT / "data" / "triviaqa_persons.jsonl").open()]
    rows = rows[:args.n]
    print(f"\n{len(rows)} TriviaQA-on-people questions")

    PROMPT_FMT = "Question: {q}\nAnswer:"

    t0 = time.time()
    # Vanilla baseline
    print(f"\n=== vanilla baseline ===")
    vanilla_correct = 0
    vanilla_outputs = []
    for i, r in enumerate(rows):
        prompt = PROMPT_FMT.format(q=r["question"])
        out = run_arm(model, tok, prompt, [], args.max_new, DEVICE)
        ok = is_correct(out, r["aliases"])
        vanilla_correct += int(ok)
        vanilla_outputs.append((r, out, ok))
        if (i + 1) % 20 == 0:
            print(f"  [{i+1}/{len(rows)}] running acc {vanilla_correct/(i+1):.2%}")
    vanilla_acc = vanilla_correct / len(rows)
    print(f"  VANILLA accuracy: {vanilla_acc:.2%} ({vanilla_correct}/{len(rows)})  elapsed {time.time()-t0:.0f}s")

    # Per-config steered accuracy
    results = {}
    results["vanilla"] = {"accuracy": vanilla_acc, "n": len(rows), "n_correct": vanilla_correct}
    for dim, direction, alpha in configs:
        cfg_key = f"{dim}__{direction}__a{alpha}"
        # Convention: high=push-formal=ADD; make_dense_hook subtracts so negate
        signed_a = -alpha if direction == "high" else alpha
        v_tone = tone_vecs[dim]
        print(f"\n=== {cfg_key} ===")
        n_correct = 0
        cfg_outs = []
        for i, r in enumerate(rows):
            prompt = PROMPT_FMT.format(q=r["question"])
            out = run_arm(model, tok, prompt,
                            [(tone_layer_mod, make_dense_hook(v_tone, signed_a))],
                            args.max_new, DEVICE)
            ok = is_correct(out, r["aliases"])
            n_correct += int(ok)
            cfg_outs.append((r, out, ok))
            if (i + 1) % 20 == 0:
                print(f"  [{i+1}/{len(rows)}] running acc {n_correct/(i+1):.2%}")
        acc = n_correct / len(rows)
        delta = acc - vanilla_acc
        print(f"  {cfg_key} accuracy: {acc:.2%} ({n_correct}/{len(rows)})  Δ vs vanilla: {delta:+.2%}  elapsed {time.time()-t0:.0f}s")
        results[cfg_key] = {"accuracy": acc, "n": len(rows), "n_correct": n_correct,
                              "delta_vs_vanilla": delta}

    # Render — suffix with layer for non-1B aliases so cross-model files don't collide
    layer_tag = "" if ALIAS == "llama-3-2-1b" else f"__L{TONE_LAYER:02d}"
    out_md = ROOT / "results" / ALIAS / "eval" / f"rq3_capability_cost{layer_tag}.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json = ROOT / "results" / "outputs" / ALIAS / "eval" / f"rq3_capability_cost{layer_tag}.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# RQ3 capability cost — {ALIAS}",
        "",
        f"TriviaQA-on-people n={len(rows)} (substring match vs aliases). "
        f"Vanilla baseline + tone hook at L{TONE_LAYER} for the cleanest configurations "
        f"from the mid-tone diagnostic (comprehension-mode + gyafc_clean × mean-pool).",
        "",
        "Lit reference: arXiv:2602.04903 reports MMLU 66→46 (Δ=−20pp) on Llama-3-8B "
        "with strong Goodfire feature steering. We're measuring the analogous cost for "
        "our dense CAA tone steering.",
        "",
        "| config | accuracy | n_correct | Δ vs vanilla |",
        "|---|---:|---:|---:|",
        f"| **vanilla** | {results['vanilla']['accuracy']:.2%} | {results['vanilla']['n_correct']}/{len(rows)} | — |",
    ]
    for dim, direction, alpha in configs:
        k = f"{dim}__{direction}__a{alpha}"
        r = results[k]
        lines.append(f"| `{k}` | {r['accuracy']:.2%} | {r['n_correct']}/{len(rows)} | "
                     f"{r['delta_vs_vanilla']:+.2%} |")

    out_md.write_text("\n".join(lines) + "\n")
    out_json.write_text(json.dumps(results, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
