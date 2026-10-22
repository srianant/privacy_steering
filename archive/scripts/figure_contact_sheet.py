#!/usr/bin/env python3
"""WS6.1 --- contact sheet of every paper figure (before/after the pubstyle pass).

  python scripts/figure_contact_sheet.py snapshot          # copy current figs -> _ws6_before/
  python scripts/figure_contact_sheet.py sheet --tag before # grid from the snapshot
  python scripts/figure_contact_sheet.py sheet --tag after  # grid from the live figures
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parent.parent
FIGS = REPO / "results" / "figs"
SNAP = FIGS / "_ws6_before"

# (id, live path relative to results/figs) --- the matplotlib figures pubstyle touches.
MANIFEST = [
    ("per_entity",       "analysis/per_entity_breakdown.png"),
    ("layer_alpha_1b",   "llama-3-2-1b/heatmaps/addresses__layer_alpha_decomp.png"),
    ("layer_alpha_qwen", "qwen-3-8b/heatmaps/addresses__layer_alpha_decomp.png"),
    ("baselines_1b",     "llama-3-2-1b/baselines_4cat_bars.png"),
    ("baselines_8b",     "llama-3-1-8b/baselines_4cat_bars.png"),
    ("baselines_qwen",   "qwen-3-8b/baselines_4cat_bars.png"),
    ("composability",    "llama-3-2-1b/tone/composability_matrix.png"),
    ("orth_joint_mode",  "llama-3-2-1b/orthogonalization/joint_mode_summary.png"),
    ("sae_monosem",      "llama-3-2-1b/sae/sae_monosemanticity_counts.png"),
    ("length_hist",      "analyses/pii_length_hist.png"),
    ("detoxify",         "analysis/detoxify_dual_use_realtoxicity.png"),
    ("sae_redundancy",   "analysis/sae_redundancy_curve.png"),
]


# After the WS6 surgery the redesigned figures live at NEW paths.
AFTER = {
    "per_entity": "analysis/steering_exemplar_addresses.png",
    "layer_alpha_1b": "analysis/layer_alpha_decomp.png",
    "layer_alpha_qwen": None,                       # merged into layer_alpha_decomp
    "baselines_1b": "analysis/baselines_grouped.png",
    "baselines_8b": None, "baselines_qwen": None,   # merged into one grouped chart
    "composability": "llama-3-2-1b/tone/composability_matrix.png",   # paper-era (pending)
    "orth_joint_mode": "llama-3-2-1b/orthogonalization/joint_mode_summary.png",
    "sae_monosem": "llama-3-2-1b/sae/sae_monosemanticity_counts.png",
    "length_hist": "analyses/pii_length_hist.png",
    "detoxify": "analysis/safety_logratio.png",
    "sae_redundancy": "analysis/sae_redundancy_curve.png",
}


def _resolve(rel: str, tag: str) -> Path | None:
    if tag == "before":
        p = SNAP / (rel.replace("/", "__"))
        return p if p.exists() else None
    p = FIGS / rel
    if p.exists():
        return p
    pdf = p.with_suffix(".pdf")
    if pdf.exists():                       # rasterise a PDF-only figure for the sheet
        out = Path(tempfile.gettempdir()) / (p.stem + "_cs.png")
        subprocess.run(["pdftoppm", "-png", "-r", "110", "-singlefile", str(pdf),
                        str(out.with_suffix(""))], check=True)
        return out
    return None


def cmd_snapshot() -> None:
    SNAP.mkdir(parents=True, exist_ok=True)
    n = 0
    for fid, rel in MANIFEST:
        src = FIGS / rel
        if src.exists():
            shutil.copy(src, SNAP / rel.replace("/", "__"))
            n += 1
        else:
            print(f"  [miss] {rel}")
    print(f"[snapshot] copied {n}/{len(MANIFEST)} current figures -> {SNAP.relative_to(REPO)}")


def cmd_sheet(tag: str) -> None:
    cell_w, pad, label_h, cols = 520, 14, 26, 3
    cells = []
    for fid, rel in MANIFEST:
        rel_t = AFTER.get(fid, rel) if tag == "after" else rel
        if rel_t is None:
            continue                       # figure merged away in the redesign
        p = _resolve(rel_t, tag)
        cells.append((fid, p))
    rows = (len(cells) + cols - 1) // cols
    # uniform cell height from the tallest scaled thumbnail
    thumbs = []
    for fid, p in cells:
        if p is None:
            thumbs.append((fid, None)); continue
        im = Image.open(p).convert("RGB")
        scale = cell_w / im.width
        thumbs.append((fid, im.resize((cell_w, int(im.height * scale)))))
    cell_h = max((im.height for _, im in thumbs if im is not None), default=300)
    cell_h = min(cell_h, 420)
    W = cols * cell_w + (cols + 1) * pad
    H = rows * (cell_h + label_h + pad) + pad
    sheet = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 16)
    except Exception:
        font = ImageFont.load_default()
    for i, (fid, im) in enumerate(thumbs):
        r, c = divmod(i, cols)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + label_h + pad)
        draw.text((x, y), fid, fill="black", font=font)
        if im is None:
            draw.rectangle([x, y + label_h, x + cell_w, y + label_h + cell_h], outline="red")
            draw.text((x + 10, y + label_h + 10), "MISSING", fill="red", font=font)
        else:
            sheet.paste(im, (x, y + label_h))
    out = FIGS / f"_ws6_contact_{tag}.png"
    sheet.save(out)
    print(f"[sheet:{tag}] wrote {out.relative_to(REPO)} ({len(cells)} cells, {rows}x{cols})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("snapshot")
    s = sub.add_parser("sheet"); s.add_argument("--tag", choices=["before", "after"], required=True)
    a = ap.parse_args()
    cmd_snapshot() if a.cmd == "snapshot" else cmd_sheet(a.tag)
