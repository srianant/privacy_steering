# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

Activation steering for PII suppression (addresses, names, phones) across Llama-3.2-1B, Llama-3.1-8B, and Qwen3-8B-Base, plus CASEVal, a cross-corpus audit of steering-vector cosines.

**Status (2026-12-17).** Repository cleaned for the public release on 2026-12-17: everything that is not DAI work (the ACL, JUDGe and `main.tex` builds, legacy results and figures, baselines, launchers, notebooks, old docs) now lives under `archive/`, which is gitignored and local only; the pre-clean-up tree is the tag `dai-camera-ready-pre-cleanup`. Accepted at the DAI Workshop, AAAI 2027; the paper of record is the camera-ready build in `paper/aaai/` (de-anonymised; changes for the reviewers are listed in `paper/aaai/BUILD.md`). It was submitted as the anonymous workshop submission in `paper/aaai/` ("Four Checks before Deploying a Steering Vector"): four pipeline artifacts found in our own steering pipeline, the check derived from each, a known-answer validation of CASEVal, and the one effect that survives. Build steps and the AAAI-27 kit rules it must keep (captions under tables, 9 pt minimum, body within 7 pages, nothing outside the PDF) are in `paper/aaai/BUILD.md`; numbers and tables come from `scripts/paper_fragments.py`, never by hand. The ACL, JUDGe and `main.tex` builds are archived under `archive/paper/` (tracked, superseded). Their central claim, that the cos = 0.994 between the 1B addresses and formality vectors was "corpus-driven", was wrong: the cosine is a BOS-token pooling artifact (masked-mean pooling averaged the BOS position in; see `audit/red_flags.md`). Do not reuse any cosine computed from a Llama masked-mean vector, and do not restate the archived papers' framing.

## Commands

```bash
source .venv/bin/activate            # or: .venv/bin/python directly
export PYTHONPATH=src                # required for python -m <module> and scripts/

python scripts/verify_env.py         # env sanity: imports, devices, CLI registration, fast tests

# Reproduction harness (staged scopes)
python reproduce.py --scope smoke            # ~30 s wiring check
python reproduce.py --scope hybrid           # default; ~45 min/model
python reproduce.py --scope figures          # regenerate Figure 2, the gate-sensitivity table and every number macro/table (no model run)
python reproduce.py --model all              # all three backbones

# Tests
pytest -m "not slow and not needs_api"       # fast suite
pytest tests/pipelines/test_hybrid_steer_helpers.py::test_name   # single test
# markers: slow (loads a model), needs_api (ANTHROPIC_API_KEY)

mypy                                          # scoped: only the files pinned in pyproject

# Numbers + mechanism lint — run after ANY edit to a paper/*.tex file
.venv/bin/python scripts/check_numbers.py    # ratio/CI tokens sourced in results/claims_manifest.json; causal sentences need \mech{key}

# Deployed-vector provenance (also the first step of `reproduce.py --scope smoke`)
PYTHONPATH=src .venv/bin/python scripts/verify_vectors.py --strict   # recomputes every deployed vector from its cache

# Paper build (basictex; no algorithms package): earlier builds live in the local-only archive/ and are not rebuilt
cd paper/aaai && pdflatex main && bibtex main && pdflatex main && pdflatex main   # the submission; see paper/aaai/BUILD.md
```

Console scripts (after `pip install -e .`): `layer-sweep`, `vector-quality-check`, `hybrid-steer`, `extract-vectors`, and one per evaluation metric (see `[project.scripts]` in pyproject.toml). Pipelines can also run as `python -m pipelines.<name>` / `python -m eval.<name>` / `python -m audit.<name>` with `PYTHONPATH=src`.

Git: vectors and some binaries are LFS-tracked — always pair `git pull` with `git lfs fetch --all && git lfs checkout` (`git lfs pull` alone has silently failed here).

## Architecture

`src/` is a flat namespace root (`core/`, `data/`, `metrics/`, `pipelines/`, `audit/`, `eval/`, `sae/`, `viz/`); `cli/` holds entry-point shims only.

**The deployed steering path** (the thing most edits touch):
- `config/profiles/{alias}.toml` — per-model *steering profile* (never call it a "recipe"): a list of `[[hooks]]`, each pinning `pii_type`, `layer`, corpus `variant`/`method`, `norm`, optional per-hook `alpha` (Qwen3 uses α=4; 1B/8B default α=2), and `profile_status` (`deployed`/`candidate`).
- `src/pipelines/hybrid_steer.py` loads the profile and resolves vectors from `vectors/privacy/{pii}/pii_varying__{method}__{variant}[__{alias}]/layer_NN_{norm}.pt` (default alias `llama-3-2-1b` omits the suffix).
- `src/core/hooks.py` subtracts `alpha * vec` at the output of block `layer-1` (`"L03"` ⇒ `model.model.layers[2]`; `layer=0` hooks the embedding).
- **The deployed vector form is the L2-normalised `norm` variant; α is calibrated against unit-norm vectors.** Raw (`raw`) and centroid-residualised (`meanc`) variants exist per layer for diagnostics only.
- **Pooling.** `core.activations.forward_batch_multi` supports `last`, `mean` (masked mean, BOS position included: the legacy form, BOS-contaminated on Llama) and `mean_nobos` (BOS positions excluded; equals `mean` on Qwen3, which has no BOS). Every extraction writes `provenance.json` next to its vectors; `scripts/verify_vectors.py` checks the saved vectors against their caches. As of 2026-10-21 the 1B deployed vectors are `mean` and the 8B ones are `last`; Track A of the plan re-extracts all three models under one pooling.
- Model aliases and layer counts live in `config/model.toml`. Layer-count trap: Qwen3-8B has 36 blocks ⇒ **37** residual sweep points (1B: 17, 8B: 33).

