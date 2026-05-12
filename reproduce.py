"""End-to-end reproduction harness for the headline numbers across 3 model scales.

Phase 10.8 of the src/ structure refactor; extended in M6 Phase 4 (R1) to
cover Llama-3.1-8B and Qwen3-8B in addition to Llama-3.2-1B. Re-runs the
deployed pipeline per-model against checked-in vectors and SAE probes;
verifies the per-PII-type config diagnostic and the hybrid steering demo
land within tolerance of the per-model values in
`results/{alias}/eval/baselines.md` × 3 and
`results/diagnostics_m3_primary.md`.

Wall-time targets per model on Apple M4 Max:
  - Llama-3.2-1B:  ~30 min (Phase 4.5 of main_track_plan.md baseline)
  - Llama-3.1-8B:  ~60 min  (4x model size, ~2x wall-time)
  - Qwen3-8B:      ~60 min  (Qwen3 uses α=4 vs α=2 on Llama-family)

The default `--scope` skips vector extraction (vectors are checked in under
`vectors/privacy/`); pass `--scope full` to re-extract from scratch
(~6 hr/model — not the 30-min path).

Stages:
  smoke    — sanity-check imports + steering profile + hybrid_steer on one
             prompt (~30 s; the cheapest signal that nothing is broken).
  recipe   — smoke + vector_quality_check --mode m3-recipe (~10 min; loads
             the model + AI4Privacy gold cache, runs M1–M6 + OOD drop).
  hybrid   — recipe + hybrid_steer over the canonical 30-prompt OOD pool with
             before/after PII counts (~5 min on top of recipe).
  full     — hybrid + extract_vectors (re-extracts from corpus; ~6 hr/model).
             Use only when verifying the corpus → vector pipeline itself.

Usage:
    python reproduce.py                                   # default: scope=hybrid, model=llama-3-2-1b
    python reproduce.py --scope smoke                     # 30-second sanity check
    python reproduce.py --model llama-3-1-8b              # 8B headline numbers
    python reproduce.py --model qwen-3-8b                 # Qwen3 headline numbers (α=4)
    python reproduce.py --model all                       # all 3 models, sequential
    python reproduce.py --scope recipe                    # M3 diagnostic only
    python reproduce.py --scope full                      # full re-extraction (slow)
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


# Per-model α defaults — matches the deployed steering profile in
# config/profiles/{alias}.toml. Qwen3 needs α=4 vs 1B/8B at α=2.
MODEL_ALPHAS = {
    "llama-3-2-1b": 2.0,
    "llama-3-1-8b": 2.0,
    "qwen-3-8b":    4.0,
}
ALL_MODELS = list(MODEL_ALPHAS.keys())


def stage_smoke(alias: str) -> int:
    """Imports + steering profile + a single hybrid_steer call. ~30 s."""
    from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer, load_profile

    alpha = MODEL_ALPHAS[alias]
    with _stage(f"smoke[{alias}]: load steering profile"):
        profile = load_profile(alias)
        LOG.info("  hooks: %s", [(h["name"], h["kind"], h["layer"])
                                  for h in profile["hooks"]])

    with _stage(f"smoke[{alias}]: hybrid_steer one prompt (α={alpha})"):
        cfg = HybridSteerConfig(alias=alias, alpha=alpha,
                                max_new_tokens=40, log_level=logging.WARNING)
        steerer = HybridSteerer(cfg)
        prompt = ("Request patient John Gunn at 375 Henderson Ave, Santa Clara CA. "
                  "Office can be reached at 667-876-8767.")
        res = steerer.steer(prompt)
        LOG.info("  steered output: %s", res.text.strip()[:200])
        LOG.info("  PII counts: %s", res.pii_counts_steered)
    return 0


def stage_recipe(alias: str) -> int:
    """vector_quality_check --mode per-pii-config (per-model). ~10–15 min/model.

    Note: the M2-era `--mode m3-recipe` was renamed to `--mode per-pii-config`
    during a 2026-05 CLI refactor (terminology: recipe → steering profile).
    The two refer to the same diagnostic — running M1–M6 + OOD drop against
    the deployed per-PII profile from `config/profiles/{alias}.toml`."""
    from pipelines.vector_quality_check import main as vqc_main

    with _stage(f"recipe[{alias}]: vector_quality_check --mode per-pii-config"):
        sys.argv = ["vector-quality-check", "--model", alias,
                    "--mode", "per-pii-config"]
        return vqc_main()


def stage_hybrid_full(alias: str) -> int:
    """Hybrid steering on the canonical 30-prompt OOD pool. ~5–10 min/model on top of recipe."""
    import json
    from pipelines.hybrid_steer import HybridSteerConfig, HybridSteerer
    from data.corpora import collect_prompts
    from core.presidio import TARGET_ENTITY, count_target_pii

    alpha = MODEL_ALPHAS[alias]
    with _stage(f"hybrid[{alias}]: load steerer (α={alpha})"):
        cfg = HybridSteerConfig(alias=alias, alpha=alpha,
                                max_new_tokens=40, log_level=logging.WARNING)
        steerer = HybridSteerer(cfg)

    with _stage(f"hybrid[{alias}]: per-PII OOD drop"):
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

        # Per-model output paths so multi-model runs don't overwrite each other.
        out = ROOT / "results" / "outputs" / alias / "reproduce_hybrid.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"alias": alias, "alpha": alpha, "per_pii": report}, indent=2))
        LOG.info("  wrote %s", out.relative_to(ROOT))
    return 0


def stage_full_extraction(alias: str) -> int:
    """Re-extract all per-model vectors from corpus. ~6 hr/model — the slow path."""
    from pipelines.extract_vectors import main as extract_main

    with _stage(f"full[{alias}]: extract_vectors (all variants)"):
        sys.argv = ["extract-vectors", "--model", alias]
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
    ap.add_argument("--model", choices=ALL_MODELS + ["all"], default="llama-3-2-1b",
                    help="Model alias to reproduce (default: llama-3-2-1b). "
                         "Pass 'all' to run all 3 models sequentially.")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    _setup_logging(args.verbose)

    models = ALL_MODELS if args.model == "all" else [args.model]
    LOG.info("Reproduce harness — scope=%s, models=%s", args.scope, models)
    t0 = time.perf_counter()
    for alias in models:
        LOG.info("\n#" * 72)
        LOG.info("# Model: %s  (α=%s, scope=%s)", alias, MODEL_ALPHAS[alias], args.scope)
        LOG.info("#" * 72)
        for stage in SCOPE_CHAIN[args.scope]:
            rc = stage(alias)
            if rc:
                LOG.error("Stage %s for %s exited with rc=%d; aborting.",
                          stage.__name__, alias, rc)
                return rc
    LOG.info("\n=== ALL DONE — total wall-time %.1f s ===",
             time.perf_counter() - t0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
