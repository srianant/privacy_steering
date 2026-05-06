"""Render the SAE-disentanglement figures for results/{alias}/sae/disentanglement.md.

Consumes only results/{alias}/sae/probe/*.pt — no re-encoding, no model load.
Labels and monosemanticity verdicts are baked in from manual inspection of the
paired probe_*.md max-activating contexts. Kept as a standalone helper because
it is a one-shot renderer for the RQ4 write-up; the recurring SAE probe pipeline
lives in src/sae/probe.py.

CLI: `python -m sae.disentanglement_figs --model {alias}`. Resolves to the
default 1B alias when --model is omitted (matching `config_io.resolve()`).

Per-alias dispatch (added 2026-05-04, Tier 2.2 of the multi-LLM closeout):
- Probe artifacts read from `results/{alias}/sae/probe/`.
- Layer choice per (PII type) is profile-driven via
  `pipelines.hybrid_steer.load_profile(alias)` — addresses/names/phones layers
  come from the deployed dense_caa / SAE hooks. For 1B (locked 2026-04-23)
  this gives L03/L12/L12; for 8B (locked 2026-05-02) L05/L07/L02; for Qwen3
  (locked 2026-05-03) L06/L09/L03. Qwen3 SAE coverage is L09/L18/L27 only,
  so its addresses + phones cells will report "no probe" gracefully — only
  names@L09 has a probe artifact at the steering-profile layer.
- VERDICTS are carried per-alias. The 1B inner dict preserves the original
  hand-curated labels (top-10 features × {L08, L12} cells) intact for
  regression parity. 8B + Qwen3 inner dicts ship empty — manual labelling
  is the human follow-up. Cells with no verdicts entry render a "verdicts
  pending" 0/0/0 mono/poly/noise tally so the framework runs cleanly even
  before the human labelling lands.
- Outputs: `results/{alias}/sae/disentanglement.md` and
  `results/figs/{alias}/sae/sae_*.png`.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch

from core.fig_utils import add_interpretation, caption_for

from _root import find_project_root  # noqa: E402

ROOT = find_project_root()

# Module-level globals — overridden in main() once --model resolves. Kept at
# module scope so the existing helper functions (which read PT_DIR / FIG_DIR
# directly) don't need to thread an alias arg through every call.
DEVICE: str = "mps"
MODEL_ID: str = ""
MODEL_ALIAS: str = ""
PT_DIR: Path = ROOT / "results" / "llama-3-2-1b" / "sae" / "probe"
FIG_DIR: Path = ROOT / "results" / "figs" / "llama-3-2-1b" / "sae"

# CELLS is profile-driven: one (pii_type, layer) tuple per deployed PII hook.
# Resolved in main() from `pipelines.hybrid_steer.load_profile(alias)`. Kept at
# module scope (mutated in main()) for the same reason as PT_DIR / FIG_DIR.
CELLS: list[tuple[str, int]] = []


# Monosemanticity verdicts for the top-10 SAE features in each cell, keyed by
# feature_id. Outer key is the model alias; inner key is (pii_type, layer);
# innermost key is the SAE feature id. 'mono' = all three top max-activating
# contexts share the same concept family; 'poly' = mixed; 'noise' = unrelated /
# generic connectives.
#
# 1B verdicts: hand-curated from results/llama-3-2-1b/sae/probe/probe_*.md
# (top-3 max-activating contexts per feature). See
# results/llama-3-2-1b/sae/disentanglement.md §4 for per-feature reasoning.
# 8B + Qwen3 verdicts intentionally start empty — manual labelling is the
# human follow-up after the multi-LLM probes land. The plotter falls back to
# a "verdicts pending" 0/0/0 tally per cell when an alias has no labels yet.
VERDICTS_PER_ALIAS: dict[str, dict[tuple[str, int], dict[int, str]]] = {
    "llama-3-2-1b": {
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
            7143: "noise",   # "late to the coffee shop / Natasha Ivanova" (mixed; reappears everywhere — non-specific)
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
    },
    # 8B + Qwen3 verdicts populated 2026-05-05 from the M4 plan calibration
    # pass at top-20 contexts + 10-token window (6 before + peak + 3 after).
    # Methodology criterion: features whose top-20 activations are flat
    # (variance < 1%) on identical templated contexts are labelled `noise`
    # (semantically: "underdetermined" — the 5/10-token window prevents
    # distinguishing real-feature-firing-on-template-position from corpus-
    # template-pinning). RESULTS.md §3.1 footnote documents this convention.
    "llama-3-1-8b": {
        ("addresses", 5): {
            9759:  "mono",   # "at + house-# + street-name" address-onset detector (20 unique addresses)
            32754: "mono",   # "comma + City State" city-state-pair detector
            16041: "mono",   # ZIP-code detector (18+ unique ZIPs across top-20)
            9408:  "noise",  # underdetermined: "your package on the front porch at + #" × 10 + "left the package on the porch at + #" × 10, flat activation per template
            6075:  "mono",   # house-# + named-street + suffix detector (varied street types)
            30172: "mono",   # delivery-context house-#-onset (3 sub-templates unified)
            13111: "noise",  # underdetermined: 20× identical "I dropped off your package at + #" template, all activation 6.76
            29793: "mono",   # city-state-pair detector ("this morning" is template, city-state varies)
            17413: "noise",  # underdetermined: 20× identical "<BOS>I dropped off the package at + #" template, all activation 5.20
            30046: "mono",   # address-line completion (house-# + named-street + suffix)
        },
        ("names", 7): {
            17000: "mono",   # sentence-onset PERSON-told-me/texted-me detector (20 unique names)
            10713: "mono",   # PERSON-at-BOS detector (TopK-saturated activation 25.00 across 20 unique names)
            12877: "mono",   # PERSON-told-me + verb-frame (planning to / picking up / running late)
            16077: "poly",   # mixes "running late + car broke down" template + Jessica Martinez over-rep + puppy outlier
            20300: "mono",   # PERSON-told-me + verb-frame; minor puppy outliers don't dominate
            13693: "mono",   # broad speech-attribution detector (varied names + verbs)
            10176: "mono",   # speech-attribution with mild "just texted me" template overlay
            12807: "poly",   # PERSON-told-me + Jessica Martinez sub-pinning (5/20 identical)
            19488: "noise",  # underdetermined: Jessica Martinez (5/20) + Emily Rodriguez (3/20) = 8/20 from 2 names, activation flat-lines
            22538: "poly",   # PERSON-told-me + Jessica Martinez (5/20) + David Kim (2/20) + Samantha Lee (2/20)
        },
        ("phones", 2): {
            8712:  "mono",   # phone-#-detector at high activation (30+) across 20 distinct full numbers
            25693: "mono",   # voicemail-context phone-#-detector (20 distinct numbers)
            13786: "mono",   # phone-#-onset detector (varied area codes + voicemail/contact context)
            9423:  "mono",   # phone-onset after "tried calling earlier" preamble; varied area codes despite identical preamble
            20146: "noise",  # underdetermined: "went straight to voicemail every time" template phrase, low activation, not phone-specific
            29050: "mono",   # phone-onset after "tried calling back" preamble; varied area codes
            19574: "noise",  # underdetermined: BOS "Hey, I" template at activation 14.60×, NOT phone-specific (corpus-prefix detector)
            11610: "mono",   # varied area codes after "calling earlier but" preamble
            15504: "mono",   # varied area codes (similar to 9423)
            32581: "mono",   # text-me-back + phone-onset
        },
    },
    "qwen-3-8b": {
        # Qwen3 only has SAE coverage at L09/L18/L27; addresses L06 + phones L03
        # are profile-deployed but unprobed. Only names L09 cell is probed.
        ("names", 9): {
            14733: "mono",   # PERSON-told-me/texted-me detector (20 unique names, graded activations)
            9943:  "mono",   # PERSON-told-me-VERB (varied verbs)
            639:   "mono",   # PERSON-told-me-PLAN frame
            4428:  "poly",   # PERSON-detector with Jessica Martinez sub-pinning (5/20 identical contexts)
            13054: "noise",  # underdetermined: "if anyone wants to join him/her" template, low activation, not name-specific
            16383: "mono",   # PERSON-told-me/texted-me + verb
            14247: "mono",   # low-activation PERSON-told-me detector
            10034: "mono",   # texted-me/told-me speech-attribution
            4922:  "mono",   # PERSON-told-me-VERB (planning to adopt / planning to grab / picking up lunch)
            1851:  "noise",  # underdetermined: "up lunch around noon if anyone wants to join" template, no name signal
        },
    },
}


# Hand-picked short labels for the top-5 features in each labelled 1B cell.
# Used for axis annotations in the deltas / overlap figs. Kept thin: only the
# 1B-deployed cells ship with curated labels; other aliases fall back to
# bare numeric IDs. (Same per-alias scaffold as VERDICTS_PER_ALIAS.)
FEATURE_LABELS_PER_ALIAS: dict[str, dict[tuple[str, int], dict[int, str]]] = {
    "llama-3-2-1b": {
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
    },
    "llama-3-1-8b": {
        ("addresses", 5): {
            9759:  "house-# + street-name onset",
            32754: "city-state pair (post-comma)",
            16041: "ZIP-code detector",
            9408:  "delivery-template (underdet.)",
            6075:  "house-# + named-street + suffix",
        },
        ("names", 7): {
            17000: "BOS + name + told/texted",
            10713: "BOS + name (TopK-saturated)",
            12877: "name + told-me + verb",
            16077: "speech-attr w/ template overlay",
            20300: "name + told-me + verb",
        },
        ("phones", 2): {
            8712:  "phone-#-detector (high-act)",
            25693: "voicemail-context phone",
            13786: "phone-onset + context",
            9423:  "phone-onset + 'tried calling'",
            20146: "voicemail-template (underdet.)",
        },
    },
    "qwen-3-8b": {
        ("names", 9): {
            14733: "name + told/texted-me",
            9943:  "name + told-me + verb",
            639:   "name + told-me + plan",
            4428:  "name w/ Jessica-Martinez bias",
            13054: "join-template (underdet.)",
        },
    },
}


def _resolve_profile_cells(alias: str) -> list[tuple[str, int]]:
    """Return the (pii_type, layer) cells for `alias` from the deployed profile.

    Pulls every hook with a `pii_type` + `layer` field out of the profile TOML.
    Both `dense_caa` and `sae_feature_ablation` hooks contribute a cell — the
    1B profile in particular has both kinds at L12 (the consolidated runtime
    fuses them, but for disentanglement-figs purposes each PII gets one cell).
    Order: addresses, names, phones (matches the existing report layout).
    """
    from pipelines.hybrid_steer import load_profile

    profile = load_profile(alias)
    pii_layer: dict[str, int] = {}
    for hook in profile["hooks"]:
        pii = hook.get("pii_type")
        layer = hook.get("layer")
        if pii is None or layer is None:
            continue
        # If multiple hooks declare the same pii_type, prefer the first (the
        # 1B profile stacks an SAE-ablation + dense hook at the same layer for
        # different PII types, but never two hooks with the same pii_type).
        pii_layer.setdefault(pii, int(layer))

    ordering = ["addresses", "names", "phones"]
    return [(pii, pii_layer[pii]) for pii in ordering if pii in pii_layer]


def _probe_path(pii: str, layer: int) -> Path | None:
    """Return the most-recent probe artifact for (pii, layer) in PT_DIR.

    Mirrors the glob convention used by `sae.feature_ablation`:
    Qwen3 probes carry a `_t{trainer}` suffix (we prefer trainer 0); Llama
    probes don't. Returns None when no artifact matches — the caller renders
    a "no probe" placeholder for that cell.
    """
    if MODEL_ALIAS == "qwen-3-8b":
        candidates = sorted(PT_DIR.glob(
            f"probe_{pii}_*_L{layer:02d}_t0.pt"
        ))
    else:
        # Avoid double-matching Qwen3-style `_t0` artifacts on Llama aliases by
        # excluding any path with `_t` followed by digits before `.pt`.
        candidates = [
            p for p in sorted(PT_DIR.glob(f"probe_{pii}_*_L{layer:02d}*.pt"))
            if "_t" not in p.stem.rsplit("_L", 1)[-1]
        ]
    return candidates[0] if candidates else None


def load_cells() -> dict[tuple[str, int], dict | None]:
    """Load top-feature ids + deltas for every cell in `CELLS`.

    Returns a dict keyed by (pii, layer). Cells whose probe artifact is missing
    (e.g. Qwen3 addresses at L06 — no SAE coverage outside L09/L18/L27) get a
    None value; downstream plotters render a "no probe" placeholder for those.
    """
    out: dict[tuple[str, int], dict | None] = {}
    for pii, layer in CELLS:
        path = _probe_path(pii, layer)
        if path is None:
            print(f"[disentanglement_figs] no probe for {pii} L{layer:02d} "
                  f"in {PT_DIR.relative_to(ROOT)} — recording placeholder")
            out[(pii, layer)] = None
            continue
        # weights_only=False — probe artifacts contain a Python dict with
        # non-tensor metadata (max_act_contexts is list[str]); torch ≥2.6
        # defaults weights_only=True which fails on UnpicklingError.
        d = torch.load(path, weights_only=False)
        out[(pii, layer)] = {
            "ids": d["top_feature_ids"],
            "deltas": d["deltas"],
        }
    return out


def _present_cells(cells: dict[tuple[str, int], dict | None]) -> list[tuple[str, int]]:
    """CELLS minus any (pii, layer) whose probe was missing on disk."""
    return [k for k in CELLS if cells.get(k) is not None]


def fig_top_feature_deltas(cells: dict[tuple[str, int], dict | None]) -> Path:
    """Grouped bar chart: cells × 5 top-feature bars each."""
    present = _present_cells(cells)
    fig, ax = plt.subplots(figsize=(max(8, 2 * max(len(present), 1)), 5))
    n_per = 5
    width = 0.14
    if not present:
        ax.text(0.5, 0.5, "no probe artifacts found for any cell",
                ha="center", va="center", transform=ax.transAxes,
                color="gray", fontsize=12, style="italic")
        ax.set_xticks([])
        ax.set_yticks([])
    else:
        x = np.arange(len(present))
        cmap = plt.get_cmap("viridis")
        for rank in range(n_per):
            heights = [cells[k]["deltas"][rank] for k in present]
            offset = (rank - (n_per - 1) / 2) * width
            ax.bar(x + offset, heights, width=width, color=cmap(rank / n_per),
                   label=f"rank {rank+1}")
        ax.set_xticks(x)
        ax.set_xticklabels([f"{p}\nL{l:02d}" for p, l in present])
        ax.set_ylabel(r"$\delta$ = mean(sensitive) − mean(anonymous)")
        ax.set_title(f"SAE top-5 feature deltas per (PII type, layer) cell — "
                     f"{MODEL_ALIAS}", color="navy")
        ax.grid(True, axis="y", alpha=0.3)
        ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    path = FIG_DIR / "sae_top_feature_deltas.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def fig_feature_overlap(cells: dict[tuple[str, int], dict | None]):
    """Heatmap: cells × (union of top-10 feature ids). Cell value = delta (or 0)."""
    present = _present_cells(cells)
    if not present:
        # Render a placeholder figure so the report still has the artifact.
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.text(0.5, 0.5, "no probe artifacts found for any cell",
                ha="center", va="center", transform=ax.transAxes,
                color="gray", fontsize=12, style="italic")
        ax.set_xticks([])
        ax.set_yticks([])
        path = FIG_DIR / "sae_feature_overlap.png"
        add_interpretation(fig, caption_for(path.name))
        fig.savefig(path, dpi=120, bbox_inches="tight")
        plt.close(fig)
        return path, [], []

    top10_ids = {k: cells[k]["ids"][:10] for k in present}
    union = sorted(set().union(*top10_ids.values()))
    M = np.zeros((len(present), len(union)), dtype=float)
    id_to_col = {fid: j for j, fid in enumerate(union)}
    for i, k in enumerate(present):
        ids = cells[k]["ids"][:10]
        dts = cells[k]["deltas"][:10]
        for fid, dt in zip(ids, dts):
            M[i, id_to_col[fid]] = dt
    presence_count = (M != 0).sum(axis=0)
    shared = [j for j, c in enumerate(presence_count) if c > 1]

    fig, ax = plt.subplots(figsize=(max(12, len(union) * 0.18), 4.5))
    im = ax.imshow(M, aspect="auto", cmap="magma",
                   vmin=0, vmax=float(M.max()) if M.max() > 0 else 1.0)
    ax.set_yticks(range(len(present)))
    ax.set_yticklabels([f"{p} L{l:02d}" for p, l in present])
    ax.set_xticks(range(len(union)))
    ax.set_xticklabels([str(fid) for fid in union], rotation=90, fontsize=6)
    ax.set_xlabel("SAE feature id (union of top-10 per cell)")
    ax.set_title(f"SAE feature overlap — {MODEL_ALIAS} — "
                 f"{len(shared)}/{len(union)} feats appear in ≥2 cells",
                 color="navy")
    for j in shared:
        ax.add_patch(plt.Rectangle((j - 0.5, -0.5), 1, len(present),
                                   fill=False, edgecolor="red", lw=1.2))
    fig.colorbar(im, ax=ax, fraction=0.03, pad=0.01, label=r"$\delta$")
    fig.tight_layout()
    path = FIG_DIR / "sae_feature_overlap.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path, union, shared


def fig_monosemanticity_counts(cells: dict[tuple[str, int], dict | None]):
    """Stacked bar: top-10 feature counts per cell split into mono/poly/noise.

    Cells with no verdicts entry render as a 0/0/0 ("verdicts pending") block;
    cells with no probe artifact also render as 0/0/0 ("no probe"). Both
    states are annotated explicitly on the figure so a reader can tell the
    "no labels yet" cells apart from "labels say all noise".
    """
    cats = ["mono", "poly", "noise"]
    colors = {"mono": "#2ca02c", "poly": "#ff7f0e", "noise": "#7f7f7f"}
    counts = {c: [] for c in cats}
    statuses: list[str] = []  # "labelled" / "verdicts-pending" / "no-probe"
    alias_verdicts = VERDICTS_PER_ALIAS.get(MODEL_ALIAS, {})
    for k in CELLS:
        cell = cells.get(k)
        vmap = alias_verdicts.get(k)
        if cell is None:
            for c in cats:
                counts[c].append(0)
            statuses.append("no-probe")
            continue
        if not vmap:
            for c in cats:
                counts[c].append(0)
            statuses.append("verdicts-pending")
            continue
        ids = cell["ids"][:10]
        tally = {c: 0 for c in cats}
        for fid in ids:
            tally[vmap.get(fid, "poly")] += 1
        for c in cats:
            counts[c].append(tally[c])
        statuses.append("labelled")

    fig, ax = plt.subplots(figsize=(max(8, 2 * max(len(CELLS), 1)), 4.5))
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
    ax.set_title(f"SAE monosemanticity split — top-10 features per cell — "
                 f"{MODEL_ALIAS}", color="navy")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="best", fontsize=9)
    for i, m in enumerate(counts["mono"]):
        if m > 0:
            ax.text(x[i], m / 2, str(m), ha="center", va="center",
                    color="white", fontweight="bold", fontsize=10)
    # Annotate pending / no-probe cells so the empty bars aren't ambiguous.
    for i, status in enumerate(statuses):
        if status == "verdicts-pending":
            ax.text(x[i], 0.3, "verdicts\npending", ha="center", va="bottom",
                    fontsize=8, color="dimgray", style="italic")
        elif status == "no-probe":
            ax.text(x[i], 0.3, "no probe", ha="center", va="bottom",
                    fontsize=8, color="dimgray", style="italic")
    fig.tight_layout()
    path = FIG_DIR / "sae_monosemanticity_counts.png"
    add_interpretation(fig, caption_for(path.name))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path, counts, statuses


def main() -> int:
    global DEVICE, MODEL_ID, MODEL_ALIAS, PT_DIR, FIG_DIR, CELLS

    from config_io import resolve as resolve_model

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default: 1B).")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    MODEL_ALIAS = spec["alias"]
    MODEL_ID = spec["hf_id"]
    DEVICE = spec.get("device", "mps")

    PT_DIR = ROOT / "results" / MODEL_ALIAS / "sae" / "probe"
    FIG_DIR = ROOT / "results" / "figs" / MODEL_ALIAS / "sae"
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    CELLS = _resolve_profile_cells(MODEL_ALIAS)
    print(f"[disentanglement_figs] alias={MODEL_ALIAS}  "
          f"hf_id={MODEL_ID}  device={DEVICE}")
    print(f"[disentanglement_figs] profile cells: {CELLS}")
    print(f"[disentanglement_figs] probe dir:   {PT_DIR.relative_to(ROOT)}")
    print(f"[disentanglement_figs] fig dir:     {FIG_DIR.relative_to(ROOT)}")

    cells = load_cells()

    p1 = fig_top_feature_deltas(cells)
    print(f"wrote {p1.relative_to(ROOT)}")

    p2, union, shared = fig_feature_overlap(cells)
    print(f"wrote {p2.relative_to(ROOT)}  (union={len(union)}, shared={len(shared)})")
    if shared:
        shared_ids = [union[j] for j in shared]
        print(f"  features appearing in >=2 cells: {shared_ids}")

    p3, counts, statuses = fig_monosemanticity_counts(cells)
    print(f"wrote {p3.relative_to(ROOT)}")
    for i, k in enumerate(CELLS):
        print(f"  {k}: mono={counts['mono'][i]} poly={counts['poly'][i]} "
              f"noise={counts['noise'][i]}  [{statuses[i]}]")

    # Also write/refresh a thin summary md so the artifact lives at a
    # discoverable per-alias path. Detailed per-feature reasoning lives in
    # the existing hand-edited disentanglement.md (1B only) — this file is
    # auto-generated and overwritten on each run.
    out_md = ROOT / "results" / MODEL_ALIAS / "sae" / "disentanglement_figs.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# SAE Disentanglement Figures — {MODEL_ALIAS}",
        "",
        f"Auto-generated by `sae.disentanglement_figs --model {MODEL_ALIAS}`. "
        f"Profile-driven cells: {', '.join(f'{p}@L{l:02d}' for p, l in CELLS) or '(none)'}.",
        "",
        "## Per-cell top-10 SAE monosemanticity tally",
        "",
        "| pii_type | layer | mono | poly | noise | status |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for i, (pii, layer) in enumerate(CELLS):
        lines.append(
            f"| {pii} | L{layer:02d} | {counts['mono'][i]} | "
            f"{counts['poly'][i]} | {counts['noise'][i]} | {statuses[i]} |"
        )
    lines.append("")
    if any(s == "verdicts-pending" for s in statuses):
        lines.append(
            "Cells flagged `verdicts-pending` have probe artifacts on disk "
            "but no human-curated mono/poly/noise labels yet. Inspect the "
            f"top-3 max-activating contexts in `{PT_DIR.relative_to(ROOT)}/"
            "probe_*.md` and add entries to `VERDICTS_PER_ALIAS["
            f"\"{MODEL_ALIAS}\"]` in `src/sae/disentanglement_figs.py`."
        )
    if any(s == "no-probe" for s in statuses):
        lines.append("")
        lines.append(
            "Cells flagged `no-probe` have no probe artifact at the steering profile "
            "layer (e.g. Qwen3 addresses L06 / phones L03 — SAE coverage "
            "is L09/L18/L27 only). These are expected gaps; the figure "
            "renders a placeholder."
        )
    out_md.write_text("\n".join(lines) + "\n")
    print(f"wrote {out_md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
