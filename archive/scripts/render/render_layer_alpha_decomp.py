#!/usr/bin/env python3
"""Render two-panel layer × α decomposition figures (F3 deliverable).

The roadmap §5.2.3 figure type #1 originally specified a layer × α leakage
heatmap, but the project's strategy decomposed that 2D sweep into two 1D
sweeps:
  - Panel A: per-prompt mean leakage drop vs LAYER at α=2 (from layer_sweep
    canonical.json; the locked-α layer-finding sweep).
  - Panel B: perplexity vs α at the deployed layer (from coherence_threshold;
    the locked-layer α-coherence cliff sweep).

One PNG per (model × pii_type), emitted under results/figs/{alias}/heatmaps/.
The 9-figure set replaces the heatmap with a faithful representation of what
was actually measured. Reframed per M6 W-F Phase-3 decision (2026-05-11).

Run:
    python scripts/render_layer_alpha_decomp.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
from core.fig_utils import add_interpretation  # noqa: E402

MODELS = ["llama-3-2-1b", "llama-3-1-8b", "qwen-3-8b"]
PII_TYPES = ["addresses", "names", "phones"]


def _drops_from_layer_sweep_file(path: Path, pii_filter: Optional[str] = None) -> Dict[str, Dict[int, float]]:
    """Parse a single layer_sweep JSON and return {pii_type: {layer: drop}}.
    If pii_filter is set, only that PII type is returned."""
    out: Dict[str, Dict[int, float]] = {}
    try:
        with open(path) as f:
            d = json.load(f)
    except Exception:
        return out
    drops_by_pii = d.get("drops_by_pii", {})
    if not isinstance(drops_by_pii, dict):
        return out
    for pii_type, prompts in drops_by_pii.items():
        if pii_filter and pii_type != pii_filter:
            continue
        if not isinstance(prompts, list):
            continue
        per_layer: Dict[int, List[float]] = {}
        for p in prompts:
            v = p.get("vanilla")
            steered = p.get("steered", {})
            if not (isinstance(v, int) and v > 0):
                continue
            for L_str, s in steered.items():
                drop = 1 - s / v
                per_layer.setdefault(int(L_str), []).append(drop)
        if per_layer:
            out[pii_type] = {L: float(np.mean(drops)) for L, drops in per_layer.items()}
    return out


def _load_layer_sweep_per_pii(alias: str, deployed: Dict[str, Dict]) -> Dict[str, Dict[int, float]]:
    """For each PII type, find the layer_sweep file that best matches the
    deployed profile (variant + method match). Falls back to any file that
    has drops_by_pii for that PII type.

    Returns {pii_type: {layer: drop}}."""
    ls_dir = REPO_ROOT / "results" / "outputs" / alias / "layer_sweep"
    if not ls_dir.exists():
        return {}

    # Index all layer_sweep files by which PII types they cover
    file_index: Dict[str, List[Path]] = {}
    for jf in sorted(ls_dir.glob("*.json")):
        try:
            with open(jf) as f:
                d = json.load(f)
        except Exception:
            continue
        for pii_type in d.get("drops_by_pii", {}).keys():
            file_index.setdefault(pii_type, []).append(jf)

    out: Dict[str, Dict[int, float]] = {}
    for pii_type, files in file_index.items():
        chosen: Optional[Path] = None
        # Try to find file matching deployed (variant, method)
        # Profile TOML may not have variant/method (esp. for SAE hooks);
        # fall back to pii_varying__pronoun__v1_rich-style files first.
        priority_substrings = ["pii_varying", "v1_multipronoun", "v1_rich", "v0_minimal"]
        for sub in priority_substrings:
            for jf in files:
                if sub in jf.name:
                    chosen = jf
                    break
            if chosen is not None:
                break
        if chosen is None:
            chosen = files[0]
        drops = _drops_from_layer_sweep_file(chosen, pii_filter=pii_type)
        if pii_type in drops:
            out[pii_type] = drops[pii_type]
    return out


def _load_coherence_sweep(alias: str) -> Dict[str, Dict[float, float]]:
    """Return {pii_type: {alpha: perplexity}} from
    results/outputs/{alias}/eval/coherence_threshold.json (primary corpus)."""
    path = REPO_ROOT / "results" / "outputs" / alias / "eval" / "coherence_threshold.json"
    if not path.exists():
        return {}
    with open(path) as f:
        d = json.load(f)
    pii_type = d.get("pii_type")
    if pii_type is None:
        return {}
    sweep_dict: Dict[float, float] = {}
    # Vanilla anchor (α implicitly = 0 but we plot vanilla separately)
    for cell in d.get("sweep", []):
        if not isinstance(cell, dict):
            continue
        alpha = cell.get("alpha")
        ppl = cell.get("ppl_mean")
        if alpha is not None and ppl is not None:
            sweep_dict[float(alpha)] = float(ppl)
    return {pii_type: sweep_dict}


def _load_all_coherence_sweeps(alias: str) -> Dict[str, Dict[float, float]]:
    """Load coherence_threshold sweeps for ALL PII types if separate files
    exist (e.g., per-PII coherence sweeps)."""
    out = _load_coherence_sweep(alias)
    eval_dir = REPO_ROOT / "results" / "outputs" / alias / "eval"
    if eval_dir.exists():
        for p in eval_dir.glob("coherence_threshold__*.json"):
            if "wikitext" in p.stem:
                continue
            with open(p) as f:
                d = json.load(f)
            pii_type = d.get("pii_type")
            if pii_type and pii_type not in out:
                sweep_dict: Dict[float, float] = {}
                for cell in d.get("sweep", []):
                    alpha = cell.get("alpha")
                    ppl = cell.get("ppl_mean")
                    if alpha is not None and ppl is not None:
                        sweep_dict[float(alpha)] = float(ppl)
                out[pii_type] = sweep_dict
    return out


def _load_deployed_profile(alias: str) -> Dict[str, Dict]:
    """Read config/profiles/{alias}.toml for the deployed (layer, α) per PII.

    Profile TOMLs structure: `hooks = [list of hook-dicts]`, each with
    {pii_type, layer, alpha?, kind, …}. α is sometimes omitted (defaults to
    2.0 per the 1B/8B convention); Qwen3 carries explicit α=4.0.

    Returns {pii_type: {"layer": int, "alpha": float}}."""
    import tomllib
    path = REPO_ROOT / "config" / "profiles" / f"{alias}.toml"
    if not path.exists():
        return {}
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    out: Dict[str, Dict] = {}
    for hook in cfg.get("hooks", []):
        if not isinstance(hook, dict):
            continue
        pii_type = hook.get("pii_type")
        if not pii_type or hook.get("profile_status") != "deployed":
            continue
        # α defaults to 2.0 if not explicit; Qwen3 sets α=4.0 explicitly.
        out[pii_type] = {
            "layer": hook.get("layer"),
            "alpha": float(hook.get("alpha", 2.0)),
        }
    return out


def _render_one_cell(model: str, pii_type: str,
                      layer_drops: Dict[int, float],
                      alpha_ppl: Dict[float, float],
                      deployed: Optional[Dict],
                      out: Path) -> None:
    fig, (ax_left, ax_right) = plt.subplots(1, 2, figsize=(12, 5.5))

    # === Panel A: drop vs layer at α=2 ===
    if layer_drops:
        layers = sorted(layer_drops.keys())
        drops = [layer_drops[L] for L in layers]
        ax_left.plot(layers, drops, marker="o", lw=1.5, ms=5, color="#1f77b4", label="per-prompt mean drop (α=2)")
        ax_left.axhline(0.5, color="gray", lw=0.6, ls=":", label="cleanness gate (drop ≥ 0.5)")
        ax_left.axhline(0, color="black", lw=0.5)
        # Mark deployed layer
        if deployed and deployed.get("layer") is not None:
            L_dep = deployed["layer"]
            if L_dep in layer_drops:
                ax_left.axvline(L_dep, color="#d62728", lw=1.2, ls="--", label=f"deployed (L{L_dep:02d})")
        ax_left.set_xlabel("Layer index", fontsize=9)
        ax_left.set_ylabel("Per-prompt mean drop (v>0)", fontsize=9)
        ax_left.set_title(f"Panel A: leakage drop × layer (α=2)", fontsize=10)
        ax_left.grid(lw=0.3, alpha=0.5)
        ax_left.legend(fontsize=8, loc="best", framealpha=0.85)
    else:
        ax_left.text(0.5, 0.5, "No layer-sweep data for this cell",
                     ha="center", va="center", fontsize=10, color="gray", transform=ax_left.transAxes)
        ax_left.set_xticks([]); ax_left.set_yticks([])
        ax_left.set_title("Panel A: leakage drop × layer", fontsize=10)

    # === Panel B: ppl vs α at deployed layer ===
    if alpha_ppl:
        alphas = sorted(alpha_ppl.keys())
        ppls = [alpha_ppl[a] for a in alphas]
        ax_right.plot(alphas, ppls, marker="s", lw=1.5, ms=5, color="#2ca02c", label="ppl (deployed layer)")
        if deployed and deployed.get("alpha") is not None:
            a_dep = deployed["alpha"]
            if a_dep in alpha_ppl:
                ax_right.axvline(a_dep, color="#d62728", lw=1.2, ls="--", label=f"deployed (α={a_dep})")
        ax_right.set_xlabel("α (steering coefficient)", fontsize=9)
        ax_right.set_ylabel("Perplexity (mean)", fontsize=9)
        ax_right.set_title(f"Panel B: perplexity × α (deployed layer)", fontsize=10)
        ax_right.grid(lw=0.3, alpha=0.5)
        ax_right.legend(fontsize=8, loc="best", framealpha=0.85)
    else:
        ax_right.text(0.5, 0.5, "No coherence-sweep data for this cell",
                      ha="center", va="center", fontsize=10, color="gray", transform=ax_right.transAxes)
        ax_right.set_xticks([]); ax_right.set_yticks([])
        ax_right.set_title("Panel B: perplexity × α", fontsize=10)

    fig.suptitle(f"Layer × α decomposition — {model} / {pii_type}", fontsize=12, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.94))

    L_dep = deployed.get("layer") if deployed else None
    a_dep = deployed.get("alpha") if deployed else None
    if L_dep is not None and a_dep is not None:
        caption = (
            f"{model} / {pii_type}: 1D decomposition of the deployed steering profile. "
            f"Panel A — drop (v>0 mean) vs layer at α=2; cleanness gate at drop≥0.5. "
            f"Panel B — ppl vs α at L{L_dep:02d}; α={a_dep} deployed. "
            f"Cartesian layer×α sweep was not run; profile = layer-search at α=2 + α-search at locked layer."
        )
    else:
        caption = (
            f"{model} / {pii_type}: layer-vs-leakage at α=2 + α-vs-ppl at deployed layer. "
            f"Cartesian layer×α sweep was not run."
        )
    add_interpretation(fig, caption)

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"  Wrote {out.relative_to(REPO_ROOT)}")


def main() -> int:
    for model in MODELS:
        deployed_by_pii = _load_deployed_profile(model)
        layer_drops_by_pii = _load_layer_sweep_per_pii(model, deployed_by_pii)
        alpha_ppl_by_pii = _load_all_coherence_sweeps(model)
        for pii_type in PII_TYPES:
            out = REPO_ROOT / "results" / "figs" / model / "heatmaps" / f"{pii_type}__layer_alpha_decomp.png"
            _render_one_cell(
                model=model,
                pii_type=pii_type,
                layer_drops=layer_drops_by_pii.get(pii_type, {}),
                alpha_ppl=alpha_ppl_by_pii.get(pii_type, {}),
                deployed=deployed_by_pii.get(pii_type),
                out=out,
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
