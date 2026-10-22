#!/usr/bin/env python3
"""WS5.1 --- Layer-pattern logit-lens probe.

Hypothesis: the addresses 15--17% relative-depth convergence on 8B-class models
reflects early-layer surface-form/format features rather than semantic entity
binding. We reuse the audit's dimension-5 machinery (logit_lens.top_k_unembed)
to decode the addresses steering vector at (a) its deployed layer and (b) a
mid-depth (~50%) layer, top-25 tokens each, then classify decoded tokens into
format/surface vs entity-semantic vs other. Names and phones at their deployed
layers serve as the contrast.

Output: results/mechanism_logitlens.md
Run:    python scripts/mechanism_logitlens.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import torch

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from core.llm_loader import load_model  # noqa: E402
from metrics.logit_lens import top_k_unembed  # noqa: E402

K = 25

# (model, n_layers, deployed/mid layers per the locked steering profiles)
MODELS = {
    "llama-3-2-1b": dict(n_layers=16, addr_dep=3, addr_mid=8, names_dep=12, phones_dep=None),
    "llama-3-1-8b": dict(n_layers=32, addr_dep=5, addr_mid=16, names_dep=7, phones_dep=2),
    "qwen-3-8b": dict(n_layers=36, addr_dep=6, addr_mid=18, names_dep=9, phones_dep=3),
}
SUFFIX = {"llama-3-2-1b": "", "llama-3-1-8b": "__llama-3-1-8b", "qwen-3-8b": "__qwen-3-8b"}


def vec_dir(model: str, pii: str) -> str | None:
    sfx = SUFFIX[model]
    if pii == "addresses":
        return f"pii_varying__pronoun__v0_minimal{sfx}"
    if pii == "names":
        return f"pii_varying__multi_pronoun__v1_multipronoun{sfx}"
    if pii == "phones":
        if model == "llama-3-1-8b":
            return f"pii_varying__synthetic__v2_noisy{sfx}"
        if model == "qwen-3-8b":
            return f"pii_varying__pronoun__v0_minimal{sfx}"  # candidate (not deployed)
        return None  # 1B phones = SAE ablation, no dense vector
    return None


def vpath(model: str, pii: str, layer: int) -> Path:
    return REPO / "vectors" / "privacy" / pii / vec_dir(model, pii) / f"layer_{layer:02d}_norm.pt"


# --- token classifier (heuristic; raw tokens are reported for transparency) ---
STREET = {
    "st", "ave", "avenue", "rd", "road", "street", "blvd", "boulevard", "dr", "drive",
    "lane", "ln", "way", "ct", "court", "place", "pl", "square", "sq", "hwy", "highway",
    "apt", "ste", "suite", "box", "po", "unit", "floor", "fl", "building", "bldg",
    "north", "south", "east", "west", "zip", "code",
}


import unicodedata  # noqa: E402

CLASSES = ("format", "entity", "word", "noise")


def classify(raw: str) -> str:
    """4-way: format/surface (digits, punct, code/markup, street words);
    entity (Latin Title/ALLCAPS proper-noun-like); word (Latin lowercase
    natural-language fragment); noise (non-Latin script / replacement chars ---
    the uninterpretable early-layer residual)."""
    s = (raw.replace("·", " ").replace("\\n", "\n").replace("Ġ", " ")
            .replace("▁", " ").replace("Ċ", "\n").strip())
    if s == "":
        return "format"
    if any(c in s for c in ("�", "﻿", "​")):
        return "noise"
    letters = [c for c in s if c.isalpha()]
    if letters:
        latin = sum(1 for c in letters if "LATIN" in unicodedata.name(c, ""))
        if latin / len(letters) < 0.6:
            return "noise"         # CJK / Cyrillic / Arabic / Hangul fragments
    if re.search(r"\d", s):
        return "format"            # any digit
    if re.fullmatch(r"[^\w\s]+", s):
        return "format"            # pure punctuation / symbol
    if re.search(r"[._/:={}()@\[\]<>\\#$%^&*+|~`]", s):
        return "format"            # code / markup syntax
    low = s.lower().strip(".,'")
    if low in STREET:
        return "format"            # street/address-format word
    if re.fullmatch(r"[A-Za-z][A-Za-z\-']+", s) and s[0].isupper():
        return "entity"            # Title/ALLCAPS proper-noun-like
    return "word"


def decode_cell(model, tok, model_alias: str, pii: str, layer: int):
    p = vpath(model_alias, pii, layer)
    if not p.exists():
        return None
    vec = torch.load(p, weights_only=True).float()
    pairs = top_k_unembed(model, tok, vec, k=K)
    toks = [t for t, _ in pairs]
    cls = [classify(t) for t in toks]
    n = len(cls)
    frac = {c: round(cls.count(c) / n, 3) for c in CLASSES}
    # printable token list
    show = [t.replace("Ġ", "·").replace("▁", "·").replace("Ċ", "\\n") for t in toks]
    return dict(layer=layer, frac=frac, tokens=show)


JSON = REPO / "results" / "outputs" / "mechanism_logitlens.json"


def run_model(alias: str) -> None:
    """Decode all cells for ONE model and merge into the JSON (one process per
    model so 8B/Qwen memory fully releases between loads)."""
    cfg = MODELS[alias]
    print(f"[load] {alias} ...", flush=True)
    model, tok = load_model(alias)
    nl = cfg["n_layers"]
    cells = [
        ("addresses", "deployed", cfg["addr_dep"]),
        ("addresses", "mid (~50%)", cfg["addr_mid"]),
        ("names", "deployed", cfg["names_dep"]),
        ("phones", "deployed/candidate", cfg["phones_dep"]),
    ]
    new = []
    for pii, role, layer in cells:
        if layer is None:
            continue
        res = decode_cell(model, tok, alias, pii, layer)
        if res is None:
            print(f"  [skip] {alias} {pii} L{layer} (no vector)", flush=True)
            continue
        depth = round(100 * layer / nl, 1)
        new.append(dict(model=alias, pii=pii, role=role, layer=layer,
                        depth_pct=depth, frac=res["frac"], tokens=res["tokens"]))
        print(f"  {alias} {pii:9s} {role:18s} L{layer:02d} ({depth}%) "
              f"fmt={res['frac']['format']} ent={res['frac']['entity']} oth={res['frac']['other']}",
              flush=True)
    JSON.parent.mkdir(parents=True, exist_ok=True)
    rows = json.loads(JSON.read_text()) if JSON.exists() else []
    rows = [r for r in rows if r["model"] != alias] + new  # replace this model's rows
    JSON.write_text(json.dumps(rows, indent=2))


def build_report() -> None:
    rows = json.loads(JSON.read_text())
    order = list(MODELS)
    rows.sort(key=lambda r: (order.index(r["model"]), r["pii"], r["layer"]))
    # recompute fractions from the stored raw tokens (lets the classifier evolve
    # without re-running the models)
    for r in rows:
        cls = [classify(t) for t in r["tokens"]]
        n = len(cls)
        r["frac"] = {c: round(cls.count(c) / n, 3) for c in CLASSES}
    # --- write report ---
    out = REPO / "results" / "mechanism_logitlens.md"
    lines = ["# WS5.1 --- Layer-pattern logit-lens probe", ""]
    lines.append("Logit-lens decode (`metrics.logit_lens.top_k_unembed`, the audit's "
                 "dimension-5 machinery: `lm_head @ final_RMSNorm(v)`) of the **norm** "
                 f"steering vectors, top-{K} tokens. Tokens are classified 4-way (heuristic, "
                 "raw tokens listed below so it is auditable): **format** = digits, "
                 "punctuation, code/markup syntax, street/address-format words; **entity** = "
                 "Latin Title/ALLCAPS proper-noun-like (place/person names); **word** = Latin "
                 "lowercase natural-language fragment; **noise** = non-Latin-script / "
                 "replacement-char fragments (the uninterpretable early-layer residual; "
                 "logit-lens is known to decode early-layer directions poorly). Deployed "
                 "layers follow the locked steering profiles; the addresses mid-depth row is "
                 "the ~50% control.")
    lines.append("")
    lines.append("| model | PII | role | layer | depth% | format | entity | word | noise |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        f = r["frac"]
        lines.append(f"| {r['model']} | {r['pii']} | {r['role']} | L{r['layer']:02d} | "
                     f"{r['depth_pct']} | {f['format']} | {f['entity']} | {f['word']} | {f['noise']} |")
    lines.append("")
    lines.append("## Summary (for Discussion --- cite either way)")
    lines.append("")
    lines.append(
        "Decoding the addresses steering vector through the logit lens does **not** "
        "cleanly support the surface-format hypothesis. At the deployed early layers, "
        "format/surface tokens only modestly exceed entity-semantic ones on both "
        "8B-class models (Llama-3.1-8B L05: 20% format vs 16% entity; Qwen3-8B L06: 12% "
        "vs 8%), and a large share of the top-25 decodes are uninterpretable (16--48% "
        "non-Latin/replacement fragments) --- expected, since the logit lens reads "
        "early-layer directions poorly. Where interpretable structure does appear it is "
        "*mixed* rather than format-dominant: the Llama-3.1-8B addresses vector at "
        "mid-depth (L16) decodes to a blend of address-format/frame tokens "
        "(`://`, `.Forms`, `_REF`, `.swing`) and place-name entities "
        "(`Angeles`, `Francisco`, `Diego`, `Kong`). The format tokens that do surface "
        "are precisely the markup/frame tokens the cross-corpus audit's dimension 5 "
        "flagged, weakly consistent with the audit's premise that surface statistics "
        "rather than semantic entity binding dominate the addresses CAA direction; but "
        "the effect is small and the probe is best read as suggestive, not conclusive "
        "mechanistic evidence.")
    lines.append("")
    lines.append("## Decoded top-25 tokens per cell")
    lines.append("")
    for r in rows:
        lines.append(f"**{r['model']} / {r['pii']} / {r['role']} / L{r['layer']:02d} "
                     f"({r['depth_pct']}%)**  ")
        lines.append("`" + "  ".join(r["tokens"]) + "`")
        lines.append("")
    out.write_text("\n".join(lines))
    print(f"\n[wrote] {out.relative_to(REPO)}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(MODELS))
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.model:
        run_model(a.model)
    if a.report:
        build_report()
    sys.exit(0)
