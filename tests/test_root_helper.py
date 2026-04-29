"""Unit tests for the `_root.find_project_root` helper."""

from __future__ import annotations

from pathlib import Path

import pytest


def test_find_project_root_default():
    """Walking up from src/_root.py finds the project root containing pyproject.toml."""
    from _root import find_project_root

    root = find_project_root()
    assert (root / "pyproject.toml").is_file()


def test_find_project_root_from_subpath(tmp_path):
    """Synthetic project: walk up from a deep subdir to a parent that has pyproject.toml."""
    from _root import find_project_root

    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'fake'\n")
    deep = tmp_path / "src" / "pipelines" / "deep"
    deep.mkdir(parents=True)
    fake_file = deep / "module.py"
    fake_file.write_text("# fake\n")

    found = find_project_root(start=fake_file)
    assert found.resolve() == tmp_path.resolve()


def test_find_project_root_accepts_directory(tmp_path):
    from _root import find_project_root

    (tmp_path / "pyproject.toml").write_text("")
    sub = tmp_path / "src"
    sub.mkdir()
    found = find_project_root(start=sub)
    assert found.resolve() == tmp_path.resolve()


def test_find_project_root_raises_when_no_marker(tmp_path):
    from _root import find_project_root

    sub = tmp_path / "no-marker-anywhere"
    sub.mkdir()
    with pytest.raises(RuntimeError, match="Could not locate project root"):
        find_project_root(start=sub)
