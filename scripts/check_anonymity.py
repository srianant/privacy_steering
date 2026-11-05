#!/usr/bin/env python3
"""Double-blind check for paper/aaai.

Scans the LaTeX sources, the generated fragments, the bibliography and the built PDF (text and
metadata) for strings that would identify the authors or point at an earlier submission. Raster
figures cannot be scanned as text; each one must be listed in paper/aaai/figure_exemptions.json
with its sha256 and the date it was inspected by a person, and the check reports those exemptions
explicitly. A listed figure whose sha256 no longer matches fails the check.

    .venv/bin/python scripts/check_anonymity.py
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PAPER = REPO / "paper" / "aaai"
EXEMPTIONS = PAPER / "figure_exemptions.json"

# Identity strings. Author names and handles are matched case-insensitively as whole words.
IDENTITY = [
    r"\bsrini\b", r"ananthakrishnan", r"srianant", r"gmail", r"\bsan jose state\b", r"\bsjsu\b",
]
# Pointers to the archived submissions.
PRIOR = [
    r"earlier submission", r"prior submission", r"previous submission",
    r"our (earlier|previous|prior) (paper|work|submission|version)", r"the (earlier|previous|prior) paper",
    r"openreview", r"anonymous\.4open", r"github\.com/srianant",
]
# Case-sensitive: the archived build's name (a common word in lower case).
PRIOR_CS = [r"\bJUDGe\b"]
# Words that usually smuggle self-reference in; reported as warnings, not failures.
WARN = [r"\bpublished\b", r"\bresubmi", r"\brejected\b", r"\breviewer\b",
        # words that point at history outside the paper (audit 2026-11-04); review every hit
        r"\bold verdict\b", r"\bthe report\b", r"\brecords\b", r"\boriginally\b", r"\bshipped\b", r"\bwould have been reported\b", r"\bwe wrote\b", r"\bwe had\b"]


def scan(text: str, pats: list[str], flags: int = re.I) -> list[tuple[str, str]]:
    hits = []
    for pat in pats:
        for m in re.finditer(pat, text, flags):
            line = text[: m.start()].count("\n") + 1
            hits.append((pat, f"line {line}: …{text[max(0, m.start()-40): m.end()+40].strip()}…"))
    return hits


def main() -> int:
    fails: list[str] = []
    warns: list[str] = []
    files = sorted(PAPER.glob("main.tex")) + sorted((PAPER / "sections").glob("*.tex")) + sorted((PAPER / "generated").glob("*.tex"))
    for f in files:
        text = "\n".join(l for l in f.read_text().splitlines() if not l.lstrip().startswith("%"))
        for pat, ctx in scan(text, IDENTITY + PRIOR) + scan(text, PRIOR_CS, 0):
            fails.append(f"{f.relative_to(REPO)}: /{pat}/ {ctx}")
        for pat, ctx in scan(text, WARN):
            warns.append(f"{f.relative_to(REPO)}: /{pat}/ {ctx}")
    bib = REPO / "paper" / "references.bib"
    notes = re.findall(r"^\s*note\s*=.*$", bib.read_text(), re.M)
    if notes:
        fails.append(f"{bib.relative_to(REPO)}: {len(notes)} note field(s) would print in the references")
    pdf = PAPER / "main.pdf"
    if pdf.is_file():
        info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        for key in ("Author", "Creator", "Producer", "Title", "Subject", "Keywords"):
            m = re.search(rf"^{key}:\s*(.*)$", info, re.M)
            if m and scan(m.group(1), IDENTITY):
                fails.append(f"main.pdf metadata {key}: {m.group(1)!r}")
        text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
        for pat, ctx in scan(text, IDENTITY + PRIOR) + scan(text, PRIOR_CS, 0):
            fails.append(f"main.pdf text: /{pat}/ {ctx}")
    else:
        warns.append("main.pdf not built; PDF text and metadata not checked")
    # raster figures: must be exempted with a matching hash
    rasters = [p for p in (REPO / "paper" / "figures").glob("*.png")] + [p for p in PAPER.glob("*.png")]
    used = set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", "\n".join(f.read_text() for f in files)))
    ex = json.loads(EXEMPTIONS.read_text()) if EXEMPTIONS.is_file() else {"figures": []}
    by_path = {e["path"]: e for e in ex.get("figures", [])}
    for name in used:
        if not name.lower().endswith((".png", ".jpg", ".jpeg")):
            continue
        cands = [p for p in rasters if p.name == Path(name).name]
        if not cands:
            fails.append(f"raster figure {name} referenced but not found")
            continue
        p = cands[0]
        rel = str(p.relative_to(REPO))
        e = by_path.get(rel)
        if e is None:
            fails.append(f"raster figure {rel} has no entry in {EXEMPTIONS.relative_to(REPO)}")
            continue
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if sha != e.get("sha256"):
            fails.append(f"raster figure {rel}: sha256 changed since it was inspected ({e.get('inspected_on')})")
        else:
            print(f"EXEMPT (raster, inspected {e.get('inspected_on')} by {e.get('inspected_by')}): {rel} — {e.get('statement')}")
    for w in warns:
        print("WARN", w)
    if fails:
        print(f"\nFAIL: {len(fails)} anonymity problem(s):")
        for f in fails:
            print("  -", f)
        return 1
    print(f"PASS: {len(files)} tex files, bib notes, PDF text and metadata clean; {len(used)} figure reference(s) checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
