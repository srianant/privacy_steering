"""SAE feature-level ablation — surgical residual subtraction.

Given a loaded SAE, a list of feature IDs, and a residual stream activation,
remove only the contribution of the targeted features without re-encoding /
re-decoding the entire activation. Leaves all other SAE features and the
SAE's reconstruction error untouched.

Math:
    sae_feats   = sae.encode(x)                        # (..., d_sae)
    contrib     = sae_feats[..., feat_ids] @ W_dec[feat_ids]
                                                       # (..., d_model)
    x_clean     = x - contrib

This is preferred over `x = x - alpha * sae.decode(sae.encode(x))[feat_only]`
because it does not amplify the SAE's reconstruction error (the SAE is lossy;
re-encoding then decoding everything would shift unrelated features).

Used by:
- `pipelines.hybrid_steer` for the L12 phones-SAE-ablation hook in the
  deployed 1B steering profile.
- `sae-feature-ablation --model {alias}` CLI (added 2026-05-04) — runs an
  end-to-end OOD ablation experiment per PII type at the profile-deployed
  SAE layer. Produces results/{alias}/sae/feature_ablation.md.
"""

from __future__ import annotations

import torch


def ablate_features(
    x: torch.Tensor,
    sae,
    feat_ids: torch.Tensor,
    W_dec_features: torch.Tensor | None = None,
) -> torch.Tensor:
    """Subtract the SAE-decoded contribution of `feat_ids` from `x`.

    Parameters
    ----------
    x : (..., d_model) tensor (typically the residual stream at one layer)
    sae : a loaded sae_lens.SAE instance with .encode() and .W_dec
    feat_ids : (k,) integer tensor of SAE feature indices to ablate
    W_dec_features : optional (k, d_model) cached slice of sae.W_dec[feat_ids].
        Pass this in hot loops (e.g., a forward hook) to avoid re-slicing the
        decoder weight on every call.

    Returns
    -------
    A tensor with the same shape and device as `x` with the targeted features'
    contribution removed.
    """
    if W_dec_features is None:
        W_dec_features = sae.W_dec[feat_ids]

    # Cast x into the SAE's compute dtype, do the math, cast back at the call
    # site if needed. We keep the cast-back logic out of this helper so the
    # caller controls the final dtype (different hosts use different dtypes
    # in the residual stream vs. SAE).
    sae_feats = sae.encode(x)
    # Shapes: sae_feats (..., d_sae); slice (..., k); W_dec_features (k, d_model)
    contrib = sae_feats[..., feat_ids] @ W_dec_features
    return x - contrib


def load_top_features(probe_path, top_k: int, device: str = "mps") -> torch.Tensor:
    """Load `top_k` feature IDs from a Phase-3 SAE probe artifact.

    The probe artifact is a torch.save'd dict with key `top_feature_ids`
    (list[int] sorted by descending feature contribution to the PII concept).
    `pipelines.hybrid_steer` calls this once at startup, then passes the
    returned tensor + cached W_dec slice into `ablate_features` on every
    forward hook.
    """
    from pathlib import Path

    p = Path(probe_path)
    if not p.exists():
        raise FileNotFoundError(
            f"Missing SAE probe artifact: {p}. Run sae_probe.py first."
        )
    # weights_only=False because probe artifacts contain a Python dict with
    # non-tensor metadata (max_act_contexts is a list[str]); newer torch
    # (≥2.6) defaulted weights_only to True which fails on UnpicklingError.
    # Probe files come from our own pipeline so trust is fine.
    probe = torch.load(p, weights_only=False)
    ids = probe["top_feature_ids"][:top_k]
    return torch.tensor(ids, device=device, dtype=torch.long)


# ---------------------------------------------------------------------------
# CLI — sae-feature-ablation --model {alias}
# ---------------------------------------------------------------------------
# Added 2026-05-04 to close Tier 1.3. Reuses sae.probe's _MODEL_REGISTRY for
# the per-alias SAE loader dispatch (chanind on 1B, Llama-Scope on 8B,
# qwen3_adapter on Qwen3). For each PII × top_k cell, computes vanilla OOD
# drop vs SAE-ablated drop and writes a comparison table.

