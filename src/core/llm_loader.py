"""Causal-LM loader — alias-driven via config/model.toml.

Returns (model, tokenizer) for the model alias supplied. Pad token defaults
to eos. Wraps `AutoModelForCausalLM.from_pretrained` with the per-model
dtype / device from config_io.

Usage:
    from core.llm_loader import load_model
    model, tok = load_model("llama-3-2-1b")          # explicit alias
    model, tok = load_model()                          # default alias
"""

from __future__ import annotations

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from config_io import resolve as resolve_model


def load_model(alias: str | None = None) -> tuple[object, object]:
    """Load (model, tokenizer) for the given alias (or default if None).

    Honours per-alias dtype + device from `config/model.toml`. Pad token
    defaults to eos for models that don't ship one.
    """
    spec = resolve_model(alias)
    hf_id = spec["hf_id"]
    dtype = getattr(torch, spec["dtype"])
    device = spec["device"]

    tok = AutoTokenizer.from_pretrained(hf_id)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(hf_id, torch_dtype=dtype, device_map=device)
    model.eval()
    return model, tok
