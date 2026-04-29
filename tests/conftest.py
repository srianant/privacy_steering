"""Shared pytest fixtures.

Imports are resolved by the editable install (Phase 10 of the src/ structure
refactor; `[tool.setuptools]` + `pip install -e .` in pyproject.toml). Before
Phase 10 this conftest manipulated sys.path manually; it's now empty by
design and exists for future fixtures.
"""