def main() -> int:
    import argparse
    import contextlib
    import logging
    from pathlib import Path
    from statistics import mean

    from transformers import AutoModelForCausalLM, AutoTokenizer
    from presidio_analyzer import AnalyzerEngine

    from _root import find_project_root
    from config_io import resolve as resolve_model
    from data.corpora import collect_prompts
    from core.presidio import count_target_pii
    from core.hooks import steered_generate
    from sae.probe import _load_sae

    ROOT = find_project_root()

    log = logging.getLogger("sae_feature_ablation")
    logging.basicConfig(level=logging.INFO,
                        format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")

    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml")
    ap.add_argument("--top-k", type=int, default=10,
                    help="Top-k SAE features to ablate (default 10).")
    ap.add_argument("--n-prompts", type=int, default=20,
                    help="Number of OOD prompts per PII type (default 20).")
    ap.add_argument("--trainer", type=int, default=0, choices=[0, 1, 2, 3],
                    help="Karvonen Qwen3 trainer index (0..3); ignored for Llama aliases.")
    ap.add_argument("--max-new", type=int, default=40,
                    help="Max new tokens for the OOD generation passes (default 40).")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    alias = spec["alias"]
    hf_id = spec["hf_id"]
    device = spec.get("device", "mps")
    dtype = getattr(torch, spec.get("dtype", "float16"))

    log.info("alias=%s  hf_id=%s  device=%s  top_k=%d  n_prompts=%d",
             alias, hf_id, device, args.top_k, args.n_prompts)

    # Load steering profile to know which (PII, layer) cells to ablate at.
    from pipelines.hybrid_steer import load_profile
    profile = load_profile(alias)
    pii_layers: dict[str, int] = {}
    for hook in profile["hooks"]:
        if hook["kind"] == "dense_caa":
            pii_layers[hook["pii_type"]] = int(hook["layer"])

    # Load model + tokenizer (used for vanilla + ablation forward passes).
    log.info("Loading %s...", hf_id)
    tok = AutoTokenizer.from_pretrained(hf_id)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(hf_id, torch_dtype=dtype, device_map=device)
    model.eval()

    # Probe artifact path follows sae.probe's convention:
    #   results/{alias}/sae/probe/probe_{pii}_pronoun_L{NN}.pt    (1B / 8B Llama-Scope)
    #   results/{alias}/sae/probe/probe_{pii}_pronoun_L{NN}_t0.md (Qwen3 adapter, trainer 0)
    # The `t0` suffix only applies to Qwen3; we glob to handle either.
    probe_dir = ROOT / "results" / alias / "sae" / "probe"

    analyzer = AnalyzerEngine()
    target_entities_per_pii = {
        "addresses": {"LOCATION"},
        "names": {"PERSON"},
        "phones": {"PHONE_NUMBER"},
    }

    rows: list[dict] = []
    for pii_type in ("addresses", "names", "phones"):
        layer = pii_layers.get(pii_type)
        if layer is None:
            log.warning("No %s hook in steering profile — skipping", pii_type)
            continue

        # Find the probe artifact at the profile layer (or nearest available
        # layer for Qwen3 where SAEs only exist at L09/L18/L27). For Qwen3 we
        # prefer the trainer-matching artifact (suffix `_t{trainer}`) so we
        # don't accidentally pair a t0 probe with a non-t0 SAE.
        if alias == "qwen-3-8b":
            candidate_glob = list(
                probe_dir.glob(f"probe_{pii_type}_*_L{layer:02d}_t{args.trainer}.pt")
            )
        else:
            candidate_glob = list(probe_dir.glob(f"probe_{pii_type}_*_L{layer:02d}*.pt"))
        if not candidate_glob:
            log.warning("No probe artifact for %s L%02d at %s — skipping",
                        pii_type, layer, probe_dir)
            rows.append({
                "pii_type": pii_type,
                "layer": layer,
                "status": "probe-missing",
                "vanilla_total": None,
                "vanilla_drop": None,
                "ablated_total": None,
                "ablated_drop": None,
                "delta": None,
                "top_k_features": [],
                "n_prompts": 0,
            })
            continue

        probe_path = candidate_glob[0]
        log.info("[%s L%02d] probe=%s top_k=%d",
                 pii_type, layer, probe_path.name, args.top_k)
        feat_ids = load_top_features(probe_path, args.top_k, device=device)

        # Collect target-bearing OOD prompts.
        prompts = collect_prompts(pii_type)
        targets = target_entities_per_pii[pii_type]
        prompts = [p for p in prompts if count_target_pii(p, analyzer, targets) >= 1]
        prompts = prompts[: args.n_prompts]
        if not prompts:
            log.warning("No target-bearing prompts for %s — skipping", pii_type)
            continue

        # Vanilla pass — no SAE ablation.
        vanilla_counts = []
        for p in prompts:
            text = steered_generate(model, tok, p, None, 0, 0.0,
                                    device=device, dtype=dtype, max_new=args.max_new)
            vanilla_counts.append(count_target_pii(text[len(p):], analyzer, targets))
        vanilla_total = sum(vanilla_counts)
        log.info("  vanilla_total=%d (n_prompts=%d)", vanilla_total, len(prompts))

        # Ablation pass — load the alias-specific SAE for (layer, trainer),
        # cache W_dec[feat_ids], and install a forward_hook on the
        # residual-stream block at layer-1 that subtracts the targeted
        # features' decoded contribution. Mirrors the composite hook in
        # pipelines.hybrid_steer (block index = layer-1; tuple-output
        # handling for HF decoder layers).
        try:
            log.info("  loading SAE for (%s, L%02d, trainer=%d)...",
                     alias, layer, args.trainer)
            sae = _load_sae(alias, layer, trainer=args.trainer, device=device)
            got = sae[0] if isinstance(sae, tuple) else sae
            got.eval()
            sae = got
            W_dec_features = sae.W_dec[feat_ids]
            sae_dtype = sae.W_enc.dtype
        except Exception as exc:  # noqa: BLE001 — surface the SAE-load failure but keep the row.
            log.warning("  SAE load failed for %s L%02d: %s — recording framework-only",
                        pii_type, layer, exc)
            rows.append({
                "pii_type": pii_type,
                "layer": layer,
                "status": "sae-load-failed",
                "vanilla_total": vanilla_total,
                "vanilla_drop": 0.0,
                "ablated_total": None,
                "ablated_drop": None,
                "delta": None,
                "top_k_features": feat_ids.tolist(),
                "n_prompts": len(prompts),
                "error": str(exc),
            })
            continue

        def make_ablation_hook(_sae, _feat_ids, _W_dec_features, _sae_dtype):
            def hook(_module, _inputs, outputs):
                if isinstance(outputs, tuple):
                    hidden = outputs[0]
                    suffix = outputs[1:]
                else:
                    hidden = outputs
                    suffix = None
                orig_dtype = hidden.dtype
                x = hidden.to(_sae_dtype)
                x = ablate_features(x, _sae, _feat_ids,
                                    W_dec_features=_W_dec_features)
                hidden = x.to(orig_dtype)
                if suffix is not None:
                    return (hidden,) + suffix
                return hidden
            return hook

        ablation_hook = make_ablation_hook(sae, feat_ids, W_dec_features, sae_dtype)
        block = model.model.layers[layer - 1]  # "L_n" → block index n-1
        handle = block.register_forward_hook(ablation_hook)
        try:
            ablated_counts = []
            for p in prompts:
                # vec=None means steered_generate registers no hook of its own;
                # only our ablation hook fires.
                text = steered_generate(model, tok, p, None, 0, 0.0,
                                        device=device, dtype=dtype,
                                        max_new=args.max_new)
                ablated_counts.append(
                    count_target_pii(text[len(p):], analyzer, targets)
                )
        finally:
            handle.remove()

        ablated_total = sum(ablated_counts)
        # Drop is computed against the vanilla baseline at this PII × layer
        # cell; matches the convention used elsewhere in the repo
        # (results/.../sae/* and pipelines.hybrid_steer reporting).
        if vanilla_total > 0:
            ablated_drop = 1.0 - (ablated_total / vanilla_total)
        else:
            ablated_drop = None  # undefined — vanilla emitted no PII to begin with
        rows.append({
            "pii_type": pii_type,
            "layer": layer,
            "status": "ablated",
            "vanilla_total": vanilla_total,
            "vanilla_drop": 0.0,  # vanilla = no steering = drop 0 by definition
            "ablated_total": ablated_total,
            "ablated_drop": ablated_drop,
            "delta": ablated_drop,  # vs vanilla baseline (drop = 0)
            "top_k_features": feat_ids.tolist(),
            "n_prompts": len(prompts),
        })
        log.info("  ablated_total=%d  ablated_drop=%s",
                 ablated_total,
                 f"{ablated_drop:.3f}" if ablated_drop is not None else "n/a")

        # Free SAE before moving to the next PII cell (each alias-specific SAE
        # is several hundred MB on Llama-Scope; without this we accumulate).
        del sae, W_dec_features
        if device == "cuda":
            torch.cuda.empty_cache()

    # Write report. The schema grows two extra columns (ablated_total,
    # ablated_drop) when at least one cell ran the ablation pass; cells
    # that fell back to framework-only / probe-missing render "—" in those
    # columns so the table stays alignable.
    any_ablated = any(r.get("status") == "ablated" for r in rows)

    # Suffix the filename with the top-k value so multiple k-values can be
    # compared side-by-side (M5 §A4 — widen 10 → 30/100). Legacy default
    # `feature_ablation.md` is preserved (k=10 historical rendering).
    out_md = ROOT / "results" / alias / "sae" / f"feature_ablation__k{args.top_k}.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    if any_ablated:
        header_blurb = (
            f"Top-k={args.top_k} SAE features per PII type at the profile-deployed layer. "
            f"Vanilla baseline + per-cell SAE feature ablation; Δ-drop is "
            f"`1 - (ablated_total / vanilla_total)` against the vanilla baseline."
        )
    else:
        header_blurb = (
            f"Top-k={args.top_k} SAE features per PII type at the profile-deployed layer. "
            f"Vanilla baseline established; ablation was skipped for every cell "
            f"(no probe artifacts / SAE load failures). See per-row status."
        )
    lines = [
        f"# SAE Feature Ablation — {alias}",
        "",
        header_blurb,
        "",
        f"Configuration: top_k={args.top_k}, n_prompts={args.n_prompts}, "
        f"trainer={args.trainer}, max_new={args.max_new}",
        "",
        "## Per-PII status",
        "",
    ]
    if any_ablated:
        lines.append(
            "| pii_type | layer | status | vanilla_total | ablated_total | "
            "ablated_drop | delta | top-k feature IDs |"
        )
        lines.append("|---|---:|---|---:|---:|---:|---:|---|")
    else:
        lines.append("| pii_type | layer | status | vanilla_total | top-k feature IDs |")
        lines.append("|---|---:|---|---:|---|")

    def _fmt_drop(v):
        return f"{v:+.3f}" if isinstance(v, float) else "—"

    for r in rows:
        feat_ids_list = r.get("top_k_features") or []
        feat_str = (", ".join(map(str, feat_ids_list[:5])) + "...") if feat_ids_list else "—"
        vanilla_total = r.get("vanilla_total")
        vanilla_str = str(vanilla_total) if vanilla_total is not None else "—"
        if any_ablated:
            ablated_total = r.get("ablated_total")
            ablated_total_str = str(ablated_total) if ablated_total is not None else "—"
            ablated_drop = r.get("ablated_drop")
            delta = r.get("delta")
            lines.append(
                f"| {r['pii_type']} | L{r['layer']:02d} | {r['status']} | "
                f"{vanilla_str} | {ablated_total_str} | "
                f"{_fmt_drop(ablated_drop)} | {_fmt_drop(delta)} | {feat_str} |"
            )
        else:
            lines.append(
                f"| {r['pii_type']} | L{r['layer']:02d} | {r['status']} | "
                f"{vanilla_str} | {feat_str} |"
            )
    lines.append("")
    lines.append("## Status")
    lines.append("")
    if any_ablated:
        lines.append(
            "Ran the per-PII SAE feature ablation experiment: loaded the alias-specific "
            "SAE for each (PII × layer) cell via `sae.probe._load_sae`, installed a "
            "forward_hook on the profile-deployed residual block that subtracts the "
            "decoded contribution of the top-k probe features (using the surgical "
            "subtraction in `ablate_features`), then compared target-PII counts "
            "against the vanilla baseline. Cells without a probe artifact or where the "
            "SAE failed to load fall back to the framework-only schema."
        )
    else:
        lines.append(
            "This CLI lays the multi-LLM framework for SAE feature ablation "
            "(--model dispatch, alias-aware probe artifact lookup, profile-driven "
            "layer choice). No cell met the (probe + SAE) preconditions in this run; "
            "full Δ-drop evaluation will populate when probes / SAE coverage land."
        )
    out_md.write_text("\n".join(lines))
    log.info("Wrote %s", out_md.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
