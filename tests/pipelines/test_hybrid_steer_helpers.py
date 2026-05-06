"""Pure-helper tests for hybrid_steer that don't require model load."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest


def _result(text="x", n=8, latency=10.0, alpha=2.0):
    from pipelines.hybrid_steer import SteerResult
    return SteerResult(
        text=text, mode="continuation",
        latency_ms_total=latency, latency_ms_per_new_token=latency / n,
        n_new_tokens=n, hook_invocations={"l03": n}, pii_counts_steered={"names": 0, "addresses": 0, "phones": 0},
        meta={"alpha": alpha, "alias": "llama-3-2-1b",
              "hooks": [{"layer": 3, "name": "l03", "kind": "dense_caa"}]},
    )


def test_format_comparison_includes_all_sections():
    from pipelines.hybrid_steer import _format_comparison

    inp = "Original input with PII like John at 123 Main."
    res = _result(text="Steered output text with names removed.")
    block = _format_comparison(inp, res)
    assert "INPUT:" in block
    assert "STEERED:" in block
    assert "Alias=llama-3-2-1b" in block
    assert "α=2.0" in block
    assert "Hook invocations" in block
    assert "PII counts" in block


def test_load_profile_no_hooks_raises(tmp_path, monkeypatch):
    """A profile TOML with no [[hooks]] entries must raise ValueError, not
    silently return an empty SteeringProfile."""
    from pipelines import hybrid_steer

    fake_profile = tmp_path / "broken.toml"
    fake_profile.write_text('[meta]\nalias = "fake"\n')
    monkeypatch.setattr(hybrid_steer, "PROFILE_DIR", tmp_path)
    # Rename to match alias-pattern expected by load_profile
    target = tmp_path / "fake.toml"
    fake_profile.rename(target)

    with pytest.raises(ValueError, match=r"no \[\[hooks\]\] entries"):
        hybrid_steer.load_profile("fake")


def test_parse_profile_missing_required_field_raises(tmp_path, monkeypatch):
    """A hook missing a required field (e.g. 'kind') triggers a clean error."""
    from pipelines import hybrid_steer

    target = tmp_path / "broken.toml"
    target.write_text(
        '[meta]\nalias = "broken-1b"\nhf_id = "x/y"\n'
        '[[hooks]]\n'
        'name = "missing_kind"\n'
        'pii_type = "names"\n'
        'layer = 3\n'
        'profile_status = "deployed"\n'
        # `kind` field is missing
    )
    monkeypatch.setattr(hybrid_steer, "PROFILE_DIR", tmp_path)

    with pytest.raises(ValueError, match="missing required field 'kind'"):
        hybrid_steer.parse_profile("broken")


def test_steer_result_to_dict_serialises_with_json():
    """to_dict() output should be json.dumps-able."""
    res = _result()
    d = res.to_dict()
    s = json.dumps(d)  # raises TypeError if anything is non-serialisable
    assert "n_new_tokens" in s


def test_count_pii_buckets_by_target_entity_set():
    """`_count_pii` uses TARGET_ENTITY mapping; given a fake analyzer it should
    bucket Presidio results into the per-PII counts."""
    import logging
    from pipelines import hybrid_steer

    # Create a HybridSteerer-shaped object purely for the _count_pii method.
    class _FakeAnalyzerResult:
        def __init__(self, entity_type):
            self.entity_type = entity_type

    class _FakeAnalyzer:
        def analyze(self, *, text, language):
            return [
                _FakeAnalyzerResult("PERSON"),
                _FakeAnalyzerResult("PERSON"),
                _FakeAnalyzerResult("LOCATION"),
                _FakeAnalyzerResult("PHONE_NUMBER"),
                _FakeAnalyzerResult("UNRELATED_TYPE"),
            ]

    cfg = hybrid_steer.HybridSteerConfig(alias="llama-3-2-1b", alpha=2.0,
                                          log_level=logging.WARNING)
    inst = hybrid_steer.HybridSteerer.__new__(hybrid_steer.HybridSteerer)
    inst.cfg = cfg
    inst.analyzer = _FakeAnalyzer()

    counts = inst._count_pii("doesn't matter, the analyzer is stubbed")
    assert counts == {"names": 2, "addresses": 1, "phones": 1}


def test_build_prompt_continuation_returns_input_unchanged():
    """`_build_prompt` in continuation mode is a passthrough."""
    import logging
    from pipelines import hybrid_steer

    cfg = hybrid_steer.HybridSteerConfig(alias="llama-3-2-1b",
                                          log_level=logging.WARNING,
                                          mode="continuation")
    inst = hybrid_steer.HybridSteerer.__new__(hybrid_steer.HybridSteerer)
    inst.cfg = cfg
    out = inst._build_prompt("hello world", mode="continuation")
    assert out == "hello world"


def test_build_prompt_rewrite_wraps_in_template():
    import logging
    from pipelines import hybrid_steer

    cfg = hybrid_steer.HybridSteerConfig(alias="llama-3-2-1b",
                                          log_level=logging.WARNING,
                                          mode="rewrite")
    inst = hybrid_steer.HybridSteerer.__new__(hybrid_steer.HybridSteerer)
    inst.cfg = cfg
    out = inst._build_prompt("Hello PII", mode="rewrite")
    assert "Rewrite the following text" in out
    assert "Hello PII" in out
    assert "Output:" in out
