#!/usr/bin/env python3
"""Finalize Figure 1 after a Nano Banana 2 run and a label check.

Reads paper/figures/fig1_checks_raw.png (the generator's output), writes paper/figures/fig1_checks.png
with dpi metadata set so that the image prints at the AAAI column width (3.3125 in), appends a
verification row to paper/figures/fig1_labels.md and records the raster exemption with the file's
sha256 in paper/aaai/figure_exemptions.json (read by scripts/check_numbers.py and
scripts/check_anonymity.py).

    .venv/bin/python scripts/fig1_finalize.py --checked-by "<name>" --result "all 13 labels exact"
Run it only after the PNG has been inspected against paper/figures/fig1_labels.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "paper" / "figures" / "fig1_checks_raw.png"
OUT = ROOT / "paper" / "figures" / "fig1_checks.png"
LABELS = ROOT / "paper" / "figures" / "fig1_labels.md"
EXEMPT = ROOT / "paper" / "aaai" / "figure_exemptions.json"
COLUMN_IN = 3.3125


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checked-by", required=True)
    ap.add_argument("--result", required=True, help="outcome of the label check, e.g. 'all 13 labels exact'")
    a = ap.parse_args()
    im = Image.open(RAW)
    w, h = im.size
    dpi = w / COLUMN_IN
    if dpi < 300:
        raise SystemExit(f"{w}px wide gives only {dpi:.0f} dpi at column width; need >= 300")
    im.save(OUT, dpi=(dpi, dpi), optimize=True)
    sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
    today = time.strftime("%Y-%m-%d")
    rel = str(OUT.relative_to(ROOT))
    ex = json.loads(EXEMPT.read_text()) if EXEMPT.is_file() else {"_doc": "Raster figures the text lints cannot read. Each entry: the file, its sha256 at inspection, who inspected it for stray numbers and identity strings, and the statement the lints print.", "figures": []}
    ex["figures"] = [e for e in ex["figures"] if e["path"] != rel] + [{
        "path": rel, "sha256": sha, "inspected_on": today, "inspected_by": a.checked_by,
        "statement": f"Figure 1 image: contains only the labels listed in paper/figures/fig1_labels.md ({a.result}); every number is in the caption as text; {w}x{h}px, {dpi:.0f} dpi at column width",
    }]
    EXEMPT.write_text(json.dumps(ex, indent=2) + "\n")
    L = LABELS.read_text().rstrip("\n").splitlines()
    L = [l for l in L if not l.startswith("| (filled after generation)")]
    L.append(f"| {today} | {rel} | {sha[:16]}… | {a.checked_by} | {a.result}; {w}x{h}px, {dpi:.0f} dpi |")
    LABELS.write_text("\n".join(L) + "\n")
    print(f"wrote {rel} ({w}x{h}, {dpi:.0f} dpi), sha256 {sha[:16]}…; exemption recorded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
