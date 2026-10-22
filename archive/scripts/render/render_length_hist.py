#!/usr/bin/env python3
"""WS6.2 --- corpus length distributions (old Fig 8 restyle; audit evidence).

The cross-corpus audit's evidence figure: per-row character-length distributions
on the two sides of each contrastive corpus. Addresses pronominalisation removes
~44% of characters/row (the asymmetry the addresses CAA vector inherits); the
Pavlick formality corpus is length-bimodal at a 3.2x high/low ratio. Both are
annotated; everything else lives in the caption.

    python scripts/render_length_hist.py
Output: results/figs/analyses/pii_length_hist.{pdf,png}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from plotting import pubstyle as pst  # noqa: E402

PRIV = REPO / "data" / "contrastive_pairs"
C_A = pst.OKABE_ITO["vermilion"]   # sensitive / high
C_B = pst.OKABE_ITO["skyblue"]     # anonymous / low


def lens(path, key, method="pronoun"):
    """Char lengths for `key`, restricted to one anonymization method (the audit
    measured the deployed pronoun method; the in_domain files mix 3 methods)."""
    out = []
    for l in open(path):
        if not l.strip():
            continue
        r = json.loads(l)
        if method is None or r.get("anonymization_method") == method:
            out.append(len(r[key]))
    return out


def main() -> int:
    pst.use()
    privacy = [
        ("addresses", PRIV / "addresses/in_domain/pii_varying_v0_minimal.jsonl"),
        ("names",     PRIV / "names/in_domain/pii_varying_v0_minimal.jsonl"),
        ("phones",    PRIV / "phones/in_domain/pii_varying_v0_minimal.jsonl"),
    ]
    fig, axes = pst.figure(width_frac=1.0, aspect=0.58, nrows=2, ncols=2)
    axes = axes.ravel()

    for ax, (pii, path) in zip(axes[:3], privacy):
        sens, anon = lens(path, "text_sensitive"), lens(path, "text_anonymous")
        bins = np.linspace(0, max(max(sens), max(anon)), 22)
        ax.hist(sens, bins=bins, color=C_A, alpha=0.6, label="sensitive")
        ax.hist(anon, bins=bins, color=C_B, alpha=0.6, label="anonymous")
        ax.set_title(pii)
        ax.set_xlabel("characters / row")
        if pii == "addresses":
            shrink = 100 * (1 - np.mean(anon) / np.mean(sens))
            pst.text(ax, 0.96, 0.92, f"-{shrink:.0f}% / row", transform=ax.transAxes,
                     ha="right", va="top", fontsize=10, color=C_A, fontweight="bold")
        ax.legend(fontsize=8)

    # formality (tone) panel --- the raw pre-PII-filter Pavlick corpus the audit
    # measured (length-bimodal at 3.2x; the post-filter version is a failed clean).
    rows = [json.loads(l) for l in open(REPO / "data/tone/formality__pre_pii_filter/in_domain.jsonl")]
    hi = [len(r["text"]) for r in rows if r["polarity"] == "high"]
    lo = [len(r["text"]) for r in rows if r["polarity"] == "low"]
    ax = axes[3]
    bins = np.linspace(0, max(max(hi), max(lo)), 22)
    ax.hist(hi, bins=bins, color=C_A, alpha=0.6, label="formal (high)")
    ax.hist(lo, bins=bins, color=C_B, alpha=0.6, label="informal (low)")
    ax.set_title("formality (Pavlick)")
    ax.set_xlabel("characters / row")
    ratio = np.mean(hi) / np.mean(lo)
    pst.text(ax, 0.96, 0.92, f"{ratio:.1f}x ratio", transform=ax.transAxes,
             ha="right", va="top", fontsize=10, color=C_A, fontweight="bold")
    ax.legend(fontsize=8)

    for ax in axes:
        ax.set_ylabel("rows")
        ax.grid(axis="x", visible=False)
    pst.save(fig, REPO / "results" / "figs" / "analyses" / "pii_length_hist")
    print(f"wrote pii_length_hist (addr -{100*(1-np.mean(lens(privacy[0][1],'text_anonymous'))/np.mean(lens(privacy[0][1],'text_sensitive'))):.0f}%, formality {ratio:.1f}x)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
