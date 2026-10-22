# Environment Verification — privacy-steering

**Date**: 2026-05-11 · **Scope**: smoke test (per M6 Phase 2 kickoff decision) · **Companion artefact**: [env_verified.txt](env_verified.txt)

This document describes the verification protocol run on the project's working environment. The captured run output lives in [env_verified.txt](env_verified.txt); this companion explains *what* is verified and *why*. Together they discharge roadmap M1 deliverable #3.

---

## What is verified

[scripts/verify_env.py](../scripts/verify_env.py) checks seven sections and exits non-zero if any fails. The smoke-scope contract is **install + imports + devices + model presence + CLI registration + fast tests**; explicitly out-of-scope is loading a backbone model (covered by `R2 verification log` (internal planning doc; not in the public repo) in M6 Phase 4 W-R).

| § | Section | What it proves |
|---|---|---|
| 1 | Platform / Python | Python version + OS/arch; identifies the venv being verified |
| 2 | Critical imports + versions | All 11 load-bearing packages import cleanly: `torch`, `transformers`, `mlx.core`, `sae_lens`, `spacy`, `presidio_analyzer`, `anthropic`, `numpy`, `scipy`, `pandas`, `matplotlib` |
| 3 | Devices (MPS / MLX) | `torch.backends.mps.is_available()` + `mlx.core.default_device()` — the hardware backends the pipelines target on Apple Silicon |
| 4 | spaCy model presence | `en_core_web_lg` loadable (Presidio NER backbone + token-position diagnostics) |
| 5 | Project CLI entry points | The 4 main pipelines (`extract-vectors`, `layer-sweep`, `hybrid-steer`, `orthogonalize`) registered via `pip install -e .` — `--help` smoke runs cleanly |
| 6 | Fast pytest suite | Full default-marker test run + coverage gate at 65 % |
| 7 | Env-var presence | `HF_TOKEN` + `ANTHROPIC_API_KEY` — presence-only (values are **never read or logged** per the project's never-store-credentials rule) |

---

## How to run

From the repository root, with the project venv active:

```bash
.venv/bin/python scripts/verify_env.py 2>&1 | tee docs/env_verified.txt
```

Non-zero exit code → one or more sections failed. The captured `.txt` is human-readable plain text suitable for reproducibility-appendix inclusion.

**Critical**: the script must be invoked with `.venv/bin/python` (or an equivalent venv-internal Python), not the shell-resolved `python`. The first-attempt run during M6 Phase 2 (2026-05-11) hit this pitfall — the shell's `python` resolved to an unrelated venv with x86-architecture numpy, producing 5/7 false-FAIL sections. Subprocess invocations inside the script now resolve `pytest` and the project CLIs via `sys.executable` so they inherit the verifying venv, but the *outer* invocation of the script itself still depends on the caller picking the right Python.

---

## Latest captured run

The run captured in [env_verified.txt](env_verified.txt) is dated 2026-05-11. Headline result:

```
7/7 sections passed.
```

Notable observations from that run:

- **Python**: 3.13.9 (arm64 Darwin 25.4.0)
- **Devices**: MPS available (`is_built=True`); MLX default device is `gpu:0` (Apple Silicon GPU)
- **Key package versions**: torch 2.11.0, transformers 4.57.6, mlx 0.31.1, sae_lens 6.39.0, spacy 3.8.14, numpy 2.4.4
- **Test suite**: 223 tests pass in ~77 seconds (full default-marker suite — broader than the pre-push hook's filtered fast suite, which runs 205 tests)
- **Env-vars**: `HF_TOKEN` + `ANTHROPIC_API_KEY` flagged WARN (unset at run time) — not a FAIL because pipelines degrade gracefully without them, and the verification scope explicitly avoids reading secret values

The 2 warnings in the pytest summary are pre-existing (one `ConstantInputWarning` in `tests/metrics/test_spearman.py` from a constant-input edge case; one DeprecationWarning) — they do not block the gate.

---

## Re-run cadence

This verification should be re-run:

- After any change to `pyproject.toml`, `requirements*.txt`, or `setup.py` (dependency surface changed)
- After a fresh `pip install -e .` or venv rebuild (install path changed)
- Before any pre-submission archive of the codebase (catch dependency drift)
- As part of the final reproducibility check during M6 W-R Phase 4 (R2 step)

The capture-to-`docs/env_verified.txt` step overwrites the prior run. Older runs are preserved in git history if needed.

---

## Roadmap acceptance

Per 8-week roadmap §2.5 M1 deliverable #3:

> **`environment_verified.txt`**: a one-shot verification confirming MPS backend, MLX, sae-lens, spaCy/Presidio, and a successful Llama-3.2-1B forward pass.

This artefact satisfies the deliverable for everything **except** the explicit Llama-3.2-1B forward pass (deferred to R2 in Phase 4 — that step times one prompt end-to-end and captures the result). The smoke-scope decision was made at M6 Phase 2 kickoff (2026-05-11); the rationale is that the forward-pass step takes minutes of real wall-time and is more usefully covered by R2's full reproducibility verification log than by a paper-trail smoke.

If a venue reviewer requests the literal forward-pass timing as part of M1 acceptance, that can be added to `verify_env.py` as an opt-in `--full` flag (~30 min addition).
