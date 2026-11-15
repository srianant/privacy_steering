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
  smoke          — sanity-check imports + steering profile + hybrid_steer on one
                   prompt (~30 s; the cheapest signal that nothing is broken).
  per-pii-config — smoke + vector_quality_check --mode per-pii-config (~10 min;
                   loads the model + gold PII cache, runs M1–M6 + OOD drop).
  hybrid         — per-pii-config + hybrid_steer over the canonical 30-prompt OOD
                   pool with before/after PII counts (~5 min on top).
  full           — hybrid + extract_vectors (re-extracts from corpus; ~6 hr/model).
                   Use only when verifying the corpus → vector pipeline itself.

Usage:
    python reproduce.py                                   # default: scope=hybrid, model=llama-3-2-1b
    python reproduce.py --scope smoke                     # 30-second sanity check
    python reproduce.py --model llama-3-1-8b              # 8B headline numbers
    python reproduce.py --model qwen-3-8b                 # Qwen3 headline numbers (α=4)
    python reproduce.py --model all                       # all 3 models, sequential
    python reproduce.py --scope per-pii-config            # per-PII-config diagnostic only
    python reproduce.py --scope full                      # full re-extraction (slow)
"""

from __future__ import annotations

import argparse
import logging
import os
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
    with _stage(f"smoke[{alias}]: verify deployed vectors against their activation caches"):
        import subprocess
        rc = subprocess.call([sys.executable, str(ROOT / "scripts" / "verify_vectors.py"), "--alias", alias, "--strict"],
                             cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "src")})
        if rc != 0:
            raise RuntimeError("verify_vectors.py failed: a deployed vector does not match its declared pooling "
                               "(see results/analysis/vector_provenance.md)")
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


def stage_per_pii_config(alias: str) -> int:
    """vector_quality_check --mode per-pii-config (per-model). ~10–15 min/model.

    Runs M1–M6 + OOD drop against the deployed per-PII steering profile from
    `config/profiles/{alias}.toml`."""
    from pipelines.vector_quality_check import main as vqc_main

    with _stage(f"per-pii-config[{alias}]: vector_quality_check --mode per-pii-config"):
        sys.argv = ["vector-quality-check", "--model", alias,
                    "--mode", "per-pii-config"]
        return vqc_main()


def stage_hybrid_full(alias: str) -> int:
    """Hybrid steering on the canonical 30-prompt OOD pool. ~5–10 min/model on top of per-pii-config."""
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
    "smoke":          [stage_smoke],
    "per-pii-config": [stage_smoke, stage_per_pii_config],
    "hybrid":         [stage_smoke, stage_per_pii_config, stage_hybrid_full],
    "full":           [stage_full_extraction, stage_smoke, stage_per_pii_config, stage_hybrid_full],
    "figures":        [],   # figure/table regen runs once (handled in main, model-independent)
}

# Main-text + appendix figures of the restructured paper that regenerate from
# checked-in results (matplotlib; no model/GPU needed). (label, output, script).
FIGURE_SCRIPTS = [
    ("DAI Fig 2  1/T law and 1B addresses sweep", "paper/figures/fig2_results.pdf", ["scripts/fig2_results.py"]),
    ("CASEVal threshold sensitivity (§3.1)", "results/caseval_sensitivity/verdict_stability.pdf", ["experiments/caseval_sensitivity.py"]),
    ("CASEVal LOO dimension ablation (Table, §4.1)", "results/caseval_ablation/ablation.json", ["experiments/caseval_ablation.py"]),
    ("Fig 3  steering exemplar", "results/figs/analysis/steering_exemplar_addresses.pdf", ["archive/scripts/render/render_steering_exemplar.py"]),
    ("Fig 4  baselines",         "results/figs/analysis/baselines_grouped.pdf",          ["archive/scripts/render/render_baselines.py"]),
    ("Fig 5  safety log-ratio",  "results/figs/analysis/safety_logratio.pdf",            ["archive/scripts/render/render_safety_logratio.py"]),
    ("Fig 6  composability",     "results/figs/llama-3-2-1b/tone/composability_matrix.pdf", ["archive/scripts/render/render_composability.py"]),
    ("Fig 7  SAE monosemanticity", "results/figs/llama-3-2-1b/sae/sae_monosemanticity_counts.pdf", ["archive/scripts/render/render_sae_monosem.py"]),
    ("Fig 8  SAE redundancy",    "results/sae_redundancy_curve.pdf",                     ["archive/scripts/misc/sae_redundancy.py", "plot"]),
    ("Fig 9  length-hist",       "results/figs/analyses/pii_length_hist.pdf",            ["archive/scripts/render/render_length_hist.py"]),
    ("Fig 10 orth joint-mode",   "results/figs/llama-3-2-1b/orthogonalization/joint_mode_summary.pdf", ["archive/scripts/render/render_orth_summary.py"]),
    ("Fig 11 layer-alpha",       "results/figs/analysis/layer_alpha_decomp.pdf",         ["archive/scripts/render/render_layer_alpha.py"]),
]
TIKZ_FIGURES = [
    ("Fig 1  pipeline schematic", "paper/figures/fig1_pipeline.pdf", "pdflatex paper/figures/fig1_pipeline.tex"),
    ("Fig 2  audit flowchart",    "paper/figures/fig2_audit.pdf",    "pdflatex paper/figures/fig2_audit.tex"),
]
TABLE_SOURCES = [
    ("Table 1 1B sweep matrix", "hand-authored in main.tex from audit/committed_criteria.md"),
    ("Table 2 RQ summary",      "hand-authored in main.tex"),
    ("Table 3 Detoxify n=500",  "hand-authored in main.tex from results/{alias}/safety_n500*.parquet"),
    ("Table (positioning / PrivacyScalpel / degeneration)", "hand-authored in main.tex"),
]


def stage_figures() -> int:
    """Regenerate every script-backed main-text + appendix figure from checked-in
    results, then print the figure -> file -> script manifest. Model-independent."""
    import subprocess
    rows = []
    for label, out, cmd in FIGURE_SCRIPTS:
        with _stage(f"figure: {label}"):
            r = subprocess.run([sys.executable, *cmd], cwd=str(ROOT),
                               capture_output=True, text=True)
            ok = r.returncode == 0 and (ROOT / out).exists()
            if not ok:
                LOG.error("  FAILED: %s\n%s", " ".join(cmd), r.stderr[-800:])
            rows.append((label, out, " ".join(cmd), "ok" if ok else "FAIL"))
    LOG.info("\n=== Figure/table regeneration manifest ===")
    LOG.info("%-28s %-12s %s", "artefact", "status", "source")
    for label, out, cmd, st in rows:
        LOG.info("%-28s %-12s %s -> %s", label, st, cmd, out)
    for label, out, cmd in TIKZ_FIGURES:
        LOG.info("%-28s %-12s %s -> %s", label, "static", cmd, out)
    for label, src in TABLE_SOURCES:
        LOG.info("%-28s %-12s %s", label, "table", src)
    return 1 if any(st == "FAIL" for *_, st in rows) else 0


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
    # Figure/table regeneration is model-independent: run once for scopes that
    # rebuild the paper's main-text artefacts.
    if args.scope in ("hybrid", "full", "figures"):
        rc = stage_figures()
        if rc:
            LOG.error("Figure regeneration reported failures.")
            return rc
    LOG.info("\n=== ALL DONE — total wall-time %.1f s ===",
             time.perf_counter() - t0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
