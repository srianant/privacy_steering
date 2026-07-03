"""CASEVal — canonical thresholds + firing engine for the five-dimension
cross-corpus audit (Procedure 1 in the manuscript).

This is the single source of truth for the committed CASEVal thresholds and the
verdict rule. The values are the a-priori-committed thresholds; the manuscript's
Procedure 1 and Figure 2 both read from these numbers.

Dimension firing model (faithful to Figure 2's "formality 3.2x AND addresses
1.8x; both >1.5x" wording):

  - length, propn  (dims 1-2): a *shared* corpus axis. For a two-corpus pair
    (privacy x tone) the dimension fires only when BOTH corpora exceed the
    threshold on their own inter-side asymmetry (a cosine is inflated by axis X
    only if BOTH vectors encode X). rule = "all".
  - pii            (dim 3): contamination on the suspected *confound* corpus
    (the tone corpus for a privacy x tone pair; the sensitive side for a single
    contrastive corpus). One value. rule = "any".
  - bm25           (dim 4): BM25-vs-cosine Spearman on the *privacy* corpus
    (surface-form coupling). One value. rule = "any".
  - logit          (dim 5): logit-lens top-25 overlap of the two vectors. The
    weakest dimension; frequently not computed (unreliable at early layers). A
    pair with no measured value never fires this dimension at any threshold.

The verdict is "corpus-driven" when at least `k` of 5 dimensions fire
(committed k = 2).
"""

from __future__ import annotations

from dataclasses import dataclass, field

# --- Committed thresholds (a priori; do not tune) -------------------------
CASEVAL_THRESHOLDS: dict[str, float] = {
    "length": 1.5,   # inter-side character-length ratio  (fire if > 1.5x)
    "propn": 5.0,    # inter-side PROPN-density difference, percentage points (> 5pp)
    "pii": 0.2,      # target-entity count per row on the confound corpus (> 0.2)
    "bm25": 0.5,     # Spearman(BM25 lexical sim, representation cosine) (>= 0.5)
    "logit": 0.40,   # logit-lens top-25 vocabulary overlap fraction (> 40%)
}

# Committed firing rule: >= K of 5 dimensions fire.
CASEVAL_K = 2

# Sweep grids for the threshold-sensitivity analysis (start, stop_inclusive, step).
CASEVAL_GRIDS: dict[str, tuple[float, float, float]] = {
    "length": (1.1, 2.5, 0.1),
    "propn": (1.0, 15.0, 1.0),
    "pii": (0.05, 0.5, 0.05),
    "bm25": (0.2, 0.8, 0.05),
    "logit": (0.20, 0.60, 0.05),
}


@dataclass(frozen=True)
class Dimension:
    key: str
    name: str
    cmp: str            # ">" or ">=" — how `value` is compared to `threshold`
    rule: str           # "all" (every value must fire) or "any" (some value fires)
    committed: float
    grid: tuple[float, float, float]


DIMENSIONS: list[Dimension] = [
    Dimension("length", "Length asymmetry", ">", "all",
              CASEVAL_THRESHOLDS["length"], CASEVAL_GRIDS["length"]),
    Dimension("propn", "PROPN density", ">", "all",
              CASEVAL_THRESHOLDS["propn"], CASEVAL_GRIDS["propn"]),
    Dimension("pii", "PII contamination", ">", "any",
              CASEVAL_THRESHOLDS["pii"], CASEVAL_GRIDS["pii"]),
    Dimension("bm25", "BM25-vs-cos Spearman", ">=", "any",
              CASEVAL_THRESHOLDS["bm25"], CASEVAL_GRIDS["bm25"]),
    Dimension("logit", "Logit-lens top-25 overlap", ">", "any",
              CASEVAL_THRESHOLDS["logit"], CASEVAL_GRIDS["logit"]),
]
DIM_BY_KEY: dict[str, Dimension] = {d.key: d for d in DIMENSIONS}


@dataclass
class Pair:
    """A corpus pair under audit, with the measured per-dimension values.

    `values[dim]` is a list of measured numbers for that dimension (2 entries for
    a shared-axis dim on a privacy x tone pair; 1 entry otherwise; empty = not
    computed → never fires)."""
    name: str
    kind: str                       # "privacy_x_tone" or "single_corpus"
    values: dict[str, list[float]]
    cos: float | None = None        # reference cosine (context only, not audited)
    provenance: dict[str, str] = field(default_factory=dict)


def _cmp(value: float, threshold: float, op: str) -> bool:
    return value >= threshold if op == ">=" else value > threshold


def dim_fires(pair: Pair, dim_key: str, threshold: float) -> bool:
    """Does `dim_key` fire for `pair` at the given threshold?"""
    d = DIM_BY_KEY[dim_key]
    vals = pair.values.get(dim_key, [])
    if not vals:                    # not computed → never fires
        return False
    hits = [_cmp(v, threshold, d.cmp) for v in vals]
    return all(hits) if d.rule == "all" else any(hits)


def flip_point(pair: Pair, dim_key: str) -> float | None:
    """The threshold at which `dim_key`'s fire state toggles for this pair.

    For an "all"-rule dim the binding value is the minimum (the first corpus to
    drop out as the threshold rises); for "any" it is the (single) value. None if
    the dimension has no measured value (never fires)."""
    vals = pair.values.get(dim_key, [])
    if not vals:
        return None
    d = DIM_BY_KEY[dim_key]
    return min(vals) if d.rule == "all" else max(vals)


def fire_vector(pair: Pair, thresholds: dict[str, float]) -> dict[str, bool]:
    return {d.key: dim_fires(pair, d.key, thresholds[d.key]) for d in DIMENSIONS}


def verdict(pair: Pair, thresholds: dict[str, float], k: int = CASEVAL_K) -> dict:
    fires = fire_vector(pair, thresholds)
    n_fire = sum(fires.values())
    return {
        "fires": fires,
        "n_fire": n_fire,
        "corpus_driven": n_fire >= k,
        "label": "corpus-driven" if n_fire >= k else "clean",
    }
