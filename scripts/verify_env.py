#!/usr/bin/env python3
"""Environment verification smoke test for the privacy-steering project.

L3 deliverable of M6 paper-trail track (M1 roadmap deliverable #3 scope: smoke
test scope per Phase 2 kickoff 2026-05-11).

Verifies install + critical imports + device availability + spaCy model presence
+ CLI entry-point registration + fast pytest suite + coverage gate. Does NOT
load a backbone model (Llama-3.2-1B forward-pass timing is covered by R2
verification log in Phase 4 W-R).

Run:
    python scripts/verify_env.py 2>&1 | tee docs/env_verified.txt

Exits non-zero on any failure. Output is human-readable plain text; reads
roughly like a CI gate report.

Per memory rule "never store credentials": this script never reads, prints,
or persists any API key, HF token, or secret value. Where env-vars are
checked, only presence (set / unset) is reported.
"""

from __future__ import annotations

import importlib
import importlib.metadata as metadata
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, Tuple

# --------------------------------------------------------------------------- #
# Reporting helpers                                                           #
# --------------------------------------------------------------------------- #

PASS = "OK"
FAIL = "FAIL"
WARN = "WARN"


def _print_header(title: str) -> None:
    print()
    print(f"== {title} ==")


def _row(label: str, status: str, detail: str = "") -> None:
    # Fixed-width label column for readability; mimics CI output.
    pad = max(1, 40 - len(label))
    dots = "." * pad
    line = f"[{status:^4}] {label}{dots} {detail}".rstrip()
    print(line)


def _check(label: str, fn: Callable[[], Tuple[str, str]]) -> bool:
    """Run a check. fn returns (status, detail). Returns True if PASS."""
    try:
        status, detail = fn()
    except Exception as exc:  # noqa: BLE001 — verification surface; catch all
        status, detail = FAIL, f"raised {type(exc).__name__}: {exc}"
    _row(label, status, detail)
    return status == PASS


# --------------------------------------------------------------------------- #
# Section 1 — Platform / Python                                               #
# --------------------------------------------------------------------------- #

def _platform_python() -> bool:
    _print_header("Platform / Python")
    all_pass = True
    _row("Python", PASS, f"{platform.python_version()} ({sys.executable})")
    _row("Platform", PASS, f"{platform.system().lower()} {platform.machine()} ({platform.release()})")
    _row("CWD", PASS, str(Path.cwd()))
    return all_pass


# --------------------------------------------------------------------------- #
# Section 2 — Critical imports + versions                                     #
# --------------------------------------------------------------------------- #

CRITICAL_PACKAGES = [
    # (import name, distribution name as it appears in pip metadata)
    ("torch", "torch"),
    ("transformers", "transformers"),
    ("mlx.core", "mlx"),
    ("sae_lens", "sae_lens"),
    ("spacy", "spacy"),
    ("presidio_analyzer", "presidio_analyzer"),
    ("anthropic", "anthropic"),
    ("numpy", "numpy"),
    ("scipy", "scipy"),
    ("pandas", "pandas"),
    ("matplotlib", "matplotlib"),
]


def _imports_and_versions() -> bool:
    _print_header("Critical imports + versions")
    all_pass = True
    for import_name, dist_name in CRITICAL_PACKAGES:
        def _do(import_name: str = import_name, dist_name: str = dist_name) -> Tuple[str, str]:
            importlib.import_module(import_name)
            try:
                ver = metadata.version(dist_name)
            except metadata.PackageNotFoundError:
                ver = "unknown"
            return PASS, f"v{ver}"
        if not _check(f"import {import_name}", _do):
            all_pass = False
    return all_pass


# --------------------------------------------------------------------------- #
# Section 3 — Devices (MPS / MLX)                                             #
# --------------------------------------------------------------------------- #

def _devices() -> bool:
    _print_header("Devices (MPS / MLX)")
    all_pass = True

    def _mps() -> Tuple[str, str]:
        import torch  # local import to avoid coupling to the earlier section
        avail = torch.backends.mps.is_available()
        built = torch.backends.mps.is_built()
        if avail:
            return PASS, f"is_available={avail} is_built={built}"
        return WARN, f"is_available=False is_built={built} (CUDA / CPU fallback expected)"

    def _mlx() -> Tuple[str, str]:
        import mlx.core as mx
        return PASS, f"default_device={mx.default_device()}"

    if not _check("torch.backends.mps", _mps):
        # WARN is acceptable on non-Apple hardware; not a hard failure
        pass
    if not _check("mlx.core.default_device", _mlx):
        all_pass = False
    return all_pass


# --------------------------------------------------------------------------- #
# Section 4 — spaCy model presence                                            #
# --------------------------------------------------------------------------- #

