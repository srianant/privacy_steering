"""Tests for `core.hooks.steered_generate` using a synthetic model + tokenizer
that mimic just the surface this helper touches.

`steered_generate` registers a forward hook on `model.model.layers[layer-1]`
(or `model.model.embed_tokens` for layer=0), then calls `model.generate(...)`
and decodes the result. We need a minimal stand-in that:
  - Has `model.model.layers[i]` exposing `register_forward_hook`
  - Has `model.generate(...)` returning a token tensor
  - Has `tok(...)` returning an enc dict and `tok.decode(...)` returning a string
"""

from __future__ import annotations

import torch
from torch import nn


class _StubLayer(nn.Module):
    def __init__(self):
        super().__init__()
        # Make it a real nn.Module so register_forward_hook works.
        self.lin = nn.Identity()

    def forward(self, x):
        return self.lin(x)


class _StubModelInner(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed_tokens = _StubLayer()
        self.layers = nn.ModuleList([_StubLayer() for _ in range(8)])

    def forward(self, x):
        return x


class _StubBackbone(nn.Module):
    """Top-level model with `.model` (HF Llama convention) + `.generate`."""

    def __init__(self):
        super().__init__()
        self.model = _StubModelInner()

    def generate(self, input_ids=None, attention_mask=None, max_new_tokens=10,
                 min_new_tokens=None, do_sample=False, pad_token_id=None, **kw):
        # Return prompt + a fixed continuation
        new_tokens = torch.tensor([[100, 101, 102, 103, 104, 105, 106, 107]])
        return torch.cat([input_ids, new_tokens], dim=1)


class _BatchEnc(dict):
    """Minimal BatchEncoding-like dict that supports both `.to(device)` and
    keyword unpacking (`**enc`)."""
    def to(self, device):
        return self


class _StubTok:
    pad_token_id = 0
    eos_token_id = 0

    def __call__(self, text, return_tensors=None, padding=False, truncation=False, max_length=None):
        return _BatchEnc(
            input_ids=torch.tensor([[10, 11, 12, 13]]),
            attention_mask=torch.tensor([[1, 1, 1, 1]]),
        )

    def decode(self, ids, skip_special_tokens=False):
        # ids is the FULL output sequence (prompt + continuation); return a
        # short marker so the test just verifies the codepath ran.
        return "stub-decoded"


class _MovableStubBackbone(_StubBackbone):
    """Variant whose `generate` accepts `.to(device)` no-op enc dicts."""


def test_steered_generate_runs_with_fake_model_layer_0():
    """layer=0 hooks `model.embed_tokens`; everything else hooks `layers[layer-1]`."""
    from core.hooks import steered_generate

    model = _StubBackbone()
    tok = _StubTok()
    vec = torch.zeros(2048)
    out = steered_generate(model, tok, "hello", vec, layer=0, alpha=1.0,
                            device="cpu", dtype=torch.float32, max_new=8)
    # Returned text is whatever tok.decode produces; just assert it's a string.
    assert isinstance(out, str)


def test_steered_generate_runs_with_fake_model_layer_n():
    """Hooking `model.layers[layer-1]` for layer >= 1."""
    from core.hooks import steered_generate

    model = _StubBackbone()
    tok = _StubTok()
    vec = torch.zeros(2048)
    out = steered_generate(model, tok, "hello", vec, layer=3, alpha=2.0,
                            device="cpu", dtype=torch.float32, max_new=8)
    assert isinstance(out, str)


def test_steered_generate_no_vec_runs_vanilla():
    """vec=None skips the hook installation entirely."""
    from core.hooks import steered_generate

    model = _StubBackbone()
    tok = _StubTok()
    out = steered_generate(model, tok, "hi", None, layer=0, alpha=0.0,
                            device="cpu", dtype=torch.float32, max_new=8)
    assert isinstance(out, str)


def test_steered_generate_removes_hook_after_run():
    """Hook should be removed even on exception."""
    from core.hooks import steered_generate

    model = _StubBackbone()
    tok = _StubTok()
    layer_idx = 2  # i.e. layer=3
    block = model.model.layers[layer_idx]

    n_hooks_before = len(block._forward_hooks)
    steered_generate(model, tok, "x", torch.zeros(2048), layer=3, alpha=1.0,
                     device="cpu", dtype=torch.float32, max_new=4)
    n_hooks_after = len(block._forward_hooks)
    assert n_hooks_after == n_hooks_before
