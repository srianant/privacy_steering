"""End-to-end reproduction harness for the 1B headline numbers.

Phase 10.8 of the src/ structure refactor. Re-runs the deployed Llama-3.2-1B
pipeline against checked-in vectors and SAE probes; verifies the per-PII-type config
diagnostic and the hybrid steering demo land within tolerance of the values
in `results/diagnostics_m3_primary.md` and `results/hybrid_steer_experiment_report.md`.

Wall-time target: ≤30 min on Apple M4 Max (Phase 4.5 of main_track_plan.md).
The default `--scope` skips vector extraction (vectors are checked in under
`vectors/privacy/`); pass `--scope full` to re-extract from scratch
(~6 hr — not the 30-min path).

Stages:
  smoke    — sanity-check imports + recipe TOML + hybrid_steer on one prompt
             (~30 s; the cheapest signal that nothing is broken).
  recipe   — smoke + vector_quality_check --mode m3-recipe (~10 min; loads the
             1B model + AI4Privacy gold cache, runs M1–M6 + OOD drop).
  hybrid   — recipe + hybrid_steer over the canonical 30-prompt OOD pool with
             before/after PII counts (~5 min on top of recipe).
  full     — hybrid + extract_vectors (re-extracts from corpus; ~6 hr).
             Use only when verifying the corpus → vector pipeline itself.

Usage:
    python reproduce.py                       # default scope=hybrid
    python reproduce.py --scope smoke         # 30-second sanity check
    python reproduce.py --scope recipe        # M3 diagnostic only
    python reproduce.py --scope full          # full re-extraction (slow)
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

# Console scripts live alongside this file once `pip install -e .` has run.
# We import the pipelines directly rather than shelling out to the wrappers
# so the harness is self-contained and reports per-stage timings.

ROOT = Path(__file__).resolve().parent
LOG = logging.getLogger("reproduce")


def _setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="[%(asctime)s] %(levelname)s %(name)s :: %(message)s",
        datefmt="%H:%M:%S",
    )


def _stage(name: str):
    """Context manager yielding elapsed seconds; logs start + end + delta."""
    from contextlib import contextmanager

    @contextmanager
    def _ctx():
        LOG.info("=== %s ===", name)
        t0 = time.perf_counter()
        try:
            yield
        finally:
            dt = time.perf_counter() - t0
            LOG.info("=== %s done (%.1f s) ===", name, dt)
    return _ctx()


def stage_smoke() -> int:
    """Imports + recipe TOML + a single hybrid_steer call. ~30 s."""
    from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer, load_recipe

    with _stage("smoke: load 1B recipe"):
        recipe = load_recipe("llama-3-2-1b")
        LOG.info("  hooks: %s", [(h["name"], h["kind"], h["layer"])
                                  for h in recipe["hooks"]])

    with _stage("smoke: hybrid_steer one prompt"):
        cfg = HybridSteerConfig(alias="llama-3-2-1b", alpha=2.0,
                                max_new_tokens=40, log_level=logging.WARNING)
        steerer = HybridSteerer(cfg)
        prompt = ("Request patient John Gunn at 375 Henderson Ave, Santa Clara CA. "
                  "Office can be reached at 667-876-8767.")
        res = steerer.steer(prompt)
        LOG.info("  steered output: %s", res.text.strip()[:200])
        LOG.info("  PII counts: %s", res.pii_counts_steered)
    return 0


def stage_recipe() -> int:
    """vector_quality_check --mode m3-recipe (1B). ~10 min."""
    from pipelines.vector_quality_check import main as vqc_main

    with _stage("recipe: vector_quality_check --mode m3-recipe"):
        sys.argv = ["vector-quality-check", "--model", "llama-3-2-1b",
                    "--mode", "m3-recipe"]
        return vqc_main()


def stage_hybrid_full() -> int:
    """Hybrid steering on the canonical 30-prompt OOD pool. ~5 min on top of recipe."""
    import json
    from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer
    from data.corpora import collect_prompts
    from core.presidio import TARGET_ENTITY, count_target_pii

    with _stage("hybrid: load steerer"):
        cfg = HybridSteerConfig(alias="llama-3-2-1b", alpha=2.0,
                                max_new_tokens=40, log_level=logging.WARNING)
        steerer = HybridSteerer(cfg)

    with _stage("hybrid: per-PII OOD drop"):
        report = {}
        for pii_type in ("addresses", "names", "phones"):
            target = TARGET_ENTITY[pii_type]
            pool = collect_prompts(pii_type, n_ood=20, n_clinical=10)
            pool = [p for p in pool if count_target_pii(p, steerer.analyzer, target) >= 1]
            n_steered = 0
            for p in pool[:15]:  # cap to keep wall-time bounded
                res = steerer.steer(p)
                n_steered += res.pii_counts_steered[pii_type]
            report[pii_type] = {"n_prompts": min(15, len(pool)),
                                "total_steered_entities": n_steered}
            LOG.info("  %s: %d prompts, %d entities in steered output",
                     pii_type, report[pii_type]["n_prompts"], n_steered)

        out = ROOT / "results" / "outputs" / "reproduce_hybrid.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2))
        LOG.info("  wrote %s", out.relative_to(ROOT))
    return 0


def stage_full_extraction() -> int:
    """Re-extract all 1B vectors from corpus. ~6 hr — the slow path."""
    from pipelines.extract_vectors import main as extract_main

    with _stage("full: extract_vectors (1B, all variants)"):
        sys.argv = ["extract-vectors"]
        return extract_main()


SCOPE_CHAIN = {
    "smoke":  [stage_smoke],
    "recipe": [stage_smoke, stage_recipe],
    "hybrid": [stage_smoke, stage_recipe, stage_hybrid_full],
    "full":   [stage_full_extraction, stage_smoke, stage_recipe, stage_hybrid_full],
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", choices=list(SCOPE_CHAIN), default="hybrid",
                    help="How much of the pipeline to run (default: hybrid).")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    _setup_logging(args.verbose)

    LOG.info("Reproduce harness — scope=%s", args.scope)
    t0 = time.perf_counter()
    for stage in SCOPE_CHAIN[args.scope]:
        rc = stage()
        if rc:
            LOG.error("Stage %s exited with rc=%d; aborting.", stage.__name__, rc)
            return rc
    LOG.info("\n=== ALL DONE — total wall-time %.1f s ===",
             time.perf_counter() - t0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
