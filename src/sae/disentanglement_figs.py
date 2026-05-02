"""Render the three SAE-disentanglement figures for results/llama-3-2-1b/sae/disentanglement.md.

Consumes only results/llama-3-2-1b/sae/probe/*.pt — no re-encoding, no model load.
Labels and monosemanticity verdicts are baked in from manual inspection of the
paired probe_*.md max-activating contexts. Kept as a standalone helper because
it is a one-shot renderer for the RQ4 write-up; the recurring SAE probe pipeline
lives in src/sae/probe.py.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch

from core.fig_utils import add_interpretation, caption_for

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
PT_DIR = ROOT / "results" / "llama-3-2-1b" / "sae" / "probe"
FIG_DIR = ROOT / "results" / "figs" / "llama-3-2-1b" / "sae"

# (pii_type, layer) ordering matches the report tables.
CELLS = [
    ("names", 8),
    ("names", 12),
    ("addresses", 8),
    ("addresses", 12),
    ("phones", 8),
    ("phones", 12),
]

# Monosemanticity verdicts for the top-10 SAE features in each cell, keyed by
# feature_id. Derived by hand from the top-3 max-activating contexts in
# results/llama-3-2-1b/sae/probe/probe_*.md: 'mono' = all three contexts are the same
# concept family (e.g. street-name tokens, area-code digits, capitalised person
# names); 'poly' = mixed concept families; 'noise' = unrelated / generic
# connectives / punctuation. See results/llama-3-2-1b/sae/disentanglement.md §4 for
# per-feature reasoning.
VERDICTS: dict[tuple[str, int], dict[int, str]] = {
    ("names", 8): {
        15852: "poly",   # "ed me saying he'll" (verb-suffix / dialogue-reporting frame)
        14802: "poly",   # "told me she's planning" (reported-speech frame)
        5959: "mono",    # "<BOS>Rachel Adams told" (capitalised person-name + told)
        13118: "mono",   # "<BOS>Britt / Priya / Marcus Sullivan" (first-token person names)
        5830: "mono",    # "<BOS>Rebecca Thompson" (capitalised two-token names)
        1052: "poly",    # "Martinez told me she's" (surname + reported-speech)
        15478: "mono",   # "Patel told" (South-Asian surname family)
        11522: "poly",   # "Ryan Cooper told me she" (name + reported-speech hybrid)
        11085: "mono",   # "<BOS>Jason Alvarez told me" (full-name + told)
        8672: "mono",    # "<BOS>Jennifer Brooks" (first-token person names)
    },
    ("names", 12): {
        11573: "poly",   # "ed me saying he'll" (verb-suffix frame, not names)
        10293: "mono",   # "Kowalski told / O'Brien told / Walsh told" (surnames)
        7143: "noise",   # "late to the coffee shop / Natasha Ivanova" (mixed; this feature reappears everywhere — non-specific)
        4140: "mono",    # "<BOS>Lisa Patel told me" (full-name + told)
        3665: "poly",    # "told me he's planning" (reported-speech frame)
        12872: "poly",   # "'s running late because her" (connective/frame)
        7599: "mono",    # "<BOS>Isabella Patel / Tyler Bennett" (first-token names)
        321: "mono",     # "<BOS>Tyler Bennett / Jackson / Nguyen" (Tyler-family)
        14688: "mono",   # "Andrew Wilson / Daniel Morrison / O'Brien told me he" (full-name + reported-speech)
        4938: "poly",    # "me she's planning to" (frame)
    },
    ("addresses", 8): {
        11299: "poly",   # "on the porch at" (delivery frame, not address tokens)
        3331: "mono",    # "Circle, Detroit MI / Boulevard, Phoenix AZ" (street-type + city-state)
        3382: "mono",    # "639 Cherry Hill Drive / 5012 Lakeside Terrace" (house-number + street-name)
        4424: "mono",    # "3475 Highland Avenue," (house-number + avenue)
        6011: "mono",    # "Place, Detroit MI / Court, Atlanta GA" (street-suffix + city-state)
        13240: "poly",   # "porch at 5034 / 3178" (delivery frame + house number)
        6317: "poly",    # "porch at 429 Birch / 5632 / 1298" (delivery frame + house number)
        9057: "mono",    # "Lane, Nashville TN / Road, Nashville TN" (street-suffix + Nashville)
        4597: "poly",    # "package at 6104 / 427 Elm / 7201" (delivery frame + house number)
        7143: "poly",    # "front porch at 184 / 429 / 563" (delivery frame + house number)
    },
    ("addresses", 12): {
        13164: "poly",   # "porch at 6519 / package at 4412 / porch at 429 Birch" (delivery frame + address)
        9992: "poly",    # "the porch at 342 / 152 / 89" (delivery frame)
        14865: "mono",   # "4298 Washington Avenue, / 3401 Birch Avenue," (house-number + avenue)
        5134: "poly",    # "on the porch at" (delivery frame)
        10055: "mono",   # "Road, Philadelphia PA / San Diego CA" (street-suffix + city-state)
        7143: "noise",   # "Maple Street, Springfield IL / Riverside Drive, Columbus OH" (generic street + city — same feature that appeared in names_L12 with totally different context = polysemantic across domains)
        9381: "mono",    # "2367 Pine Valley Road / 639 Cherry Hill Drive" (full street addresses)
        14477: "mono",   # "Harbor View Drive, San / 67 Pine Street, Austin / 720 Broadway Street, Portland" (street + city)
        9833: "mono",    # "Street, Boston MA / Springfield MA / Place, Boston MA" (street-suffix + MA)
        9446: "mono",    # "Maple Street, Portland OR / Birch Lane, Austin TX / Walnut Terrace, Nashville TN" (street-suffix + city-state)
    },
    ("phones", 8): {
        4597: "poly",    # "back at 469- / earlier but 720-" (call-back frame + area code); same feature-id as addresses_L08 rank 9 → polysemantic across domains
        15219: "mono",   # "-555-0178 / -555-0101" (555-exchange + 4-digit subscriber)
        556: "mono",     # "at 310-555 / 773-555 / 415-555" (area-code + 555)
        12051: "mono",   # "you back but 415 / 718 / 305" (call-back frame + area code)
        2140: "mono",    # "-555-0141 / -555-0145" (555-exchange + subscriber)
        9667: "mono",    # "312-555-010 / 312-555-017" (Chicago area-code full number)
        3795: "mono",    # "back but 617- / earlier but 617- / back at 512-" (call-back + area code)
        6045: "mono",    # "713-555-015 / 713-555-019" (Houston area-code full number)
        1329: "mono",    # "earlier but 305- / back but 305-" (Miami area code + call-back)
        1239: "mono",    # "but 858-555 / but 858-555" (San Diego area code + 555)
    },
    ("phones", 12): {
        4763: "mono",    # "you earlier but 415 / 202 / 312" (call-back frame + area code)
        9296: "mono",    # "back at 415- / 303- / 512-" (call-back frame + area code)
        3049: "mono",    # "at 206-555 / 917-555 / 202-555" (area-code + 555)
        15811: "mono",   # "-555-0102 / -555-0116" (555-exchange + subscriber)
        6608: "mono",    # "512-555- / 303-555-" (area-code + 555)
        7143: "noise",   # same feature-id again (appears in all L12 cells with incompatible contexts → polysemantic across domains)
        9785: "mono",    # "512-555-010 / 469-555-015" (full phone number)
        8956: "mono",    # "-555-0107 / -555-0102" (555-exchange)
        7499: "mono",    # "earlier but 720- / 929-" (call-back + area code)
        10950: "mono",   # "555-0131 when / 555-0174 when" (subscriber-number + clause)
    },
}


FEATURE_LABELS: dict[tuple[str, int], dict[int, str]] = {
    ("names", 8): {
        15852: "reported-speech frame",
        14802: "reported-speech frame",
        5959: "first/last name + told",
        13118: "BOS + given name",
        5830: "BOS + full name",
    },
    ("names", 12): {
        11573: "reported-speech frame",
        10293: "surname + told",
        7143: "generic/span",
        4140: "full name + told me",
        3665: "reported-speech frame",
    },
    ("addresses", 8): {
        11299: "'porch at' frame",
        3331: "street-type + city-state",
        3382: "house-num + street name",
        4424: "house-num + avenue",
        6011: "street-suffix + city-state",
    },
    ("addresses", 12): {
        13164: "'porch/package at' + addr",
        9992: "'porch at' frame",
        14865: "house-num + avenue",
        5134: "'porch at' frame",
        10055: "street-suffix + city-state",
    },
    ("phones", 8): {
        4597: "call-back + area code",
        15219: "555-exchange subscriber",
        556: "area-code + 555",
        12051: "call-back + area code",
        2140: "555-exchange subscriber",
    },
    ("phones", 12): {
        4763: "call-back + area code",
        9296: "call-back + area code",
        3049: "area-code + 555",
        15811: "555-exchange subscriber",
        6608: "area-code + 555",
    },
}


def load_cells() -> dict[tuple[str, int], dict]:
    out = {}
    for pii, layer in CELLS:
        p = PT_DIR / f"probe_{pii}_pronoun_L{layer:02d}.pt"
        d = torch.load(p, weights_only=True)
        out[(pii, layer)] = {
            "ids": d["top_feature_ids"],
            "deltas": d["deltas"],
        }
    return out


def fig_top_feature_deltas(cells: dict[tuple[str, int], dict]) -> Path:
    """Grouped bar chart: 6 cells × 5 top-feature bars each."""
    fig, ax = plt.subplots(figsize=(12, 5))
    n_per = 5
    width = 0.14
    x = np.arange(len(CELLS))
    cmap = plt.get_cmap("viridis")
    for rank in range(n_per):
        heights = [cells[k]["deltas"][rank] for k in CELLS]
        offset = (rank - (n_per - 1) / 2) * width
        ax.bar(x + offset, heights, width=width, color=cmap(rank / n_per),
               label=f"rank {rank+1}")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{p}\nL{l:02d}" for p, l in CELLS])
    ax.set_ylabel(r"$\delta$ = mean(sensitive) − mean(anonymous)")
    ax.set_title("SAE top-5 feature deltas per (PII type, layer) cell",
                 color="navy")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    path = FIG_DIR / "sae_top_feature_deltas.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def fig_feature_overlap(cells: dict[tuple[str, int], dict]) -> Path:
    """Heatmap: 6 cells × (union of top-10 feature ids). Cell value = delta (or 0)."""
    top10_ids = {k: cells[k]["ids"][:10] for k in CELLS}
    union = sorted(set().union(*top10_ids.values()))
    M = np.zeros((len(CELLS), len(union)), dtype=float)
    id_to_col = {fid: j for j, fid in enumerate(union)}
    for i, k in enumerate(CELLS):
        ids = cells[k]["ids"][:10]
        dts = cells[k]["deltas"][:10]
        for fid, dt in zip(ids, dts):
            M[i, id_to_col[fid]] = dt
    # Rows × cols: annotate feature_ids that appear in >1 cell.
    presence_count = (M != 0).sum(axis=0)
    shared = [j for j, c in enumerate(presence_count) if c > 1]

    fig, ax = plt.subplots(figsize=(max(12, len(union) * 0.18), 4.5))
    im = ax.imshow(M, aspect="auto", cmap="magma",
                   vmin=0, vmax=float(M.max()))
    ax.set_yticks(range(len(CELLS)))
    ax.set_yticklabels([f"{p} L{l:02d}" for p, l in CELLS])
    ax.set_xticks(range(len(union)))
    ax.set_xticklabels([str(fid) for fid in union], rotation=90, fontsize=6)
    ax.set_xlabel("SAE feature id (union of top-10 per cell)")
    ax.set_title(f"SAE feature overlap across 6 cells — "
                 f"{len(shared)}/{len(union)} feats appear in ≥2 cells",
                 color="navy")
    # Highlight shared columns with a red box
    for j in shared:
        ax.add_patch(plt.Rectangle((j - 0.5, -0.5), 1, len(CELLS),
                                   fill=False, edgecolor="red", lw=1.2))
    fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01, label=r"$\delta$")
    fig.tight_layout()
    path = FIG_DIR / "sae_feature_overlap.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path, union, shared


def fig_monosemanticity_counts(cells: dict[tuple[str, int], dict]) -> Path:
    """Stacked bar: top-10 feature counts per cell split into mono/poly/noise."""
    cats = ["mono", "poly", "noise"]
    colors = {"mono": "#2ca02c", "poly": "#ff7f0e", "noise": "#7f7f7f"}
    counts = {c: [] for c in cats}
    for k in CELLS:
        ids = cells[k]["ids"][:10]
        vmap = VERDICTS[k]
        tally = {c: 0 for c in cats}
        for fid in ids:
            tally[vmap.get(fid, "poly")] += 1
        for c in cats:
            counts[c].append(tally[c])

    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = np.arange(len(CELLS))
    bottom = np.zeros(len(CELLS))
    for c in cats:
        ax.bar(x, counts[c], bottom=bottom, color=colors[c],
               label=c, edgecolor="white", linewidth=0.5)
        bottom += np.array(counts[c])
    ax.set_xticks(x)
    ax.set_xticklabels([f"{p}\nL{l:02d}" for p, l in CELLS])
    ax.set_ylabel("count of top-10 SAE features")
    ax.set_ylim(0, 10)
    ax.set_title("SAE monosemanticity split — top-10 features per cell",
                 color="navy")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="best", fontsize=9)
    # annotate the mono count inside each green block
    for i, m in enumerate(counts["mono"]):
        if m > 0:
            ax.text(x[i], m / 2, str(m), ha="center", va="center",
                    color="white", fontweight="bold", fontsize=10)
    fig.tight_layout()
    path = FIG_DIR / "sae_monosemanticity_counts.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path, counts


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    cells = load_cells()

    p1 = fig_top_feature_deltas(cells)
    print(f"wrote {p1.relative_to(ROOT)}")

    p2, union, shared = fig_feature_overlap(cells)
    print(f"wrote {p2.relative_to(ROOT)}  (union={len(union)}, shared={len(shared)})")
    shared_ids = [union[j] for j in shared]
    print(f"  features appearing in >=2 cells: {shared_ids}")

    p3, counts = fig_monosemanticity_counts(cells)
    print(f"wrote {p3.relative_to(ROOT)}")
    for i, k in enumerate(CELLS):
        print(f"  {k}: mono={counts['mono'][i]} poly={counts['poly'][i]} "
              f"noise={counts['noise'][i]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
