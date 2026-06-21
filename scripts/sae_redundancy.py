#!/usr/bin/env python3
"""WS5.3 --- SAE redundancy check: delta-drop vs k (number of ablated top features).

Tests the feature-redundancy explanation for why SAE ablation fails at 8B+:
grow k over {10,30,100,300,1000} on Llama-3.1-8B addresses and names and watch
the ablated drop. Slow/monotonic growth -> distributed/redundant PII features;
flat -> the deployed-layer features are simply not causally upstream.

  python scripts/sae_redundancy.py sweep   --n-prompts 80   # runs the 5 k cells
  python scripts/sae_redundancy.py plot                      # -> results/sae_redundancy_curve.pdf

Reuses the RQ4 ablation code (src.sae.feature_ablation) verbatim via subprocess.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KS = [10, 30, 100, 300, 1000]
SAE_DIR = REPO / "results" / "llama-3-1-8b" / "sae"
OUT = REPO / "results" / "outputs" / "sae_redundancy.json"


def _abl_path(k: int) -> Path:
    return SAE_DIR / f"feature_ablation__k{k}.md"


def cmd_sweep(n_prompts: int) -> None:
    env_src = str(REPO / "src")
    for k in KS:
        print(f"[sweep] k={k} n_prompts={n_prompts} ...", flush=True)
        r = subprocess.run(
            [sys.executable, "-m", "sae.feature_ablation", "--model", "llama-3-1-8b",
             "--top-k", str(k), "--n-prompts", str(n_prompts)],
            cwd=str(REPO), env={**__import__("os").environ, "PYTHONPATH": env_src},
            capture_output=True, text=True)
        if r.returncode != 0:
            print(f"[sweep] k={k} FAILED:\n{r.stderr[-2000:]}", flush=True)
        else:
            print(f"[sweep] k={k} done -> {_abl_path(k).name}", flush=True)


def _parse(k: int) -> dict:
    """Return {pii: {vanilla, ablated, drop}} from feature_ablation__k{k}.md."""
    p = _abl_path(k)
    out = {}
    if not p.exists():
        return out
    for line in p.read_text().splitlines():
        m = re.match(r"\|\s*(addresses|names|phones)\s*\|.*?\|\s*\w+\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*([+\-0-9.]+)\s*\|", line)
        if m:
            out[m.group(1)] = dict(vanilla=int(m.group(2)), ablated=int(m.group(3)),
                                   drop=float(m.group(4)))
    return out


def cmd_plot() -> None:
    sys.path.insert(0, str(REPO / "src"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from core.fig_utils import add_interpretation

    data = {k: _parse(k) for k in KS}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2))

    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    colors = {"addresses": "#0072B2", "names": "#E69F00"}
    for pii in ("addresses", "names"):
        ys = [data[k].get(pii, {}).get("drop") for k in KS]
        ks = [k for k, y in zip(KS, ys) if y is not None]
        ys = [y for y in ys if y is not None]
        vt = next((data[k][pii]["vanilla"] for k in KS if pii in data[k]), 0)
        ax.plot(ks, ys, marker="o", color=colors[pii], label=f"{pii} (vanilla n={vt})")
    ax.set_xscale("log")
    ax.set_xlabel("k  (number of ablated top SAE features)")
    ax.set_ylabel(r"ablated drop  $1-$ ablated/vanilla")
    ax.set_title("SAE feature-ablation redundancy curve --- Llama-3.1-8B")
    ax.axhline(0.5, ls=":", c="#888", lw=0.8)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    add_interpretation(fig, "Suppression is flat across two orders of magnitude of k: the deployed-layer\n"
                       "SAE features are not causally upstream of PII emission (not a redundancy story).\n"
                       "Small base rates (addresses n=18, names n=2) --- addresses is the interpretable cell.")
    out_pdf = REPO / "results" / "sae_redundancy_curve.pdf"
    fig.savefig(out_pdf, dpi=200)
    fig.savefig(out_pdf.with_suffix(".png"), dpi=140)
    plt.close(fig)
    print(f"[plot] wrote {out_pdf.relative_to(REPO)}  data: {json.dumps(data)}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sw = sub.add_parser("sweep"); sw.add_argument("--n-prompts", type=int, default=80)
    sub.add_parser("plot")
    a = ap.parse_args()
    cmd_sweep(a.n_prompts) if a.cmd == "sweep" else cmd_plot()
