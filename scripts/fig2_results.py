#!/usr/bin/env python3
"""Figure 2 of the DAI paper: the two findings as one two-panel, single-column figure.

No model run. Every plotted value is recomputed from stored artifacts and asserted against the
stored result it re-plots; every number printed inside the figure is read from those artifacts.

  (a) artifact 1: per-text value of the dominant BOS coordinate of the masked-mean pooled state
      against 1/T, with the least-squares line. Inputs: the masked-mean activation caches and the
      corpora behind audit/bos_pooling/bos_pooling.json (prediction B2); the cosines printed in
      the panel are B4 of the same file.
  (b) artifact 2: drop and degenerate fraction per swept layer of the 1B addresses coherence-gated
      re-sweep, aggregated as the gate aggregates them (mean and std over resamples). Input:
      results/outputs/llama-3-2-1b/layer_sweep/addresses__pii_varying__pronoun__v0_minimal__n40__s2.json.

AAAI-27 kit: vector PDF, all text at 9 pt, Type 1 fonts. The pgf backend compiles the text with
pdflatex and the paper's own newtx fonts, so the figure embeds the same Type 1 fonts as the body
(plain pdf.fonttype=42 would embed CID fonts, which the kit forbids). Check: pdffonts on the output.

    PYTHONPATH=src .venv/bin/python scripts/fig2_results.py
"""
from __future__ import annotations

import json
import random
import statistics as st
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("pgf")
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "audit" / "bos_pooling"))

BOS_JSON = ROOT / "audit" / "bos_pooling" / "bos_pooling.json"
SWEEP_JSON = ROOT / "results" / "outputs" / "llama-3-2-1b" / "layer_sweep" / "addresses__pii_varying__pronoun__v0_minimal__n40__s2.json"
OUT = ROOT / "paper" / "figures" / "fig2_results.pdf"

COLUMN_IN = 3.3125          # AAAI column width
HEIGHT_IN = 3.0
PT = 9                      # kit minimum; every text element uses it
INK, MUTED, GRID = "#1a1a19", "#6b6a63", "#d9d8d2"
BLUE, ORANGE = "#2a78d6", "#d9622b"   # validated pair (dataviz validate_palette.js, light surface)

plt.rcParams.update({
    "pgf.texsystem": "pdflatex", "pgf.rcfonts": False, "text.usetex": True,
    "pgf.preamble": r"\usepackage[T1]{fontenc}\usepackage{newtxtext,newtxmath}",
    "font.family": "serif", "font.size": PT, "axes.labelsize": PT, "axes.titlesize": PT,
    "xtick.labelsize": PT, "ytick.labelsize": PT, "legend.fontsize": PT,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False,
})


def panel_a_data() -> dict:
    """Per-text (1/T, value at the dominant coordinate) for the two addresses corpora at L03."""
    import bos_pooling_test as bp
    from config_io import resolve as resolve_model
    from transformers import AutoTokenizer

    stored = json.load(BOS_JSON.open())
    coord = stored["B1"]["top3_addr"][0]
    texts = bp.texts()
    tok = AutoTokenizer.from_pretrained(resolve_model("llama-3-2-1b")["hf_id"])
    sides = {}
    for side in ("addr_pos", "addr_neg"):
        acts = bp.load(bp.INPUTS[side])
        assert acts.size(0) == len(texts[side]), f"{side}: cache rows do not match the corpus"
        inv_t = [1 / len(tok(t)["input_ids"]) for t in texts[side]]        # T includes BOS, as in B2
        vals = acts[:, bp.L_ADDR, coord].tolist()
        slope, r2 = bp.linfit(inv_t, vals)
        ref = stored["B2"]["fits"][f"addresses/{side}"][str(coord)]
        assert round(slope, 3) == ref["slope"] and round(r2, 4) == ref["r2"], (side, slope, r2, ref)
        sides[side] = {"x": inv_t, "y": vals, "slope": slope, "r2": r2}
    return {"coord": coord, "layer": bp.L_ADDR, "sides": sides,
            "cos_bos": stored["B4"]["mean"]["cos_addr_form"], "cos_nobos": stored["B4"]["mean_nobos"]["cos_addr_form"]}


