"""Smoke tests for `pipelines.steer` (C3 of the multi-LLM batch).

Covers the prompt-reader and module-loadability without firing up a
transformer. The end-to-end CLI invocation is exercised by the slow
reproduction-gate; this is the < 1 s set."""

from __future__ import annotations

import json


def test_module_imports():
    from pipelines import steer
    assert hasattr(steer, "main")
    assert hasattr(steer, "_read_prompts")


def test_read_prompts_jsonl_text_key(tmp_path):
    from pipelines.steer import _read_prompts

    p = tmp_path / "prompts.jsonl"
    rows = [
        {"text": "Patient John at 123 Main."},
        {"text": "Call 415-555-0172."},
    ]
    p.write_text("\n".join(json.dumps(r) for r in rows))
    out = _read_prompts(p)
    assert out == ["Patient John at 123 Main.", "Call 415-555-0172."]


def test_read_prompts_jsonl_input_key(tmp_path):
    """Schema flexibility: also accepts `input` and `prompt` keys."""
    from pipelines.steer import _read_prompts

    p = tmp_path / "prompts.jsonl"
    rows = [{"input": "x"}, {"prompt": "y"}]
    p.write_text("\n".join(json.dumps(r) for r in rows))
    assert _read_prompts(p) == ["x", "y"]


def test_read_prompts_plain_text(tmp_path):
    from pipelines.steer import _read_prompts

    p = tmp_path / "prompts.txt"
    p.write_text("first line\nsecond line\n\nthird line\n")
    out = _read_prompts(p)
    # Empty lines skipped
    assert out == ["first line", "second line", "third line"]


def test_help_invocation_does_not_crash():
    """argparse --help raises SystemExit(0); the module loads fine and
    parses its own argument shape without runtime errors."""
    import sys
    from pipelines import steer

    sys_argv_save = sys.argv
    try:
        sys.argv = ["steer", "--help"]
        try:
            steer.main()
        except SystemExit as e:
            assert e.code == 0
    finally:
        sys.argv = sys_argv_save
