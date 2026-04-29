"""Shared pytest fixtures + sys.path setup so tests can import from src/.

The project lays src/ flat (no package wrapper) and uses absolute imports inside.
The conftest below makes src/ importable from any test module without requiring
each test file to manipulate sys.path itself.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
