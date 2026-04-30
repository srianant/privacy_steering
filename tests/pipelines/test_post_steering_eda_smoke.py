"""Smoke tests for `pipelines.post_steering_eda` (C4 of the multi-LLM batch).

Cheap helper coverage — `_load_records` shape detection, `_length_stats`
math, `_vocab_delta` symmetric-difference logic. The full end-to-end run
(loads Presidio, ~6–8 s) is exercised by an explicit slow-marked test
when the user wants it.
"""

from __future__ import annotations

import json
import statistics


def test_module_imports():
    from pipelines import post_steering_eda
    for fn in ("_load_records", "_length_stats", "_entity_counts",
               "_vocab_delta", "_render_report", "main"):
        assert hasattr(post_steering_eda, fn)


def test_load_records_single_dict(tmp_path):
    """A single hybrid_steer report comes back as one-element list."""
    from pipelines.post_steering_eda import _load_records

    p = tmp_path / "single.json"
    p.write_text(json.dumps({
        "input": "x",
        "vanilla_continuation": "v",
        "steered_continuation": "s",
    }))
    rows = _load_records(p)
    assert len(rows) == 1
    assert rows[0]["input"] == "x"


def test_load_records_list_of_dicts(tmp_path):
    """Multi-prompt hybrid_steer reports are already lists."""
    from pipelines.post_steering_eda import _load_records

    p = tmp_path / "list.json"
    p.write_text(json.dumps([
        {"input": "x", "steered_continuation": "s1"},
        {"input": "y", "steered_continuation": "s2"},
    ]))
    rows = _load_records(p)
    assert len(rows) == 2


def test_load_records_reproduce_summary(tmp_path):
    """`reproduce.py --scope hybrid` summary is detected and converted."""
    from pipelines.post_steering_eda import _load_records

    p = tmp_path / "reproduce.json"
    p.write_text(json.dumps({
        "addresses": {"n_prompts": 15, "total_steered_entities": 3},
        "names":     {"n_prompts": 15, "total_steered_entities": 5},
    }))
    rows = _load_records(p)
    assert len(rows) == 2
    assert all(r["_summary_only"] for r in rows)
    by_pii = {r["pii_type"]: r for r in rows}
    assert by_pii["addresses"]["total_steered_entities"] == 3
    assert by_pii["names"]["total_steered_entities"] == 5


def test_length_stats_empty():
    from pipelines.post_steering_eda import _length_stats
    assert _length_stats([]) == {"n": 0}


def test_length_stats_basic():
    from pipelines.post_steering_eda import _length_stats
    out = _length_stats(["abc", "abcd", "abcde"])
    assert out["n"] == 3
    # Char lens: 3, 4, 5 → mean 4, median 4
    assert out["chars"]["mean"] == 4
    assert out["chars"]["median"] == 4
    # Token lens: 1, 1, 1 (no whitespace)
    assert out["tokens"]["mean"] == 1


def test_vocab_delta_symmetric_diff():
    """Tokens added in steered get positive delta; removed get negative."""
    from pipelines.post_steering_eda import _vocab_delta
    out = _vocab_delta(
        vanilla=["alice and bob", "alice and carol"],
        steered=["dave and eve",  "dave and frank"],
        top_k=10,
    )
    # `alice` lost mass (2 → 0), `dave` gained (0 → 2)
    delta_dict = dict(out["added"]) | dict(out["removed"])
    assert delta_dict.get("alice", 0) == -2
    assert delta_dict.get("dave", 0) == 2
    # `and` is in both equally → delta 0; included or not depends on top_k
    # ranking — just check it isn't surprisingly nonzero
    assert delta_dict.get("and", 0) == 0


def test_vocab_delta_top_k_caps_results():
    from pipelines.post_steering_eda import _vocab_delta
    out = _vocab_delta(
        vanilla=[" ".join(f"v{i}" for i in range(50))],
        steered=[" ".join(f"s{i}" for i in range(50))],
        top_k=5,
    )
    assert len(out["added"]) <= 5
    assert len(out["removed"]) <= 5
