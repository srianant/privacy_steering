"""Resolve a short model alias to a HuggingFace model ID + per-model spec.

Tier 1 plumbing per `project_plan/run_any_llm.md`. Replaces the hardcoded
`MODEL_ID = "meta-llama/Llama-3.2-1B"` constant scattered across ~10 src
files. Code that needs the model spec calls `resolve()` instead of carrying
its own constant.

Usage:
    from config_io import resolve, alias_or_default

    # CLI flag handling
    spec = resolve(args.model)         # alias or None → default
    MODEL_ID = spec["hf_id"]
    DEVICE = spec["device"]
    # ... AutoModelForCausalLM.from_pretrained(MODEL_ID, ...)

    # Vector path convention (default alias has no suffix; non-default does)
    bucket_suffix = "" if spec["is_default"] else f"__{spec['alias']}"
    vec_dir = ROOT / "vectors" / "privacy" / pii_type / f"pii_varying__{method}__{variant}{bucket_suffix}"

The path-suffix convention preserves backward compatibility — every existing
1B vector on disk lives at `vectors/.../pii_varying__pronoun__v0_minimal/...`
without a model suffix; new (non-default) extractions add a `__{alias}` suffix.
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib

from _root import find_project_root

ROOT = find_project_root()
MODEL_TOML = ROOT / "config" / "model.toml"


@lru_cache(maxsize=1)
def _registry() -> dict:
    with MODEL_TOML.open("rb") as f:
        return tomllib.load(f).get("models", {})


def aliases() -> list[str]:
    """List all configured model aliases."""
    return list(_registry().keys())


def default_alias() -> str:
    """Return the alias of the model marked default = true."""
    for k, v in _registry().items():
        if v.get("default"):
            return k
    raise RuntimeError(f"No default model configured in {MODEL_TOML}")


def resolve(alias: str | None = None) -> dict:
    """Return a spec dict for the given alias (or the default if alias is None).

    Returned dict has keys: alias, hf_id, n_layers, d_model, dtype, device,
    sae_release, notes, is_default. Missing keys default to safe values.
    """
    reg = _registry()
    if alias is None:
        alias = default_alias()
    if alias not in reg:
        raise KeyError(
            f"Unknown model alias '{alias}'. Configured: {sorted(reg.keys())}"
        )
    spec = dict(reg[alias])
    spec["alias"] = alias
    spec["is_default"] = bool(spec.get("default", False))
    spec.setdefault("dtype", "float16")
    spec.setdefault("device", "mps")
    spec.setdefault("sae_release", "")
    # Auto-promote 'mps' → 'cuda' when running on a CUDA host (e.g. Runpod
    # H100 pod) so the same model.toml works on Mac (MPS) and Linux+GPU
    # without per-environment edits. The TOML value is treated as a hint;
    # if it's MPS but MPS isn't available and CUDA is, we fall through to
    # CUDA. CPU is only chosen as a last resort.
    if spec["device"] == "mps":
        try:
            import torch  # noqa: WPS433  (deferred import: torch is heavy)
            mps_ok = getattr(torch.backends, "mps", None) and torch.backends.mps.is_available()
            if not mps_ok and torch.cuda.is_available():
                spec["device"] = "cuda"
            elif not mps_ok and not torch.cuda.is_available():
                spec["device"] = "cpu"
        except ImportError:
            # torch not installed (smoke-test contexts); leave the TOML value as-is.
            pass
    return spec


def vec_bucket_suffix(alias: str | None = None) -> str:
    """Return the empty string for the default alias, `__{alias}` otherwise.

    Convention preserves the existing 1B vector layout on disk.
    """
    spec = resolve(alias)
    return "" if spec["is_default"] else f"__{spec['alias']}"