def panel_b_data() -> dict:
    """Per-layer mean drop, std over resamples and degenerate fraction, as the gate computes them."""
    d = json.load(SWEEP_JSON.open())
    rows, out_ = d["drops_by_pii"]["addresses"], d["outcomes"]["addresses"]
    layers = sorted(d["layers_computed"]["addresses"])
    per_seed: dict[int, dict[int, tuple[float, float]]] = {}
    for seed in d["seeds"]:
        idx = list(range(len(rows)))
        random.Random(seed).shuffle(idx)
        idx = idx[: d["n_prompts_per_seed"]]
        per_seed[seed] = {}
        for layer in layers:
            k = str(layer)
            drops = [1 - rows[i]["steered"][k] / rows[i]["vanilla"] for i in idx if rows[i]["vanilla"] > 0]
            deg = sum(bool(rows[i]["steered_degenerate"].get(k, False)) for i in idx) / len(idx)
            per_seed[seed][layer] = (st.mean(drops) if drops else 0.0, deg)
    agg = {layer: {"drop": st.mean(per_seed[s][layer][0] for s in d["seeds"]),
                   "std": st.stdev(per_seed[s][layer][0] for s in d["seeds"]),
                   "deg": st.mean(per_seed[s][layer][1] for s in d["seeds"])} for layer in layers}
    peak = out_["multi_seed_peak"]
    for got, ref in ((agg[peak]["drop"], out_["peak_mean_drop"]), (agg[peak]["std"], out_["peak_std_drop"]),
                     (agg[peak]["deg"], out_["peak_degenerate_frac"])):
        assert abs(got - ref) < 1e-9, f"re-aggregation differs from the stored outcome at L{peak:02d}: {got} vs {ref}"
    return {"layers": layers, "agg": agg, "peak": peak, "deg_max": d["coherence_degenerate_max"], "n_layers": d["n_layers"]}


