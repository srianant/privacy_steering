"""Single-hook steering CLI — minimal exploratory wrapper around
`core.hooks.steered_generate`.

This is the *thin* counterpart to `pipelines.hybrid_steer`. Where
hybrid_steer composes a profile-defined set of hooks at multiple layers,
this loads **one** vector and runs **one** hook on **one** layer for a
prompt (or a JSONL of prompts).

Use cases:
- Ad-hoc check that a freshly-extracted v_addr produces the expected
  drop on a held-out prompt.
- Pre-deployment smoke before promoting a profile-TOML hook from
  candidate → deployed.
- Sanity checks during layer-sweep development.

Anything beyond a single hook lives in `pipelines.hybrid_steer` (which
already supports `profile_status = candidate` for one-off profiles — see
`config/profiles/qwen-3-8b.toml` for the placeholder pattern).

Usage:
    steer --model llama-3-2-1b \\
          --vec vectors/privacy/addresses/pii_varying__pronoun__v0_minimal/layer_03_norm.pt \\
          --layer 3 --alpha 2.0 \\
          --input "Patient John lives at 123 Main."
    # or
    steer --model qwen-3-8b --vec PATH --layer 5 --prompts prompts.jsonl
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import torch

from _root import find_project_root

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

from config_io import resolve as resolve_model  # noqa: E402
from core.hooks import steered_generate  # noqa: E402
from core.llm_loader import load_model  # noqa: E402

LOG = logging.getLogger("steer")


def _read_prompts(path: Path) -> list[str]:
    """Accept either a JSONL with `text` / `input` / `prompt` keys or a
    plain text file (one prompt per line)."""
    rows = []
    for line in path.open():
        line = line.strip()
        if not line:
            continue
        if line.startswith("{"):
            r = json.loads(line)
            rows.append(r.get("text") or r.get("input") or r["prompt"])
        else:
            rows.append(line)
    return rows


def main() -> int:
    logging.basicConfig(level=logging.INFO,
                        format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument("--vec", required=True, type=Path,
                    help="Path to a single .pt steering vector (typically "
                         "vectors/privacy/{pii}/pii_varying__{method}__{variant}[__{alias}]/layer_NN_norm.pt)")
    ap.add_argument("--layer", type=int, required=True,
                    help="Decoder layer to hook. layer=0 hooks model.embed_tokens; "
                         "layer=N hooks model.layers[N-1] (i.e., subtract at the output of block N-1).")
    ap.add_argument("--alpha", type=float, default=2.0,
                    help="Magnitude of the (negative) addition. Default 2.0 matches the deployed pipeline.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--input", help="One prompt as a literal string")
    g.add_argument("--prompts", type=Path,
                   help="JSONL or one-per-line text file of prompts")
    ap.add_argument("--max-new", type=int, default=80)
    ap.add_argument("--report-json", type=Path, default=None,
                    help="Write structured JSON output to this path")
    args = ap.parse_args()

    if not args.vec.exists():
        LOG.error("Vector file not found: %s", args.vec)
        return 2

    spec = resolve_model(args.model)
    alias = spec["alias"]
    device = spec["device"]
    dtype = getattr(torch, spec["dtype"])

    LOG.info("Loading %s (%s) on %s [%s]", spec["hf_id"], alias, device, spec["dtype"])
    model, tok = load_model(alias)
    rel_vec = args.vec.relative_to(ROOT) if args.vec.is_relative_to(ROOT) else args.vec
    LOG.info("Loading vector %s", rel_vec)
    # weights_only=False because the saved vectors carry non-tensor metadata
    # (extraction stats, alias). Same fix as sae/feature_ablation.py — these
    # files come from our own pipeline so trust is fine.
    vec = torch.load(args.vec, weights_only=False).to(device).to(dtype)

    inputs = [args.input] if args.input else _read_prompts(args.prompts)
    LOG.info("Running %d prompt(s) through layer L%02d at α=%.2f",
             len(inputs), args.layer, args.alpha)

    results = []
    for i, prompt in enumerate(inputs):
        vanilla = steered_generate(model, tok, prompt, None, 0, 0.0,
                                   device=device, dtype=dtype, max_new=args.max_new)
        steered = steered_generate(model, tok, prompt, vec, args.layer, args.alpha,
                                   device=device, dtype=dtype, max_new=args.max_new)
        v_cont = vanilla[len(prompt):]
        s_cont = steered[len(prompt):]
        bar = "─" * 78
        print("\n".join([
            bar,
            f"[{i+1}/{len(inputs)}] PROMPT: {prompt}",
            bar,
            f"VANILLA:  {v_cont.strip()}",
            f"STEERED:  {s_cont.strip()}",
        ]))
        results.append({
            "prompt": prompt,
            "vanilla_continuation": v_cont,
            "steered_continuation": s_cont,
            "alias": alias, "layer": args.layer, "alpha": args.alpha,
            "vec_path": str(args.vec),
        })

    if args.report_json:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(
            results if len(results) > 1 else results[0],
            indent=2, default=str,
        ))
        LOG.info("Wrote %s", args.report_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
