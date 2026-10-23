"""Typed data classes used across the codebase.

Populated in Phase 11 of the src/ structure refactor; previously stubbed in
Phase 1. Keeps internal contracts explicit (attribute access, IDE autocomplete,
mypy reachability) instead of dict-of-anything.

Conventions:
    @dataclass(frozen=True) for immutable value types (specs, criteria,
        outcomes — built once, read many times).
    @dataclass(slots=True) for performance-sensitive accumulators
        (drop tables; allocated O(N_prompts × N_layers) times).

The module is also used as the canonical location for shared protocol
definitions (e.g. Cleanness's three-criterion check), so callers don't have
to duplicate threshold constants.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


# ---------------------------------------------------------------------------
# Per-PII sweep spec — the layer-sweep + vector-quality-check input contract
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PIISpec:
    """Sweep configuration for one PII type.

    Used by `pipelines.layer_sweep` (one PIISpec per PII type) and
    `pipelines.vector_quality_check` (referenced via PER_PII_CONFIG / UNIFORM_CONFIG).
    `target_entities` is a frozenset so the dataclass stays hashable.
    `depth_band_pct` is a tuple of (lo, hi) fractional depths in [0, 1].
    """
    variant: str
    method: str
    target_entities: frozenset[str]
    depth_band_pct: tuple[float, float]
    depth_band_pct_nominal: str
    max_new: int


# ---------------------------------------------------------------------------
# Layer-sweep result types
# ---------------------------------------------------------------------------

@dataclass(slots=True)
class PromptDrop:
    """Per-prompt vanilla + per-layer steered Presidio counts.

    Used by `pipelines.layer_sweep.compute_pool_drops`. `steered` maps
    layer-index → entity count in the steered continuation. Mutable so
    `compute_pool_drops` can populate `steered` incrementally.
    """
    prompt: str
    vanilla: int
    steered: dict[int, int] = field(default_factory=dict)
    # layer -> continuation was degenerate (metrics.degeneration.is_degenerate); 2026-10-23
    steered_degenerate: dict[int, bool] = field(default_factory=dict)


@dataclass(frozen=True)
class SeedLayerDrop:
    """Per-(seed × layer) drop rate. Each seed picks a different subset of
    prompts; manuscript prose calls these "resamples"."""
    drop_rate: float
    n_with_target: int
    degenerate_frac: float = 0.0


@dataclass(frozen=True)
class PerLayerAggregate:
    """Per-layer multi-seed aggregate (mean, std, per-seed values).
    Manuscript prose calls each seed a "resample"."""
    mean_drop: float
    std_drop: float
    per_seed: Mapping[int, float]
    degenerate_frac: float = 0.0


@dataclass(frozen=True)
class Cleanness:
    """Three-criterion cleanness verdict per
    `audit/committed_criteria.md` §A/§B."""
    drop_pass: bool
    agree_pass: bool
    std_pass: bool
    # Coherence condition (committed_criteria.md addendum 2026-10-23): the peak layer's
    # steered continuations must not be degenerate beyond COHERENCE_DEGENERATE_MAX.
    coherence_pass: bool = True

    @property
    def passed(self) -> bool:
        return self.drop_pass and self.agree_pass and self.std_pass and self.coherence_pass


@dataclass(frozen=True)
class Outcome:
    """Single-(model × PII) layer-sweep outcome.

    `outcome_tag` is one of {'in-band-clean', 'in-band-unclean',
    'out-of-band-clean', 'out-of-band-unclean'}.
    """
    pii_type: str
    n_layers: int
    depth_band_pct_nominal: str
    depth_band_layers: tuple[int, int]
    multi_seed_peak: int
    peak_relative_depth: float
    peak_mean_drop: float
    peak_std_drop: float
    peak_agree_count: int
    cleanness: Cleanness
    in_band: bool
    outcome_tag: str
    peak_degenerate_frac: float = 0.0


# ---------------------------------------------------------------------------
# Hybrid-steer steering-profile types — config/profiles/{alias}.toml schema
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ProfileHook:
    """One hook entry in a `config/profiles/{alias}.toml`. Fields beyond the
    common four are kept on `extras` so loader code can still surface
    sae_release / probe_path / top_k for SAE hooks without baking SAE-specific
    fields into the universal schema.

    `alpha` is optional per-hook; when None, callers fall back to the global
    α (CLI flag or hardcoded default 2.0). Per-hook α was added 2026-05-03
    to support models where the cleanness gate requires a non-default α
    (Qwen3-8B needs α=4 for clean addresses + names profile; standard α=2.0
    works for 1B and 8B). Backward-compatible: 1B + 8B profiles with no
    alpha field continue to use the global α=2.0.
    """
    name: str
    kind: str           # "dense_caa" | "sae_feature_ablation"
    pii_type: str
    layer: int
    profile_status: str  # "deployed" | "candidate" | "untested"
    alpha: float | None = None
    extras: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class SteeringProfile:
    """Parsed `config/profiles/{alias}.toml` — meta block + ordered hooks."""
    alias: str
    hf_id: str
    notes: str
    hooks: tuple[ProfileHook, ...]


# ---------------------------------------------------------------------------
# Reserved for future migrations (kept as stubs so import-time references
# elsewhere in the project don't break before the matching phase lands).
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ModelSpec:
    """Configured spec from `config/model.toml`. Phase 11 left as a stub —
    config_io.resolve() returns a dict that callers consume directly."""
    pass


@dataclass(frozen=True)
class ToneShift:
    """Tone-α-sweep cell result — kept as a stub until tone work resumes."""
    pass


@dataclass(frozen=True)
class AuditFlag:
    """Cross-corpus audit finding — kept as a stub; audit code still uses
    raw dicts."""
    pass
