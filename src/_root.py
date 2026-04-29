"""Depth-agnostic project-root resolver.

Walks up from `__file__` looking for `pyproject.toml` (the project-root marker).
Use this in any src/ file instead of `Path(__file__).resolve().parents[N]` —
the helper makes the file's depth in the directory tree irrelevant, so moving
files between subpackages doesn't break ROOT-relative path computations.

Usage:
    from src._root import find_project_root
    ROOT = find_project_root()
    DATA = ROOT / "data"

Why this matters: many existing src/ files use `Path(__file__).resolve().parents[1]`
to get the project root. That assumes the file lives at depth 1 (e.g.,
`src/extract_vectors.py`). After the refactor, the same file moves to
`src/pipelines/extract_vectors.py` (depth 2) — `parents[1]` would now point
at `src/pipelines/` instead of the project root. Migrating to this helper
once means future moves don't require touching path resolution code.
"""

from __future__ import annotations

from pathlib import Path

_PROJECT_ROOT_MARKER = "pyproject.toml"


def find_project_root(start: Path | None = None) -> Path:
    """Return the project root by walking up from `start` until the marker
    file is found. `start` defaults to the file calling this function."""
    if start is None:
        # Walk up from this file's location (src/_root.py) — its parent is src/,
        # whose parent is the project root.
        start = Path(__file__).resolve()
    here = start if start.is_dir() else start.parent
    for candidate in [here, *here.parents]:
        if (candidate / _PROJECT_ROOT_MARKER).is_file():
            return candidate
    raise RuntimeError(
        f"Could not locate project root: no {_PROJECT_ROOT_MARKER} found "
        f"walking up from {start}"
    )