def _spacy_model() -> bool:
    _print_header("spaCy model presence")

    def _en_core_web_lg() -> Tuple[str, str]:
        import spacy
        nlp = spacy.load("en_core_web_lg")
        # Light sanity check — loaded pipeline has at least one component.
        n_components = len(nlp.pipe_names)
        return PASS, f"loaded; {n_components} pipeline components"

    return _check("en_core_web_lg loadable", _en_core_web_lg)


# --------------------------------------------------------------------------- #
# Section 5 — Project CLI entry points                                        #
# --------------------------------------------------------------------------- #

CLI_ENTRY_POINTS = [
    "extract-vectors",
    "layer-sweep",
    "hybrid-steer",
    "orthogonalize",
]


def _cli_help_smoke() -> bool:
    _print_header("Project CLI entry points (--help smoke)")
    all_pass = True
    venv_bin = Path(sys.executable).parent
    for cmd in CLI_ENTRY_POINTS:
        def _do(cmd: str = cmd) -> Tuple[str, str]:
            # Prefer the venv's bin/ over the shell PATH so the smoke runs the
            # CLI from the same environment as `python scripts/verify_env.py`.
            venv_path = venv_bin / cmd
            path_str = str(venv_path) if venv_path.exists() else shutil.which(cmd)
            if path_str is None:
                return FAIL, "not on PATH or venv/bin/ (pip install -e . needed?)"
            result = subprocess.run(
                [path_str, "--help"],
                check=False,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0 and result.stdout.strip():
                return PASS, f"--help OK ({len(result.stdout)} bytes; {path_str})"
            return FAIL, f"exit={result.returncode}"
        if not _check(f"{cmd} --help", _do):
            all_pass = False
    return all_pass


# --------------------------------------------------------------------------- #
# Section 6 — Fast pytest suite + coverage gate                               #
# --------------------------------------------------------------------------- #

def _pytest_fast() -> bool:
    _print_header("Fast pytest suite + coverage gate")

    def _do() -> Tuple[str, str]:
        start = time.perf_counter()
        # Use the same invocation as the pre-push hook: fast suite only, with
        # coverage gate at 65 %. The project's pyproject / setup.cfg already
        # encodes the marker selection and coverage threshold. Invoking via
        # `python -m pytest` (with `sys.executable`) inherits the venv that's
        # running this script — `pytest` on the shell PATH may resolve to a
        # different environment.
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--tb=no"],
            check=False,
            capture_output=True,
            text=True,
            timeout=300,
        )
        elapsed = time.perf_counter() - start
        # Last non-empty line of stdout is typically the pytest summary.
        summary = ""
        for line in reversed((result.stdout or "").splitlines()):
            if line.strip():
                summary = line.strip()
                break
        if result.returncode == 0:
            return PASS, f"{summary}; wall={elapsed:.1f}s"
        # Truncate stderr to one line for inline display
        stderr_head = (result.stderr or "").splitlines()[:1]
        return FAIL, f"exit={result.returncode}; {summary}; {stderr_head}"

    return _check("pytest -q (with coverage gate)", _do)


# --------------------------------------------------------------------------- #
# Section 7 — Env-var presence (no values printed)                            #
# --------------------------------------------------------------------------- #

ENV_VARS = ["HF_TOKEN", "ANTHROPIC_API_KEY"]


def _env_vars() -> bool:
    _print_header("Env-var presence (presence-only; values never read)")
    import os
    all_pass = True  # missing env-vars are WARN not FAIL — verification scope
    for name in ENV_VARS:
        if name in os.environ:
            _row(name, PASS, "set (value not read)")
        else:
            _row(name, WARN, "unset (some pipelines may degrade gracefully)")
    return all_pass


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #

def main() -> int:
    print("=" * 72)
    print("Privacy-Steering — Environment verification (smoke scope)")
    print("=" * 72)
    print(f"Run time: {time.strftime('%Y-%m-%d %H:%M:%S')}")

    sections = [
        ("Platform / Python", _platform_python),
        ("Critical imports + versions", _imports_and_versions),
        ("Devices (MPS / MLX)", _devices),
        ("spaCy model presence", _spacy_model),
        ("Project CLI entry points", _cli_help_smoke),
        ("Fast pytest suite + coverage gate", _pytest_fast),
        ("Env-var presence", _env_vars),
    ]

    section_results: list[Tuple[str, bool]] = []
    for label, fn in sections:
        passed = fn()
        section_results.append((label, passed))

    _print_header("Summary")
    n_pass = sum(1 for _, p in section_results if p)
    n_total = len(section_results)
    for label, passed in section_results:
        _row(label, PASS if passed else FAIL)
    print()
    print(f"{n_pass}/{n_total} sections passed.")

    return 0 if n_pass == n_total else 1


if __name__ == "__main__":
    sys.exit(main())
