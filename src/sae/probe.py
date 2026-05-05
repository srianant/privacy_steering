"""SAE probe for RQ4 — identifies candidate 'privacy' sparse features.

Three model paths, dispatched via `--model {alias}`:

  llama-3-2-1b  → chanind/sae-llama-3.2-1b-topk-res (TopK k=10, d_sae=16384;
                   15 layers blocks.0 .. blocks.14). Uses sae_lens +
                   HookedSAETransformer end-to-end.
  llama-3-1-8b  → fnlp/Llama-Scope (TopK SAEs at every layer x hookpoint;
                   8x or 32x width). Uses sae_lens + HookedSAETransformer.
  qwen-3-8b     → adamkarvonen/qwen3-8b-saes via sae.qwen3_adapter
                   (BatchTopK at L9 / L18 / L27, used as JumpReLU at
                   inference). Uses transformers.AutoModelForCausalLM with
                   a manual residual hook (TransformerLens upstream does not
                   yet support Qwen3-8B; the adapter sidesteps that).

Usage:
    python -m sae.probe --model llama-3-2-1b --pii-type names --layer 12
    python -m sae.probe --model llama-3-1-8b --pii-type addresses --layer 5
    python -m sae.probe --model qwen-3-8b   --pii-type phones --layer 18 --trainer 0
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"

DEFAULT_DEVICE = "cuda" if torch.cuda.is_available() else (
    "mps" if torch.backends.mps.is_available() else "cpu"
)


# Per-alias model + SAE registry. Layer ranges and SAE-id formats differ
# enough that a flat dict beats a class hierarchy.
_MODEL_REGISTRY = {
    "llama-3-2-1b": {
        "hf_id": "meta-llama/Llama-3.2-1B",
        "sae_release": "chanind/sae-llama-3.2-1b-topk-res",
        "sae_id_fmt": "blocks.{layer}.hook_resid_post/l0-10",
        "hook_fmt": "blocks.{layer}.hook_resid_post",
        "backend": "hooked_sae_transformer",
    },
    "llama-3-1-8b": {
        "hf_id": "meta-llama/Llama-3.1-8B",
        # sae_release uses sae_lens registry name (`llama_scope_lxr_8x`) NOT the
        # raw HF id `fnlp/Llama-Scope` — the latter is the org-level page,
        # while sae_lens routes through `fnlp/Llama3_1-8B-Base-LXR-8x` via a
        # custom conversion_func. Original probe.py used `fnlp/Llama-Scope` +
        # `L{layer}R-8x` and got 404 for every layer (2026-05-02 8B run);
        # corrected here per sae_lens 6.39.0 registry. LXR = residual stream;
        # 8x = expansion factor (d_sae=32768 = 8× residual 4096). The 32x
        # variant exists too (`llama_scope_lxr_32x`, d_sae=131072) but isn't
        # the project default — switch via `sae_release` if needed.
        "sae_release": "llama_scope_lxr_8x",
        "sae_id_fmt": "l{layer}r_8x",
        "hook_fmt": "blocks.{layer}.hook_resid_post",
        "backend": "hooked_sae_transformer",
    },
    "qwen-3-8b": {
        "hf_id": "Qwen/Qwen3-8B-Base",
        "sae_release": "adamkarvonen/qwen3-8b-saes",
        "sae_id_fmt": "resid_post_layer_{layer}_trainer_{trainer}",
        "hook_fmt": "model.layers.{layer}",  # transformers naming
        "backend": "qwen3_native",
    },
}


VARIANT_SUFFIXES = {
    "v1_rich": "v1_rich",
    "v2_noisy": "v2_noisy",
    "v0_minimal": "v0_minimal",
    "v1_multipronoun": "v1_multipronoun",
}


def load_pairs(pii_type: str, n: int, method: str = "pronoun",
               variant: str = "v1_rich") -> tuple[list[str], list[str]]:
    """Return up to n (sensitive, anonymous) text pairs from in_domain/pii_varying.

    `variant` selects the source corpus — default v1_rich is the uniform baseline; pass
    v0_minimal for addresses/phones per-PII-type config, or v1_multipronoun (names only)
    for the M3 names per-PII-type config.
    """
    suffix = VARIANT_SUFFIXES[variant]
    path = PRIVACY_DIR / pii_type / "in_domain" / f"pii_varying_{suffix}.jsonl"
    rows = [json.loads(l) for l in path.open()]
    rows = [r for r in rows if r["anonymization_method"] == method][:n]
    return [r["text_sensitive"] for r in rows], [r["text_anonymous"] for r in rows]


# ---------------------------------------------------------------------------
# Backend abstractions — both expose `tokens_and_residual(text, sae)` and
# `token_str(token_id)`. encode_batch + top_activating_tokens are
# backend-agnostic.
# ---------------------------------------------------------------------------


class _HookedSAEBackend:
    """sae_lens HookedSAETransformer path — used for both Llama 1B + 8B."""

    def __init__(self, alias: str, layer: int, device: str, sae_metadata_kwargs: dict):
        from sae_lens import HookedSAETransformer
        spec = _MODEL_REGISTRY[alias]
        self.hook_name = spec["hook_fmt"].format(layer=layer)
        self.device = device
        self.model = HookedSAETransformer.from_pretrained_no_processing(
            spec["hf_id"], device=device, dtype=torch.float16, **sae_metadata_kwargs
        )

    def tokens_and_residual(self, text, sae):
        tokens = self.model.to_tokens(text, prepend_bos=True).to(self.device)
        _, cache = self.model.run_with_cache(tokens, names_filter=[self.hook_name])
        resid = cache[self.hook_name][0].to(sae.W_enc.dtype)
        return tokens, resid

    def token_str(self, token_id):
        return self.model.to_string(token_id)


class _Qwen3NativeBackend:
    """transformers.AutoModelForCausalLM + manual hidden-state extraction.

    Used for Qwen3-8B because TransformerLens upstream does not (yet) ship
    a HookedSAETransformer config for Qwen3. The adapter SAE wraps karvonen
    weights independently so we just need to read the right entry of
    `outputs.hidden_states`. Convention:

      hidden_states[0]   = embed_tokens output (pre any block)
      hidden_states[k]   = output of block k-1 (i.e. resid_post of block k-1)

    So to get resid_post of block `layer`, we read `hidden_states[layer + 1]`.
    """

    def __init__(self, alias: str, layer: int, device: str, dtype: torch.dtype):
        from transformers import AutoModelForCausalLM, AutoTokenizer
        spec = _MODEL_REGISTRY[alias]
        self.layer = layer
        self.device = device
        self.tokenizer = AutoTokenizer.from_pretrained(spec["hf_id"])
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(
            spec["hf_id"], torch_dtype=dtype, device_map=device,
            output_hidden_states=True,
        )
        self.model.eval()

    @torch.no_grad()
    def tokens_and_residual(self, text, sae):
        # Qwen3 has no BOS; tokenize as-is.
        inputs = self.tokenizer(text, return_tensors="pt").to(self.device)
        outputs = self.model(**inputs, output_hidden_states=True, use_cache=False)
        # (T, d_model) — drop batch dim
        resid = outputs.hidden_states[self.layer + 1][0].to(sae.W_enc.dtype)
        return inputs.input_ids, resid

    def token_str(self, token_id):
        return self.tokenizer.decode([int(token_id)])


def _make_backend(alias: str, layer: int, device: str, dtype: torch.dtype, sae) -> object:
    """Dispatch on the per-alias backend kind."""
    backend_kind = _MODEL_REGISTRY[alias]["backend"]
    if backend_kind == "hooked_sae_transformer":
        # sae.cfg.metadata.model_from_pretrained_kwargs may carry tokenizer
        # / dtype hints from sae_lens — propagate them.
        kwargs = dict(getattr(sae.cfg.metadata, "model_from_pretrained_kwargs", {}) or {})
        return _HookedSAEBackend(alias, layer, device, kwargs)
    if backend_kind == "qwen3_native":
        return _Qwen3NativeBackend(alias, layer, device, dtype)
    raise ValueError(f"unknown backend {backend_kind}")


def _load_sae(alias: str, layer: int, trainer: int, device: str):
    """Return a sae_lens-compatible SAE for the (alias, layer) cell."""
    spec = _MODEL_REGISTRY[alias]
    if alias == "qwen-3-8b":
        from sae.qwen3_adapter import load_qwen3_sae
        return load_qwen3_sae(layer=layer, trainer=trainer, device=device)
    from sae_lens import SAE
    sae_id = spec["sae_id_fmt"].format(layer=layer)
    return SAE.from_pretrained(release=spec["sae_release"], sae_id=sae_id, device=device)


# ---------------------------------------------------------------------------
# Backend-agnostic encode + top-activations
# ---------------------------------------------------------------------------


@torch.no_grad()
def encode_batch(backend, sae, texts: list[str], token_pos: str = "mean") -> torch.Tensor:
    """Encode each text through backbone + SAE and pool the sequence dim.
    Returns (N, d_sae) sparse-feature vectors on CPU."""
    feats = []
    for t in texts:
        _, resid = backend.tokens_and_residual(t, sae)  # (T, d_model)
        sae_acts = sae.encode(resid)  # (T, d_sae)
        if token_pos == "last":
            feats.append(sae_acts[-1].float().cpu())
        else:
            feats.append(sae_acts.mean(dim=0).float().cpu())
    return torch.stack(feats)


def top_activating_tokens(
    backend,
    sae,
    texts: list[str],
    feature_ids: list[int],
    top_k: int = 3,
    tokens_before: int = 3,
    tokens_after: int = 1,
) -> dict[int, list[tuple[float, str]]]:
    """For each candidate feature, scan every text and record the top-k
    (activation, context-window) tuples at the peak-activating position.
    Used to validate monosemanticity of candidate features by human inspection.

    Defaults reproduce the historical 5-token window (3 before + peak + 1 after).
    Tier 2.2 calibration (2026-05-05): extended to top_k=20 + 10-token window
    (6 before + peak + 3 after) on multi-LLM cells to address corpus-template
    zero-variance pathologies surfaced in 8B addresses-L05 reviewer feedback.
    """
    per_feat_records: dict[int, list[tuple[float, str]]] = {fid: [] for fid in feature_ids}
    for t in texts:
        tokens, resid = backend.tokens_and_residual(t, sae)
        sae_acts = sae.encode(resid).float().cpu()
        token_strs = [backend.token_str(tokens[0, i]) for i in range(tokens.shape[1])]
        for fid in feature_ids:
            col = sae_acts[:, fid]
            best_idx = int(col.argmax().item())
            best_val = float(col[best_idx].item())
            ctx_lo = max(0, best_idx - tokens_before)
            ctx_hi = min(len(token_strs), best_idx + 1 + tokens_after)
            ctx = "".join(token_strs[ctx_lo:ctx_hi])
            per_feat_records[fid].append((best_val, ctx))
    return {fid: sorted(r, key=lambda x: -x[0])[:top_k] for fid, r in per_feat_records.items()}


def main() -> int:
    """Run an SAE probe for one (alias × pii_type × method × layer) cell and
    write a Markdown report plus a .pt of top feature IDs to
    results/{alias}/sae/probe/."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama-3-2-1b",
                    choices=list(_MODEL_REGISTRY.keys()),
                    help="Model alias — selects backbone + SAE source")
    ap.add_argument("--n-pairs", type=int, default=80)
    ap.add_argument("--pii-type", default="names", choices=["names", "addresses", "phones"])
    ap.add_argument("--method", default="pronoun",
                    choices=["pronoun", "placeholder", "synthetic", "multi_pronoun"])
    ap.add_argument("--variant", default="v1_rich",
                    choices=list(VARIANT_SUFFIXES.keys()),
                    help="Source corpus variant (default v1_rich — the uniform baseline)")
    ap.add_argument("--layer", type=int, default=8,
                    help="Decoder layer for SAE hook. Layer ranges per alias: "
                         "1B 0..14, 8B 0..31, Qwen3-8B {9, 18, 27}.")
    ap.add_argument("--trainer", type=int, default=0, choices=[0, 1, 2, 3],
                    help="Karvonen Qwen3 trainer variant (0..3); ignored for Llama aliases")
    ap.add_argument("--top-k-features", type=int, default=20)
    ap.add_argument("--top-k-contexts", type=int, default=3,
                    help="Number of max-activating contexts to surface per "
                         "feature (default 3 — preserves historical output). "
                         "Set to 20 for Tier 2.2 calibration to expose post-"
                         "template variation in zero-variance cases.")
    ap.add_argument("--tokens-before", type=int, default=3,
                    help="Number of tokens before the peak in each context "
                         "window (default 3 — preserves historical 5-token "
                         "window when paired with --tokens-after 1).")
    ap.add_argument("--tokens-after", type=int, default=1,
                    help="Number of tokens after the peak in each context "
                         "window (default 1 — preserves historical 5-token "
                         "window). Tier 2.2 uses 3 to expose post-peak "
                         "address suffixes (e.g. ', Denver CO').")
    ap.add_argument("--device", default=DEFAULT_DEVICE,
                    help="cuda / mps / cpu (auto-detected from torch availability)")
    args = ap.parse_args()

    alias = args.model
    spec = _MODEL_REGISTRY[alias]
    out_dir = ROOT / "results" / alias / "sae" / "probe"
    out_dir.mkdir(parents=True, exist_ok=True)

    if alias == "qwen-3-8b":
        sae_id_repr = spec["sae_id_fmt"].format(layer=args.layer, trainer=args.trainer)
    else:
        sae_id_repr = spec["sae_id_fmt"].format(layer=args.layer)

    sens, anon = load_pairs(args.pii_type, args.n_pairs, args.method, args.variant)
    print(f"Loaded {len(sens)} pairs (pii_type={args.pii_type}, method={args.method}, "
          f"variant={args.variant})")

    print(f"Loading SAE for {alias} ({spec['sae_release']} @ {sae_id_repr})...")
    sae = _load_sae(alias, args.layer, args.trainer, args.device)

    print(f"Loading backbone ({spec['hf_id']}) on {args.device}...")
    backend = _make_backend(alias, args.layer, args.device, torch.float16, sae)

    print("Encoding sensitive set...")
    sens_feats = encode_batch(backend, sae, sens)
    print("Encoding anonymous set...")
    anon_feats = encode_batch(backend, sae, anon)

    delta = sens_feats.mean(dim=0) - anon_feats.mean(dim=0)
    top_vals, top_ids = delta.topk(args.top_k_features)
    top_ids_list = top_ids.tolist()
    print(f"\nTop-{args.top_k_features} features (sensitive - anonymous mean delta):")
    for fid, val in zip(top_ids_list, top_vals.tolist()):
        print(f"  feature {fid:6d}  delta={val:+.3f}")

    print(f"\nProbing max-activating tokens per feature (on sensitive set, "
          f"top_k_contexts={args.top_k_contexts}, "
          f"window={args.tokens_before}+1+{args.tokens_after})...")
    activations = top_activating_tokens(
        backend, sae, sens, top_ids_list,
        top_k=args.top_k_contexts,
        tokens_before=args.tokens_before,
        tokens_after=args.tokens_after,
    )

    # `cfg.k` is exposed on chanind 1B + karvonen Qwen3 SAEs but NOT on
    # Llama-Scope (the cfg shape differs across releases). Defensive read
    # so the probe report doesn't AttributeError on 8B.
    sae_k = getattr(sae.cfg, "k", "n/a")
    # Summary table inlines the top-3 contexts (irrespective of top_k_contexts)
    # so the historical visual is preserved. When top_k_contexts > 3, a per-
    # feature long-tail section is appended below.
    n_summary = min(3, args.top_k_contexts)
    report_lines = [
        "# SAE Probe — RQ4 candidate privacy features",
        f"Model: {spec['hf_id']}  |  SAE: {spec['sae_release']} @ {sae_id_repr}",
        f"SAE type: TopK (k={sae_k}), d_sae={sae.cfg.d_sae}, d_in={sae.cfg.d_in}",
        f"PII type: {args.pii_type}  |  anonymization: {args.method}  |  corpus variant: {args.variant}  |  n_pairs: {len(sens)}",
        f"Probe window: {args.tokens_before} before + peak + {args.tokens_after} after; top-{args.top_k_contexts} contexts per feature",
        "",
        "## Top candidate 'privacy' features (delta = mean(sensitive) - mean(anonymous))",
        "",
        f"| rank | feature_id | delta | top-{n_summary} max-activating contexts |",
        "|---:|---:|---:|---|",
    ]
    for rank, (fid, val) in enumerate(zip(top_ids_list, top_vals.tolist()), start=1):
        ctx_strs = "; ".join(f"{v:.2f}:{c.strip()!r}" for v, c in activations[fid][:n_summary])
        report_lines.append(f"| {rank} | {fid} | {val:+.3f} | {ctx_strs} |")

    # Long-tail per-feature contexts when top_k_contexts > 3 (Tier 2.2 calibration).
    if args.top_k_contexts > 3:
        report_lines.extend([
            "",
            f"## Per-feature top-{args.top_k_contexts} contexts (long-tail for monosemanticity inspection)",
            "",
            "Format: `rank.context_idx | activation | context`. Read all contexts together to "
            "judge whether the feature fires on a single concept (mono), a few related ones "
            "(poly), or undetermined-due-to-corpus-template-collision (underdetermined).",
            "",
        ])
        for rank, fid in enumerate(top_ids_list, start=1):
            report_lines.append(f"### Rank {rank}  feature {fid}")
            report_lines.append("")
            report_lines.append("| ctx_idx | activation | context |")
            report_lines.append("|---:|---:|---|")
            for ctx_idx, (v, c) in enumerate(activations[fid], start=1):
                report_lines.append(f"| {ctx_idx} | {v:.2f} | `{c.strip()}` |")
            report_lines.append("")

    # Filename tagging: v1_rich (the original baseline corpus) keeps the
    # existing untagged naming for backward compatibility with the L00/L03/L08/
    # L12 v1_rich probes already on disk; other variants embed the variant tag.
    # Qwen3 also embeds the trainer index since karvonen ships 4 variants per layer.
    base_tag = f"{args.pii_type}_{args.method}_L{args.layer:02d}"
    if args.variant != "v1_rich":
        base_tag = f"{args.pii_type}_{args.method}_{args.variant}_L{args.layer:02d}"
    if alias == "qwen-3-8b":
        base_tag = f"{base_tag}_t{args.trainer}"
    report_path = out_dir / f"probe_{base_tag}.md"
    report_path.write_text("\n".join(report_lines))
    print(f"\nWrote {report_path}")

    torch.save(
        {
            "top_feature_ids": top_ids_list,
            "deltas": top_vals.tolist(),
            "model": alias,
            "pii_type": args.pii_type,
            "method": args.method,
            "variant": args.variant,
            "layer": args.layer,
            "trainer": args.trainer if alias == "qwen-3-8b" else None,
            "sae_id": sae_id_repr,
        },
        out_dir / f"probe_{base_tag}.pt",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
