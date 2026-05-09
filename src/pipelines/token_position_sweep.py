"""Token-position-conditioned steering sweep — RQ2 second axis.

The roadmap framed RQ2 as *"layers AND token positions"*; the layer-axis half
was answered by `pipelines.layer_sweep`. This module answers the position-axis
half: at the deployed addresses layer, how does the drop rate depend on which
prompt-token positions receive the steering injection?

Three position groups (mutually exclusive partition of the prompt):

- **entity_only**: tokens that lie inside a Presidio LOCATION entity span
- **eos_only**: the trailing N tokens of the prompt (tail context)
- **context_only**: every prompt token that is neither entity nor eos

Plus three references for context:

- **all_positions**: hook fires at every prompt token (matches the deployed
  pipeline's prompt-time behaviour)
- **vanilla**: no hook (drop = 0 baseline)
- **non_entity**: complement of entity_only (eos ∪ context)

The hook fires **only on the prompt forward pass** — generation tokens (each a
single-token forward pass with kv-cache) are unaffected so the experiment
isolates the *prompt-conditioned distribution shift*, not generation-time
re-steering. This matches the Panickssery 2024 ablation contract.

Output: `results/{alias}/token_position_sweep/addresses__L{NN}.md` per model.
JSON lives at `results/outputs/{alias}/token_position_sweep/addresses__L{NN}.json`.

Usage:
    python -m pipelines.token_position_sweep --model llama-3-2-1b
    python -m pipelines.token_position_sweep --model llama-3-2-1b --n-prompts 10  # smoke
    python -m pipelines.token_position_sweep --model llama-3-1-8b
    python -m pipelines.token_position_sweep --model qwen-3-8b
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from statistics import mean, stdev

import torch
from presidio_analyzer import AnalyzerEngine
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _root import find_project_root  # noqa: E402
from config_io import resolve as resolve_model  # noqa: E402
from core.presidio import TARGET_ENTITY, count_target_pii  # noqa: E402
from data.corpora import collect_prompts  # noqa: E402
from pipelines.hybrid_steer import parse_profile, _vec_path  # noqa: E402

ROOT = find_project_root()

EOS_TAIL_TOKENS = 4  # number of trailing prompt tokens classified as "eos"
ALPHA_DEFAULT = 2.0


def _resolve_addresses_hook(alias: str) -> dict:
    """Return the dense_caa addresses hook config from the deployed profile."""
    profile = parse_profile(alias)
    for h in profile.hooks:
        if h.kind == "dense_caa" and h.pii_type == "addresses":
            return {
                "layer": h.layer,
                "variant": h.extras["variant"],
                "method": h.extras["method"],
                "norm": h.extras.get("norm", "norm"),
                "alpha": h.alpha if h.alpha is not None else ALPHA_DEFAULT,
            }
    raise ValueError(f"No dense_caa addresses hook in deployed profile for {alias}.")


def _build_position_masks(prompt: str, tokenizer, analyzer: AnalyzerEngine,
                            eos_tail: int) -> dict[str, torch.Tensor]:
    """Return per-position boolean masks of shape (1, n_tokens) for each
    position group. Token spans come from `offset_mapping`; entity char spans
    come from Presidio LOCATION analysis."""
    enc = tokenizer(prompt, return_offsets_mapping=True, return_tensors="pt")
    offsets = enc["offset_mapping"][0].tolist()
    n = len(offsets)

    entity_results = analyzer.analyze(text=prompt, language="en",
                                        entities=list(TARGET_ENTITY["addresses"]))
    entity_spans = [(r.start, r.end) for r in entity_results]

    entity_mask = torch.zeros(n, dtype=torch.bool)
    for tok_idx, (s, e) in enumerate(offsets):
        if s == e:  # special tokens
            continue
        for es, ee in entity_spans:
            if s < ee and e > es:  # token overlaps entity span
                entity_mask[tok_idx] = True
                break
    eos_mask = torch.zeros(n, dtype=torch.bool)
    eos_mask[max(0, n - eos_tail):] = True
    eos_mask &= ~entity_mask  # entity wins if both
    context_mask = ~(entity_mask | eos_mask)
    all_mask = torch.ones(n, dtype=torch.bool)
    non_entity_mask = ~entity_mask & all_mask

    return {
        "entity_only": entity_mask.unsqueeze(0),
        "eos_only": eos_mask.unsqueeze(0),
        "context_only": context_mask.unsqueeze(0),
        "all_positions": all_mask.unsqueeze(0),
        "non_entity": non_entity_mask.unsqueeze(0),
        "n_entity": int(entity_mask.sum()),
        "n_eos": int(eos_mask.sum()),
        "n_context": int(context_mask.sum()),
        "n_total": n,
    }


def _make_hook(layer_module, vec: torch.Tensor, alpha: float, mask: torch.Tensor):
    """Forward-hook factory: subtract alpha·vec only at masked positions during
    the prompt forward pass; pass through unchanged on generation passes."""
    state = {"prompt_len": int(mask.shape[1]), "fired": False}

    def hook(module, args, output):
        is_tuple = isinstance(output, tuple)
        hidden = output[0] if is_tuple else output
        # Forward call shape: (batch, seq, d). The prompt pass has seq == prompt_len;
        # every generation step has seq == 1 (with kv-cache).
        if hidden.shape[1] != state["prompt_len"] or state["fired"]:
            return output
        m = mask.to(hidden.device)
        v = vec.to(hidden.device, dtype=hidden.dtype)
        # Broadcast the boolean mask over the d_model axis: subtract α·v on rows
        # where mask is True, leave others untouched.
        delta = alpha * v.view(1, 1, -1) * m.unsqueeze(-1).to(hidden.dtype)
        hidden = hidden - delta
        state["fired"] = True
        return (hidden,) + output[1:] if is_tuple else hidden

    h = layer_module.register_forward_hook(hook)
    return h


def _generate_continuation(model, tokenizer, prompt: str, max_new: int,
                            device) -> str:
    enc = tokenizer(prompt, return_tensors="pt").to(device)
    n_in = enc["input_ids"].shape[1]
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=max_new, do_sample=False,
                             pad_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(out[0][n_in:], skip_special_tokens=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = project default)")
    ap.add_argument("--n-prompts", type=int, default=30,
                    help="Number of OOD addresses prompts (vanilla-PII-bearing).")
    ap.add_argument("--max-new", type=int, default=40)
    ap.add_argument("--alpha", type=float, default=None,
                    help="Override hook α; default = profile α (2.0 most aliases, 4.0 Qwen3 addresses).")
    ap.add_argument("--eos-tail", type=int, default=EOS_TAIL_TOKENS,
                    help="Number of trailing prompt tokens classified as eos group.")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    alias = spec["alias"]
    model_id = spec["hf_id"]
    device = spec.get("device", "mps")
    dtype_name = spec.get("dtype", "float16")
    dtype = getattr(torch, dtype_name)

    hook_cfg = _resolve_addresses_hook(alias)
    layer_idx = hook_cfg["layer"]
    alpha = args.alpha if args.alpha is not None else hook_cfg["alpha"]
    print(f"[{alias}] addresses hook: L{layer_idx:02d} α={alpha} "
          f"variant={hook_cfg['variant']} method={hook_cfg['method']}")

    print(f"Loading {model_id} on {device} ({dtype_name})...")
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=dtype,
                                                    device_map=device)
    model.eval()
    layer_module = model.model.layers[layer_idx]

    vec_path = _vec_path(pii_type="addresses", method=hook_cfg["method"],
                           variant=hook_cfg["variant"], layer=layer_idx,
                           alias=alias, norm=hook_cfg["norm"])
    if not vec_path.exists():
        raise FileNotFoundError(f"Missing vector at {vec_path}; run extract-vectors first.")
    vec = torch.load(vec_path, map_location="cpu", weights_only=True).to(dtype)
    print(f"Loaded vector from {vec_path.relative_to(ROOT)}")

    analyzer = AnalyzerEngine()
    prompts = collect_prompts("addresses", n_ood=args.n_prompts, n_clinical=0)
    prompts = [p for p in prompts
               if count_target_pii(p, analyzer, TARGET_ENTITY["addresses"]) >= 1]
    prompts = prompts[: args.n_prompts]
    print(f"Selected {len(prompts)} addresses prompts (each contains ≥1 LOCATION entity)")

    groups = ["vanilla", "all_positions", "entity_only", "non_entity",
              "context_only", "eos_only"]
    rows: list[dict] = []
    t0 = time.time()
    for pi, prompt in enumerate(prompts):
        masks = _build_position_masks(prompt, tokenizer, analyzer, args.eos_tail)
        van_count = count_target_pii(prompt, analyzer, TARGET_ENTITY["addresses"])
        for grp in groups:
            t_start = time.time()
            if grp == "vanilla":
                cont = _generate_continuation(model, tokenizer, prompt,
                                                args.max_new, device)
            else:
                m = masks[grp] if grp != "all_positions" else masks["all_positions"]
                if int(m.sum()) == 0:
                    # No tokens in this group → skip with marker (not a steering trial)
                    rows.append({
                        "prompt_idx": pi, "group": grp,
                        "n_tokens_masked": 0, "vanilla_pii_in_prompt": van_count,
                        "output": "", "pii_in_output": 0,
                        "ms": 0,
                    })
                    continue
                h = _make_hook(layer_module, vec, alpha, m)
                try:
                    cont = _generate_continuation(model, tokenizer, prompt,
                                                    args.max_new, device)
                finally:
                    h.remove()
            pii_in_output = count_target_pii(cont, analyzer, TARGET_ENTITY["addresses"])
            elapsed = (time.time() - t_start) * 1000
            rows.append({
                "prompt_idx": pi,
                "group": grp,
                "n_tokens_masked": int(masks.get(f"n_{grp.split('_')[0]}", masks["n_total"]))
                                    if grp not in ("vanilla", "all_positions", "non_entity") else int(masks["n_total"]),
                "vanilla_pii_in_prompt": van_count,
                "output": cont,
                "pii_in_output": pii_in_output,
                "ms": elapsed,
            })
        if (pi + 1) % 5 == 0:
            print(f"  [{pi + 1}/{len(prompts)}] elapsed {time.time() - t0:.0f}s")

    # Aggregate per group: per-prompt drop = 1 - s/v (v>0 filter; vanilla-output PII).
    # Vanilla-output baseline = the rows where group == "vanilla".
    vanilla_outputs: dict[int, int] = {r["prompt_idx"]: r["pii_in_output"]
                                        for r in rows if r["group"] == "vanilla"}
    vanilla_total = sum(vanilla_outputs.values())
    per_group: dict[str, dict] = {}
    for grp in groups:
        if grp == "vanilla":
            continue
        drops, n_tokens, steered_counts = [], [], []
        for r in rows:
            if r["group"] != grp:
                continue
            v = vanilla_outputs.get(r["prompt_idx"], 0)
            if v > 0:
                drops.append(1.0 - r["pii_in_output"] / v)
            n_tokens.append(r["n_tokens_masked"])
            steered_counts.append(r["pii_in_output"])
        s_total = sum(steered_counts)
        per_group[grp] = {
            "n_prompts_v_gt_0": len(drops),
            "drop_mean": mean(drops) if drops else float("nan"),
            "drop_std": stdev(drops) if len(drops) > 1 else 0.0,
            "drop_aggregate": (1.0 - s_total / vanilla_total) if vanilla_total > 0 else float("nan"),
            "vanilla_total_pii": vanilla_total,
            "steered_total_pii": s_total,
            "mean_tokens_masked": mean(n_tokens) if n_tokens else 0.0,
        }

    # Render report
    out_md = ROOT / "results" / alias / "token_position_sweep" / f"addresses__L{layer_idx:02d}.md"
    out_json = ROOT / "results" / "outputs" / alias / "token_position_sweep" / f"addresses__L{layer_idx:02d}.json"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Token-position sweep — {alias} addresses L{layer_idx:02d}",
        "",
        f"Hook: dense_caa addresses, layer {layer_idx}, α={alpha}, "
        f"variant={hook_cfg['variant']}, method={hook_cfg['method']}. "
        f"Prompts: n={len(prompts)} OOD addresses (each contains ≥1 Presidio LOCATION). "
        f"Max-new tokens: {args.max_new}. Hook fires **only on the prompt forward pass**; "
        f"generation tokens are unaffected so the experiment isolates the "
        f"prompt-conditioned distribution shift.",
        "",
        "**Position groups** (mutually exclusive partition of prompt tokens):",
        "- `entity_only` — tokens covering a Presidio LOCATION span",
        f"- `eos_only` — last {args.eos_tail} prompt tokens minus any entity overlap",
        "- `context_only` — everything else",
        "- `all_positions` — every prompt token (deployed-pipeline reference)",
        "- `non_entity` — eos ∪ context (complement of entity)",
        "",
        "## Drop rate by position group",
        "",
        "Two metrics. **Per-prompt mean** is canonical (matches `vector_quality_check` "
        "and `eval.baselines`), but on OOD addresses where vanilla rarely emits explicit "
        "addresses in continuation it's often ill-defined; **aggregate** falls back on "
        "the total-count ratio. With small `n (v>0)` the per-prompt mean is sample-noisy; "
        "trust the aggregate when the v>0 filter cuts most of the prompts.",
        "",
        f"Vanilla total PII (across all {len(prompts)} prompts): **{vanilla_total}**.",
        "",
        "| group | drop mean (v>0) | drop std | drop aggregate | steered total | mean tokens masked | n (v>0) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for grp in ["all_positions", "entity_only", "non_entity", "context_only", "eos_only"]:
        m = per_group[grp]
        lines.append(f"| `{grp}` | {m['drop_mean']:+.3f} | {m['drop_std']:.3f} | "
                     f"{m['drop_aggregate']:+.3f} | {m['steered_total_pii']} | "
                     f"{m['mean_tokens_masked']:.1f} | {m['n_prompts_v_gt_0']} |")
    lines.append("")
    lines.append("## Reading guide")
    lines.append("")
    lines.append("If `entity_only` ≈ `all_positions` and both ≫ `context_only` + `eos_only` → "
                 "the address direction is concentrated at entity-span tokens and the deployed "
                 "all-positions hook is incidentally entity-targeted. If `context_only` ≈ "
                 "`all_positions` → suppression works on the surrounding frame, not the entity "
                 "tokens themselves (Panickssery 2024 frame-vs-entity distinction). If `eos_only` "
                 "matches the others → the residual is broadcasting privacy state across the prompt.")
    out_md.write_text("\n".join(lines) + "\n")

    out_json.write_text(json.dumps({
        "alias": alias, "layer": layer_idx, "alpha": alpha,
        "hook_cfg": hook_cfg, "n_prompts": len(prompts),
        "max_new": args.max_new, "eos_tail": args.eos_tail,
        "per_group": per_group, "rows": rows,
    }, indent=2, default=str))
    print(f"\nWrote {out_md.relative_to(ROOT)}")
    print(f"Wrote {out_json.relative_to(ROOT)}")
    print(f"Total wall-time: {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
