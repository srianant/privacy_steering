#!/usr/bin/env python3
"""WS8.4 --- numeric-claim source checker (CI gate).

Extracts the load-bearing, drift-prone numeric claims from paper/main.tex ---
toxicity ratios (X.Yx), bootstrap CIs ([a, b]), and the headline cosines --- and
checks each against results/claims_manifest.json, which maps every such value to
the results file that sources it. Exits non-zero if any extracted claim is
unsourced, so it can run in CI.

Out of scope (documented in the manifest): structural numbers --- layer indices,
d_model, sample sizes (n=...), and sweep/percentage counts --- which are fixed by
config/data and are low drift risk.

    python scripts/check_numbers.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
# The paper of record is paper/aaai/ (main.tex, sections/, generated/); top-level paper/*.tex
# is also linted if any exists. archive/ is never linted.
TEX_FILES = sorted(set((REPO / "paper").glob("*.tex")) | set((REPO / "paper" / "aaai").rglob("*.tex")))
# Causal language that needs a counterfactual artifact behind it (see CLAUDE.md,
# "Mechanism and contradiction discipline"). A line matching this must carry
# \\mech{<key>} (or a "% mech: <key>" comment) whose key is in the manifest's
# "mechanisms" section with existing protocol + result files.
CAUSAL = re.compile(r"corpus-driven|driven by|dissolv|caused by|is due to|explained by|artifact of|attributable to", re.I)
MECH_REF = re.compile(r"\\mech\{([^}]+)\}|%\s*mech:\s*([\w.-]+)")
# Claims about what cited work does NOT do, or would do (see CLAUDE.md, rule 7). These are the
# sentences a reference check never reads: the paper exists, the sentence about it may still be false.
# A matching line must carry \\lit{<key>}; the key is in the manifest's "literature" section with the
# bib key, the passage or the full-text search that supports the claim, and the date it was read.
# Positive descriptions of a cited paper are not matched; this rule covers negatives and counterfactuals.
LIT = re.compile(r"\bnone (of (the|these) (two|three|four|studies|papers|evaluations|benchmarks)|of them|reports?|measures?|scores?)\b|\bnot scored\b|\bno generated text\b"
                 r"|\b(does|do|did) not (report|measure|score|evaluate|arise)\b|\bwould (have )?(pass|miss)"
                 r"|\bno (earlier|prior|existing|previous) (work|paper|study|studies|evaluation)|\bunlike (prior|previous|earlier)\b"
                 r"|\b(is|are) the first to\b", re.I)
LIT_REF = re.compile(r"\\lit\{([^}]+)\}")
BIB = REPO / "paper" / "references.bib"
MANIFEST = REPO / "results" / "claims_manifest.json"


def norm_ci(a: str, b: str) -> str:
    return f"{a},{b}"


def main() -> int:
    if not TEX_FILES:
        print("no .tex files under paper/ (archive excluded): nothing to lint")
        return 0
    tex = "\n".join(f.read_text() for f in TEX_FILES)
    man = json.loads(MANIFEST.read_text())
    mechanisms = man.get("mechanisms", {})
    ratios_known = {k.replace("\\times", "").strip() for k in man["ratios"]}
    cis_known = {norm_ci(*re.findall(r"[\d.]+", k)) for k in man["cis"]}
    cos_known = set(man["cosines"])

    # strip $, \times, \% so CI bounds like [1.4\times, 4.1\times] normalise cleanly
    clean = tex.replace("\\times", "").replace("\\%", "").replace("$", "")

    unsourced = []

    # ratios (require the \times marker, read from raw tex)
    for m in re.finditer(r"(\d+\.\d+)\$?\\times", tex):
        if m.group(1) not in ratios_known:
            unsourced.append(("ratio", m.group(1) + "x", _line(tex, m.start())))

    # CIs (integer or decimal bounds)
    for m in re.finditer(r"\[\s*(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)\s*\]", clean):
        if "." not in m.group(1) and "." not in m.group(2):
            continue  # pure-integer pairs are ranges (e.g. judge scores, layers), not CIs
        key = norm_ci(m.group(1), m.group(2))
        if key not in cis_known:
            unsourced.append(("CI", f"[{m.group(1)}, {m.group(2)}]", _line(clean, m.start())))

    # headline cosines / drops we track explicitly
    for val in cos_known:
        pass  # presence-only; these are known-good
    for m in re.finditer(r"=\s*0\.99\d|=\s*0\.83\d|drop\}? ?=? ?0\.83\d", tex):
        v = re.search(r"0\.\d+", m.group(0)).group(0)
        if v[:5] not in {c[:5] for c in cos_known}:
            unsourced.append(("cos", v, _line(tex, m.start())))

    # \ref to a section label renders empty under the AAAI kit (secnumdepth 0); use a worded pointer
    for m in re.finditer(r"\\ref\{sec:[^}]*\}", tex):
        unsourced.append(("xref", m.group(0) + " renders empty (sections unnumbered); use a worded pointer", _line(tex, m.start())))

    # raster figures: numbers inside an image cannot be linted; each must be exempted with its hash
    ex_path = REPO / "paper" / "aaai" / "figure_exemptions.json"
    exemptions = json.loads(ex_path.read_text()).get("figures", []) if ex_path.is_file() else []
    for name in set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex)):
        if not name.lower().endswith((".png", ".jpg", ".jpeg")):
            continue
        hits = [e for e in exemptions if Path(e["path"]).name == Path(name).name]
        if not hits:
            unsourced.append(("figure", f"raster {name} has no entry in paper/aaai/figure_exemptions.json", 0))
        else:
            e = hits[0]
            f = REPO / e["path"]
            ok = f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == e.get("sha256")
            if not ok:
                unsourced.append(("figure", f"raster {e['path']}: missing or sha256 changed since inspection", 0))
            else:
                print(f"EXEMPT raster figure {e['path']} (inspected {e.get('inspected_on')}): {e.get('statement')}")

    # mechanism claims: causal phrasing must point at a committed counterfactual
    n_mech = 0
    for i, line in enumerate(tex.splitlines(), 1):
        # the quoted verdict name ``corpus-driven'' is a mention of CASEVal's label, not a causal claim
        probe = line.replace("``corpus-driven''", "").replace("\\emph{corpus-driven}", "")
        if line.lstrip().startswith("%") or not CAUSAL.search(probe):
            continue
        n_mech += 1
        refs = [a or b for a, b in MECH_REF.findall(line)]
        if not refs:
            unsourced.append(("mechanism", "no \\mech{key} on a causal sentence", i))
            continue
        for key in refs:
            entry = mechanisms.get(key)
            if entry is None:
                unsourced.append(("mechanism", f"\\mech{{{key}}} not in manifest", i))
                continue
            for field in ("protocol", "result"):
                if not (REPO / entry.get(field, "")).is_file():
                    unsourced.append(("mechanism", f"{key}: {field} file missing ({entry.get(field)})", i))

    # literature claims: a negative or counterfactual statement about cited work needs a ledger entry
    literature = man.get("literature", {})
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", BIB.read_text())) if BIB.is_file() else set()
    n_lit = 0
    for i, line in enumerate(tex.splitlines(), 1):
        if line.lstrip().startswith("%"):
            continue
        refs = LIT_REF.findall(line)
        if not LIT.search(line) and not refs:
            continue
        n_lit += 1
        if not refs:
            unsourced.append(("literature", "no \\lit{key} on a negative or counterfactual claim about other work", i))
            continue
        for key in refs:
            entry = literature.get(key)
            if not isinstance(entry, dict):
                unsourced.append(("literature", f"\\lit{{{key}}} not in manifest", i))
                continue
            missing = [f for f in ("cites", "claim", "kind", "source", "source_sha256", "checked_on") if not entry.get(f)]
            if entry.get("kind") == "quote" and not entry.get("quotes"):
                missing.append("quotes")
            if entry.get("kind") == "absence" and not entry.get("search_terms"):
                missing.append("search_terms")
            if entry.get("kind") not in ("quote", "absence"):
                missing.append("kind in {quote, absence}")
            if missing:
                unsourced.append(("literature", f"{key}: missing {', '.join(missing)}", i))
            for c in entry.get("cites", []):
                if c not in bib_keys:
                    unsourced.append(("literature", f"{key}: cites {c}, not in references.bib", i))

    n_ratio = len(re.findall(r"\d+\.\d+\$?\\times", tex))
    n_ci = len(re.findall(r"\[\s*\d+(?:\.\d+)?\s*,\s*\d+(?:\.\d+)?\s*\]", clean))
    print(f"checked {n_ratio} ratio + {n_ci} CI + {n_mech} mechanism + {n_lit} literature claim instances against {MANIFEST.name}")
    if unsourced:
        print(f"\nFAIL: {len(unsourced)} UNSOURCED claim(s):")
        for kind, val, ln in unsourced:
            print(f"  [{kind}] {val}  (line {ln})")
        return 1
    print("PASS: every tracked numeric claim is sourced.")
    return 0


def _line(text: str, idx: int) -> int:
    return text.count("\n", 0, idx) + 1


if __name__ == "__main__":
    sys.exit(main())
