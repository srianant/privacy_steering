"""Typed data classes used across the codebase.

Stub for Phase 1; populated incrementally as Phase 11 migrates dict-passing
to typed contracts. Keeping the file present early lets later phases import
from a stable location without circular-import contortions.

Conventions:
    @dataclass(frozen=True) for immutable value types (specs, criteria)
    @dataclass(slots=True)  for performance-sensitive accumulators
    Type hints use the standard `from __future__ import annotations` deferral.
"""

from __future__ import annotations

from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Phase 11 will populate these. Phase 1 (now) just commits the file so later
# imports resolve cleanly.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ModelSpec:
    """Configured spec from `config/model.toml`. Phase 11 fills the fields."""
    pass


@dataclass(frozen=True)
class PIISpec:
    """Per-PII-type sweep spec (corpus, anonymisation, depth band, max_new). Phase 11 fills."""
    pass


@dataclass(frozen=True)
class Recipe:
    """Per-model deployed recipe (per-PII layer + corpus + method). Phase 11 fills."""
    pass


@dataclass(frozen=True)
class LayerDrop:
    """Single (layer, drop_rate, std_dev) triple. Phase 11 fills."""
    pass


@dataclass(frozen=True)
class SeedResults:
    """Per-seed aggregation across all swept layers. Phase 11 fills."""
    pass


@dataclass(frozen=True)
class Cleanness:
    """Three-criterion cleanness check result (drop_pass, agree_pass, std_pass). Phase 11 fills."""
    pass


@dataclass(frozen=True)
class Outcome:
    """Layer-sweep outcome label per (model × PII): in-band/out-of-band × clean/unclean. Phase 11 fills."""
    pass


@dataclass(frozen=True)
class ToneShift:
    """Tone-α-sweep cell result (judge shift, rep-rate max, PII total). Phase 11 fills."""
    pass


@dataclass(frozen=True)
class AuditFlag:
    """Cross-corpus audit finding (A1/A2/A3 + per-axis severity). Phase 11 fills."""
    pass