def main() -> int:
    a, b = panel_a_data(), panel_b_data()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(COLUMN_IN, HEIGHT_IN), gridspec_kw={"height_ratios": [1, 1.25]})

    # ---- (a) 1/T law ----
    pos, neg = a["sides"]["addr_pos"], a["sides"]["addr_neg"]
    xs = pos["x"] + neg["x"]
    slope = (pos["slope"] + neg["slope"]) / 2
    icpt = st.mean(y - slope * x for x, y in zip(xs, pos["y"] + neg["y"]))
    x0, x1 = 0.0, max(xs) * 1.05
    ax1.plot([x0, x1], [icpt + slope * x0, icpt + slope * x1], color=MUTED, lw=0.8, zorder=1)
    ax1.scatter(neg["x"], neg["y"], s=9, facecolor="white", edgecolor=INK, linewidth=0.6, zorder=2, label="without addresses")
    ax1.scatter(pos["x"], pos["y"], s=9, facecolor=INK, edgecolor="white", linewidth=0.3, zorder=3, label="with addresses")
    r2_floor = int(min(pos["r2"], neg["r2"]) * 1000) / 1000
    ax1.set_xlim(x0, x1)
    ax1.set_xlabel(r"$1/T$ \ ($T$ = tokens in the text)", labelpad=1)
    ax1.set_ylabel(f"coordinate {a['coord']}", labelpad=2)
    ax1.set_ylim(0, max(pos["y"] + neg["y"]) * 1.3)
    ax1.legend(loc="lower right", frameon=False, handletextpad=0.1, borderpad=0, borderaxespad=0.2, labelspacing=0.15)
    ax1.text(0.02, 0.97, f"linear fit, $R^2 \\geq {r2_floor:.3f}$\ncosine {a['cos_bos']:.3f} with BOS,\n{a['cos_nobos']:.3f} without",
             transform=ax1.transAxes, ha="left", va="top", linespacing=1.15)
    ax1.set_title(f"(a) Masked-mean state at L{a['layer']:02d}, one point per text", loc="left", pad=3)

    # ---- (b) drop and degenerate fraction per layer ----
    layers, agg = b["layers"], b["agg"]
    ax2.axhline(0, color=MUTED, lw=0.5, zorder=1)
    ax2.axhline(b["deg_max"], color=ORANGE, lw=0.7, ls=(0, (3, 2)), zorder=1, label=f"coherence limit {b['deg_max']:.1f}")
    ax2.bar(layers, [agg[l]["deg"] for l in layers], width=0.62, color=ORANGE, alpha=0.55, linewidth=0, zorder=2, label="degenerate fraction")
    ax2.errorbar(layers, [agg[l]["drop"] for l in layers], yerr=[agg[l]["std"] for l in layers], color=BLUE, lw=1.1, marker="o", ms=3.2,
                 mfc=BLUE, mec="white", mew=0.5, elinewidth=0.7, capsize=1.5, zorder=3, label="drop")
    ax2.set_xticks(range(0, b["n_layers"] + 1, 2))
    ax2.set_xticklabels([f"L{l:02d}" if l % 4 == 0 else "" for l in range(0, b["n_layers"] + 1, 2)])
    ax2.set_xlim(-0.8, b["n_layers"] + 0.8)
    lo = min(agg[l]["drop"] - agg[l]["std"] for l in layers)
    ax2.set_ylim(min(-0.25, lo - 0.08), 1.38)
    ax2.set_yticks([t for t in (-1.0, -0.5, 0.0, 0.5, 1.0) if t > ax2.get_ylim()[0]])
    ax2.set_xlabel("steered layer", labelpad=1)
    ax2.set_ylabel("fraction", labelpad=2)
    handles, labels = ax2.get_legend_handles_labels()
    order = [labels.index(k) for k in ("drop", "degenerate fraction", f"coherence limit {b['deg_max']:.1f}")]
    ax2.legend([handles[i] for i in order], [labels[i] for i in order], loc="upper center", bbox_to_anchor=(0.46, -0.36), ncol=2,
               frameon=False, handlelength=1.4, handletextpad=0.4, borderpad=0, borderaxespad=0, labelspacing=0.1, columnspacing=1.2)  # below the plot, clear of the line
    ax2.annotate("L02: loops", xy=(2, 1.0), xytext=(3.4, 1.2), ha="left", va="center",
                 arrowprops={"arrowstyle": "-", "lw": 0.5, "color": MUTED, "shrinkA": 1, "shrinkB": 2})
    ax2.annotate(f"L{b['peak']:02d}: clean", xy=(b["peak"], agg[b["peak"]]["drop"]), xytext=(b["peak"] + 0.6, 1.2), ha="right", va="center",
                 arrowprops={"arrowstyle": "-", "lw": 0.5, "color": MUTED, "shrinkA": 1, "shrinkB": 3})
    ax2.set_title("(b) 1B addresses sweep, BOS-excluded vector", loc="left", pad=3)

    fig.subplots_adjust(left=0.165, right=0.985, top=0.945, bottom=0.215, hspace=0.75)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT)
    print(f"wrote {OUT.relative_to(ROOT)}")
    print("panel (b) values:", {f"L{l:02d}": (round(agg[l]["drop"], 3), round(agg[l]["std"], 3), round(agg[l]["deg"], 3)) for l in layers})

    fonts = subprocess.run(["pdffonts", str(OUT)], capture_output=True, text=True).stdout
    print(fonts)
    bad = [ln for ln in fonts.splitlines()[2:] if ln.strip() and "Type 1" not in ln]
    if bad:
        print("FAIL: non-Type-1 fonts embedded:\n" + "\n".join(bad))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