**CASEVal audit**: canonical thresholds + firing engine in `src/audit/caseval.py` (single source of truth; dims 1–2 fire only when *both* corpora exceed threshold). Its known-answer validation is `audit/caseval_known_answer/`.

**Results layout**: `results/{alias}/layer_sweep*/` sweep reports, `results/{alias}/safety_n500__{prefix,content}.*` toxicity runs, `results/analysis/` cross-model, `results/judge_agreement_v2/`, `results/claims_manifest.json`. `results/outputs/` is raw JSON and gitignored except `*/layer_sweep/*__n40__s2.json`, the re-sweep outputs the gate tables and Figure 2b are recomputed from. Legacy results and `results/figs/` are in `archive/repo_pre_dai/`.

## Mechanism and contradiction discipline (2026-10-21, after the BOS episode)

The 0.994 "corpus-driven" explanation survived months of review because every check verified that numbers were *sourced*, never that the *explanation* was true, and because a contradicting measurement (same pair, −0.03 under last-token pooling, July 2026) was rationalised instead of tested. These rules exist to stop that class of error:

1. **No causal sentence without its counterfactual.** "X is driven by / caused by / explained by / an artifact of Y" may appear in a paper only with `\mech{key}`, where `key` in the `mechanisms` section of `results/claims_manifest.json` points to a protocol that stated the prediction *before* the run and to the result of removing Y. `scripts/check_numbers.py` fails otherwise. Without that artifact the sentence is "consistent with".
2. **Contradictions are tasks.** Two measurements of the same quantity that disagree beyond noise get a row in `audit/red_flags.md` (values, sources, deciding test) *before* anyone writes an explanation of the gap, and no document explains it until the test has run.
3. **Provenance checks go to the tensors.** A claim about a vector is checked by loading the vector and its activation cache (`scripts/verify_vectors.py`), never by reading a results markdown. `reproduce.py --scope smoke` runs the check in strict mode.
4. **Predictions before runs.** Any experiment behind a headline number gets a committed protocol file (predictions and falsification conditions, dated, amend-only). The author runs the script for a headline number once themselves.
5. **Every results file states its pooling.** Model, pooling, BOS handling, vector form and extraction commit, read from the bucket's `provenance.json`.
6. **No numbers in agent memory.** Memory notes hold decisions, rules and file pointers; a number or mechanism recalled from memory is a claim to recompute, never a source.
7. **Claims about other papers are checked against their full text (added 2026-11-12).** A reference check proves a paper exists, not that our sentence about it is true: "each of the four failures would have passed those evaluations' headline metrics" sat in Related Work although AxBench scores fluency. Any negative or counterfactual claim about cited work ("none reports", "not scored", "does not measure", "would have passed/missed", "no prior work", "first to") carries `\lit{key}`, where `key` in the `literature` section of `results/claims_manifest.json` holds the bib key, the verbatim passage or the full-text search terms with hit counts, the source URL and version, and the date read. `scripts/check_numbers.py` fails otherwise. An abstract is never enough; write "does not report X", never "would have passed X", unless the experiment was run; positive descriptions are not linted but are verified the same way.

## Numbers provenance discipline (load-bearing)

- Every drift-prone numeric claim in any `paper/*.tex` file maps to a source artifact via `results/claims_manifest.json`; `scripts/check_numbers.py` enforces it. When adding a number to the paper, register its token + source in the manifest.
- The audit trail lives in `audit/`: `red_flags.md` (open contradictions and their deciding tests), `bos_pooling/` and `caseval_known_answer/` (committed protocols, scripts, results). Update these when paper numbers change.
- **Safety reproducibility trap**: the archived papers' toxicity numbers reproduce only against the paper-era vectors (`archive/repo_pre_dai/results/{alias}/safety_n500__papervec.parquet`, local only). The DAI paper's toxicity numbers come from `results/{alias}/safety_n500__{prefix,content}.parquet` via `audit/bos_pooling/score_h7.py`.
- When fixing a methodology defect, preserve pre-fix artifacts as `{path}__pre_{fix_tag}/` so before/after deltas remain citable.

## Conventions

- Terminology: "**committed** criteria/protocol" (never "pre-registered"); "**steering profile**" (never "recipe"); "**resamples**" in manuscript prose (code keeps `seed`). Headline counts: "**8 of 9** deployed cells" (the 7–8 hedge is retired), "27 of 46 sweep configurations" — *cell* = (model × PII), *sweep configuration* = (bucket × PII); never attach 9 and 46 to the same noun.
- RQ2 framing: lead with the sweep-cleanness positives (27/46, 8 of 9); the 0/46 depth-band outcome is a committed-falsification sub-finding under RQ-A/limitations, never the RQ2 headline.
- Any PNG written under `results/figs/` must carry an embedded italic one-line caption via `core.fig_utils.add_interpretation` (call after `tight_layout()`, before `savefig()`). The paper's own figures live in `paper/figures/`.
- Notebooks are archived (`archive/repo_pre_dai/notebooks/`); there is no src/notebook pair to keep in step.
- `project_plan/` is gitignored (internal); `archive/` is gitignored too (superseded papers and pre-DAI work). Never link tracked docs to `project_plan/` or `archive/` paths, and never leak internal milestone tokens (M1/M2/M3 etc.) into code, CLI flags, output paths, or public docs.
- Everything under `archive/` is historical and carries superseded claims by design; nothing in it is of record, and it is not published.
