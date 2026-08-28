# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

CASEVal — a five-dimension cross-corpus audit protocol for activation-steering claims, validated through a privacy-steering (PII suppression) case study across Llama-3.2-1B, Llama-3.1-8B, and Qwen3-8B-Base. **CASEVal is the contribution; privacy steering is the case study** — keep that framing in all prose. The paper of record is `paper/main.tex` (+ `paper/appendix.tex`).

## Commands

```bash
source .venv/bin/activate            # or: .venv/bin/python directly
export PYTHONPATH=src                # required for python -m <module> and scripts/

python scripts/verify_env.py         # env sanity: imports, devices, CLI registration, fast tests

# Reproduction harness (staged scopes)
python reproduce.py --scope smoke            # ~30 s wiring check
python reproduce.py --scope hybrid           # default; ~45 min/model
python reproduce.py --scope figures          # regenerate all script-backed paper figures/tables
python reproduce.py --model all              # all three backbones

# Tests
pytest -m "not slow and not needs_api"       # fast suite
pytest tests/pipelines/test_hybrid_steer_helpers.py::test_name   # single test
# markers: slow (loads a model), needs_api (ANTHROPIC_API_KEY)

mypy                                          # scoped: only the files pinned in pyproject

# Numbers lint — run after ANY numeric edit to paper/main.tex
.venv/bin/python scripts/check_numbers.py    # every ratio/CI token must be sourced in results/claims_manifest.json

# Paper build (basictex; no algorithms package available — main.tex has its own algo env)
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
cd paper/figures && pdflatex fig1_pipeline.tex   # TikZ figures compile standalone
```

Console scripts (after `pip install -e .`): `layer-sweep`, `vector-quality-check`, `hybrid-steer`, `extract-vectors`, and one per evaluation metric (see `[project.scripts]` in pyproject.toml). Pipelines can also run as `python -m pipelines.<name>` / `python -m eval.<name>` / `python -m audit.<name>` with `PYTHONPATH=src`.

Git: vectors and some binaries are LFS-tracked — always pair `git pull` with `git lfs fetch --all && git lfs checkout` (`git lfs pull` alone has silently failed here).

## Architecture

`src/` is a flat namespace root (`core/`, `data/`, `metrics/`, `pipelines/`, `audit/`, `eval/`, `sae/`, `viz/`); `cli/` holds entry-point shims only.

**The deployed steering path** (the thing most edits touch):
- `config/profiles/{alias}.toml` — per-model *steering profile* (never call it a "recipe"): a list of `[[hooks]]`, each pinning `pii_type`, `layer`, corpus `variant`/`method`, `norm`, optional per-hook `alpha` (Qwen3 uses α=4; 1B/8B default α=2), and `profile_status` (`deployed`/`candidate`).
- `src/pipelines/hybrid_steer.py` loads the profile and resolves vectors from `vectors/privacy/{pii}/pii_varying__{method}__{variant}[__{alias}]/layer_NN_{norm}.pt` (default alias `llama-3-2-1b` omits the suffix).
- `src/core/hooks.py` subtracts `alpha * vec` at the output of block `layer-1` (`"L03"` ⇒ `model.model.layers[2]`; `layer=0` hooks the embedding).
- **The deployed vector form is the L2-normalised `norm` variant; α is calibrated against unit-norm vectors.** Raw (`raw`) and centroid-residualised (`meanc`) variants exist per layer for diagnostics only. Eq. 1 / Algorithm 1 / §3.2 of the paper all state this — keep them in sync with the code.
- Model aliases and layer counts live in `config/model.toml`. Layer-count trap: Qwen3-8B has 36 blocks ⇒ **37** residual sweep points (1B: 17, 8B: 33).

**CASEVal audit**: canonical thresholds + firing engine in `src/audit/caseval.py` (single source of truth; dims 1–2 fire only when *both* corpora exceed threshold). Threshold-sensitivity and leave-one-out ablation experiments live in `experiments/` and write to `results/caseval_sensitivity/` and `results/caseval_ablation/` — pure arithmetic over stored audit values, no model run.

**Results layout**: `results/{alias}/{pipeline}/*.md` per-model reports, `results/analysis/` cross-model, `results/outputs/` raw JSON, `results/figs/` figures (`paper/figs` symlinks here; `\graphicspath` covers both).

## Numbers provenance discipline (load-bearing)

- Every drift-prone numeric claim in `paper/main.tex` maps to a source artifact via `results/claims_manifest.json`; `scripts/check_numbers.py` enforces it. When adding a number to the paper, register its token + source in the manifest.
- The audit trail lives in `audit/`: `claim_audit.md` (full claim↔artifact audit), `traceability.md` (claim → artifact → script → regenerate command, per RQ), `paper_fix_queue.md` (staged paper edits and their status). Update these when paper numbers change.
- **Safety (RQ-C) reproducibility trap**: the paper's toxicity numbers (8B 2.3×, etc.) reproduce **only** against the paper-era vectors in `results/{alias}/safety_n500__papervec.parquet` — the deployed 8B/Qwen3 vectors were pinned to an older commit for this. A fresh extraction will NOT reproduce 2.3×. See the warning atop `results/README.md`.
- When fixing a methodology defect, preserve pre-fix artifacts as `{path}__pre_{fix_tag}/` so before/after deltas remain citable.

## Conventions

- Terminology: "**committed** criteria/protocol" (never "pre-registered"); "**steering profile**" (never "recipe"); "**resamples**" in manuscript prose (code keeps `seed`). Headline counts: "**8 of 9** deployed cells" (the 7–8 hedge is retired), "27 of 46 sweep configurations" — *cell* = (model × PII), *sweep configuration* = (bucket × PII); never attach 9 and 46 to the same noun.
- RQ2 framing: lead with the sweep-cleanness positives (27/46, 8 of 9); the 0/46 depth-band outcome is a committed-falsification sub-finding under RQ-A/limitations, never the RQ2 headline.
- Every PNG under `results/figs/` must carry an embedded italic one-line caption via `core.fig_utils.add_interpretation` (call after `tight_layout()`, before `savefig()`).
- Analysis `src/*.py` ↔ `notebooks/*.ipynb` pairs must be kept in lock-step when either changes.
- `project_plan/` is gitignored (internal); the public per-RQ evidence map is `docs/RQ_EVIDENCE.md`. Never link tracked docs to `project_plan/` paths, and never leak internal milestone tokens (M1/M2/M3 etc.) into code, CLI flags, output paths, or public docs.
- `docs/manuscript/` (38pp companion, deck) is historical and carries stale numbers by design; the submission of record is `paper/`.
