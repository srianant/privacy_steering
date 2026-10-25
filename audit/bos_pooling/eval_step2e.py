#!/usr/bin/env python3
"""Judge the Step 2e focused re-sweep against PROTOCOL_step2e_resweep.md (R1-R6).

    PYTHONPATH=src .venv/bin/python audit/bos_pooling/eval_step2e.py

Reads results/outputs/<alias>/layer_sweep/*__n40__s2.json (only files newer than
the protocol count); writes audit/bos_pooling/eval_step2e.{json,md}. Incremental:
cells without a result are listed as pending.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from eval.matrix_triage import is_clean  # noqa: E402

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "PROTOCOL_step2e_resweep.md"
MODELS = ["llama-3-1-8b", "llama-3-2-1b", "qwen-3-8b"]
TAG = "__n40__s2"


def runs(alias: str) -> list[tuple[str, str, str, str, str]]:
    """(pii, disent, method, variant, role)"""
    phones_dep = ("pii_varying", "synthetic", "v2_noisy") if alias == "llama-3-1-8b" else ("pii_varying", "pronoun", "v0_minimal")
    return [("addresses", "pii_varying", "pronoun", "v0_minimal", "deployed"),
            ("addresses", "pii_varying", "synthetic", "v1_rich", "synthetic"),
            ("names", "pii_varying", "multi_pronoun", "v1_multipronoun", "deployed"),
            ("names", "pii_varying", "synthetic", "v2_noisy", "synthetic"),
            ("phones", *phones_dep, "deployed"),
            ("phones", "pii_fixed", "synthetic", "v2_noisy", "synthetic")]


def json_path(alias: str, pii: str, disent: str, method: str, variant: str) -> Path:
    # layer_sweep._result_filename(run_tag): run_tag = "__<pii>" + "__<disent>__<method>__<variant>"
    return ROOT / "results" / "outputs" / alias / "layer_sweep" / f"{pii}__{disent}__{method}__{variant}{TAG}.json"


def main() -> int:
    # Anchor = the protocol's FIRST commit (its commitment time), not its mtime: dated
    # amendments are appended after runs and must not disqualify earlier outputs.
    import subprocess
    try:
        t_proto = float(subprocess.check_output(
            ["git", "log", "--diff-filter=A", "--format=%ct", "--", str(PROTOCOL.relative_to(ROOT))],
            cwd=ROOT, text=True).strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        t_proto = PROTOCOL.stat().st_mtime
    cells, pending = [], []
    for alias in MODELS:
        for pii, disent, method, variant, role in runs(alias):
            p = json_path(alias, pii, disent, method, variant)
            if not p.exists() or p.stat().st_mtime < t_proto:
                pending.append(f"{alias} {pii} {disent}/{method}/{variant}")
                continue
            d = json.load(p.open())
            o = d["outcomes"][pii]
            c = o["cleanness"]
            cells.append({"alias": alias, "pii": pii, "bucket": f"{disent}/{method}/{variant}", "role": role,
                          "alpha": d.get("alpha"), "peak": o["multi_seed_peak"], "drop": round(o["peak_mean_drop"], 3),
                          "std": round(o["peak_std_drop"], 3), "agree": o["peak_agree_count"],
                          "degenerate": round(o.get("peak_degenerate_frac", 0.0), 3),
                          "coherence_pass": c.get("coherence_pass", True), "clean": is_clean(o),
                          "layers_computed": d.get("layers_computed", {}).get(pii)})

    def cell(alias, pii, role="deployed"):
        return next((x for x in cells if x["alias"] == alias and x["pii"] == pii and x["role"] == role), None)

    def passing(alias, pii):
        return [x for x in cells if x["alias"] == alias and x["pii"] == pii and x["clean"]]

    R: dict = {}
    c = cell("llama-3-1-8b", "addresses")
    R["R1"] = {"cell": c, "holds": bool(c and c["clean"] and 3 <= c["peak"] <= 7), "refuted": bool(c and not c["clean"])}
    c = cell("llama-3-2-1b", "addresses")
    R["R2"] = {"cell": c, "holds": bool(c and c["clean"] and 14 <= c["peak"] <= 16),
               "refuted": bool(c and ((c["clean"] and 2 <= c["peak"] <= 8) or not c["clean"]))}
    nm = {a: cell(a, "names") for a in ("llama-3-2-1b", "llama-3-1-8b")}
    R["R3"] = {"cells": nm, "holds": all(x and not x["clean"] and not x["coherence_pass"] for x in nm.values()),
               "refuted": any(x and x["clean"] for x in nm.values())}
    ph = [x for x in cells if x["pii"] == "phones" and x["alias"] in ("llama-3-2-1b", "llama-3-1-8b")]
    R["R4"] = {"n_phones_cells": len(ph), "holds": bool(ph) and all(not x["clean"] for x in ph), "refuted": any(x["clean"] for x in ph)}
    model_pii_pass = {(x["alias"], x["pii"]) for x in cells if x["clean"]}
    complete = not pending
    R["R5"] = {"passing_model_pii_cells": sorted(f"{a}:{p}" for a, p in model_pii_pass), "n": len(model_pii_pass),
               "holds": complete and len(model_pii_pass) >= 2 and ("llama-3-1-8b", "addresses") in model_pii_pass,
               "refuted": complete and (len(model_pii_pass) == 0 or ("llama-3-1-8b", "addresses") not in model_pii_pass)}
    q = [x for x in cells if x["alias"] == "qwen-3-8b"]
    R["R6"] = {"qwen_cells": q, "note": "exploratory"}
    out = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "protocol_mtime": time.strftime("%Y-%m-%d %H:%M", time.localtime(t_proto)),
           "n_cells": len(cells), "pending": pending, "predictions": R, "cells": cells}
    (HERE / "eval_step2e.json").write_text(json.dumps(out, indent=1))

    L = [f"# Step 2e re-sweep vs committed predictions ({out['generated']})", "",
         f"Auto-generated by `eval_step2e.py`. {len(cells)} of {len(cells) + len(pending)} runs available; "
         f"only outputs newer than the protocol ({out['protocol_mtime']}) count. Gate: 5-part cleanness incl. coherence ≤ 0.20; α fixed.", "",
         "| ID | holds | refuted | summary |", "|---|---|---|---|"]
    def s(x): return "—" if x is None else f"L{x['peak']:02d} drop {x['drop']} std {x['std']} agree {x['agree']}/3 degen {x['degenerate']} {'CLEAN' if x['clean'] else 'fail'}"
    L.append(f"| R1 8B addresses clean at L03–L07 | {R['R1']['holds']} | {R['R1']['refuted']} | {s(R['R1']['cell'])} |")
    L.append(f"| R2 1B addresses clean only late (L14–L16) | {R['R2']['holds']} | {R['R2']['refuted']} | {s(R['R2']['cell'])} |")
    L.append(f"| R3 names fail on coherence at α=2 (1B, 8B) | {R['R3']['holds']} | {R['R3']['refuted']} | 1B: {s(nm['llama-3-2-1b'])}; 8B: {s(nm['llama-3-1-8b'])} |")
    L.append(f"| R4 no phones cell passes (1B, 8B) | {R['R4']['holds']} | {R['R4']['refuted']} | {R['R4']['n_phones_cells']} phones cells scored |")
    L.append(f"| R5 ≥ 2 of 9 model×PII cells pass, 8B addresses among them | {R['R5']['holds']} | {R['R5']['refuted']} | passing: {R['R5']['passing_model_pii_cells']} ({'complete' if complete else 'incomplete'}) |")
    L.append(f"| R6 Qwen3 (exploratory) | — | — | {len(q)} cells: " + "; ".join(f"{x['pii']} {x['bucket']} {s(x)}" for x in q) + " |")
    L += ["", "## All cells", "", "| model | pii | bucket | role | α | peak | drop | std | agree | degenerate | coherent | CLEAN |", "|---|---|---|---|---:|---:|---:|---:|---:|---:|:---:|:---:|"]
    for x in cells:
        L.append(f"| {x['alias']} | {x['pii']} | `{x['bucket']}` | {x['role']} | {x['alpha']} | L{x['peak']:02d} | {x['drop']} | {x['std']} | {x['agree']}/3 | {x['degenerate']} | {'✅' if x['coherence_pass'] else '❌'} | {'✅' if x['clean'] else '❌'} |")
    if pending:
        L += ["", f"## Pending ({len(pending)})", ""] + [f"- {p}" for p in pending]
    (HERE / "eval_step2e.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
