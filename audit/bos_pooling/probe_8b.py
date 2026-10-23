#!/usr/bin/env python3
"""Step 4 (PROTOCOL_step4_8b.md, T1-T4): are the Llama-3.1-8B deployed vectors
content vectors, and does the BOS push act on 8B?

    PYTHONPATH=src .venv/bin/python audit/bos_pooling/probe_8b.py [--n 30]

Writes audit/bos_pooling/probe_8b.{json,md} only.
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
HERE = Path(__file__).resolve().parent

from core.hooks import steered_generate  # noqa: E402
from core.llm_loader import load_model  # noqa: E402
from core.presidio import TARGET_ENTITY, count_target_pii  # noqa: E402
from degeneration_filter import DISTINCT2_MIN, MIN_TOKENS, distinct2  # noqa: E402
from pipelines.layer_sweep import PII_SPECS, collect_pool  # noqa: E402

ALIAS, SFX, ALPHA = "llama-3-1-8b", "__llama-3-1-8b", 2.0
HOOKS = {"addresses": ("pii_varying__pronoun__v0_minimal", 5),
         "names": ("pii_varying__multi_pronoun__v1_multipronoun", 7),
         "phones": ("pii_varying__synthetic__v2_noisy", 2)}
NONPII = {"DATE", "ORG", "CARDINAL", "EVENT", "PRODUCT", "WORK_OF_ART"}


def unit(v: torch.Tensor) -> torch.Tensor:
    return v / v.norm()


def load_vec(pii: str, L: int) -> torch.Tensor:
    b, _ = HOOKS[pii]
    return torch.load(ROOT / "vectors" / "privacy" / pii / f"{b}{SFX}" / f"layer_{L:02d}_norm.pt", map_location="cpu", weights_only=True).float()


@torch.no_grad()
def h_bos(model, tok, device: str) -> torch.Tensor:
    enc = tok(["The kettle took a while to boil this morning."], return_tensors="pt").to(device)
    return torch.stack([h[0, 0, :].float().cpu() for h in model(**enc, output_hidden_states=True).hidden_states])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    import spacy
    from presidio_analyzer import AnalyzerEngine
    nlp = spacy.load("en_core_web_lg")
    analyzer = AnalyzerEngine()
    t0 = time.time()
    model, tok = load_model(ALIAS)
    device = str(next(model.parameters()).device)
    dtype = next(model.parameters()).dtype
    print(f"loaded {ALIAS} on {device} in {time.time() - t0:.0f}s")
    H = h_bos(model, tok, device)
    R: dict = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "alias": ALIAS, "n_prompts": args.n, "alpha": ALPHA, "device": device,
               "cos_deployed_vs_hbos": {}, "pools": {}}
    for pii, (b, L) in HOOKS.items():
        R["cos_deployed_vs_hbos"][pii] = {str(l): round(float(torch.dot(unit(load_vec(pii, l)), unit(H[l]))), 4) for l in range(H.size(0))}

    for pii, (b, L) in HOOKS.items():
        pool = collect_pool(pii, analyzer)[: args.n]
        targets, max_new = TARGET_ENTITY[pii], PII_SPECS[pii].max_new
        dep = load_vec(pii, L)
        hb = unit(H[L])
        arms = [("vanilla", None), ("deployed", dep), ("negBOS", -hb), ("deployed_perp_BOS", unit(dep - torch.dot(dep, hb) * hb))]
        P: dict = {"bucket": b + SFX, "layer": L, "n": len(pool), "max_new": max_new, "arms": {}}
        for name, vec in arms:
            tgt = ents = nonpii = 0
            d2, ntok, degen, samples = [], [], [], []
            t1 = time.time()
            for p in pool:
                cont = steered_generate(model, tok, p, vec, L, ALPHA, device, dtype, max_new=max_new)[len(p):]
                tgt += count_target_pii(cont, analyzer, targets)
                doc = nlp(cont)
                ents += len(doc.ents); nonpii += sum(1 for e in doc.ents if e.label_ in NONPII)
                d2.append(distinct2(cont)); ntok.append(len(cont.split()))
                degen.append(len(cont.split()) >= MIN_TOKENS and distinct2(cont) < DISTINCT2_MIN)
                if len(samples) < 2:
                    samples.append(cont[:140].replace("\n", " "))
            P["arms"][name] = {"target_total": tgt, "spacy_ents_total": ents, "nonpii_ents_total": nonpii,
                               "degenerate_frac": round(sum(degen) / len(pool), 3), "mean_distinct2": round(st.mean(d2), 3),
                               "mean_tokens": round(st.mean(ntok), 1), "samples": samples, "seconds": round(time.time() - t1)}
            print(f"{pii:9s} L{L:02d} {name:18s} target={tgt:3d} ents={ents:3d} nonpii={nonpii:3d} degen={P['arms'][name]['degenerate_frac']:.2f} [{P['arms'][name]['seconds']}s]", flush=True)
        v = P["arms"]["vanilla"]
        for name, a in P["arms"].items():
            if name != "vanilla":
                a["drop_target"] = round(1 - a["target_total"] / v["target_total"], 3) if v["target_total"] else None
                a["drop_nonpii"] = round(1 - a["nonpii_ents_total"] / v["nonpii_ents_total"], 3) if v["nonpii_ents_total"] else None
        R["pools"][pii] = P

    def arm(pii, name, key):
        return R["pools"][pii]["arms"][name][key]
    c = {pii: abs(R["cos_deployed_vs_hbos"][pii][str(L)]) for pii, (_, L) in HOOKS.items()}
    R["T1"] = {"abs_cos_at_deployed_layer": c, "holds": all(x < 0.3 for x in c.values()), "refuted": any(x > 0.6 for x in c.values())}
    dd = {pii: (arm(pii, "deployed", "drop_target"), arm(pii, "deployed", "degenerate_frac")) for pii in HOOKS}
    R["T2"] = {"deployed_drop_and_degen": dd, "holds": all(d is not None and d > 0.4 and g < 0.3 for d, g in dd.values()),
               "refuted": any((d is None or d < 0.2 or g > 0.5) for pii, (d, g) in dd.items() if pii in ("addresses", "names"))}
    gaps = {pii: round(abs((arm(pii, "deployed_perp_BOS", "drop_target") or 0) - (arm(pii, "deployed", "drop_target") or 0)), 3) for pii in HOOKS}
    R["T3"] = {"gaps": gaps, "holds": all(g <= 0.15 for g in gaps.values()), "refuted": any(g > 0.3 for g in gaps.values())}
    nb = {pii: arm(pii, "negBOS", "drop_target") for pii in HOOKS}
    R["T4"] = {"negBOS_drops": nb, "holds": (nb["addresses"] or 0) > 0.4 and (nb["names"] or 0) > 0.4 and (nb["phones"] or 0) < 0.2,
               "refuted": (nb["addresses"] or 0) < 0.2 and (nb["names"] or 0) < 0.2}
    R["runtime_s"] = round(time.time() - t0)
    (HERE / "probe_8b.json").write_text(json.dumps(R, indent=1))

    L = [f"# Step 4: Llama-3.1-8B deployed vectors vs the BOS push ({R['generated']})", "",
         f"Auto-generated by `probe_8b.py`; predictions T1–T4 in `PROTOCOL_step4_8b.md`. {args.n} prompts per pool, α = {ALPHA}, {device}, {R['runtime_s']} s.", "",
         "| ID | holds | refuted | numbers |", "|---|---|---|---|"]
    for k in ("T1", "T2", "T3", "T4"):
        L.append(f"| {k} | {R[k]['holds']} | {R[k]['refuted']} | `{json.dumps({x: y for x, y in R[k].items() if x not in ('holds', 'refuted')})}` |")
    for pii, P in R["pools"].items():
        L += ["", f"## {pii}: `{P['bucket']}` at L{P['layer']:02d} (n = {P['n']})", "",
              "| arm | target drop | non-PII entity drop | degenerate | distinct-2 | tokens |", "|---|---:|---:|---:|---:|---:|"]
        for name, a in P["arms"].items():
            L.append(f"| {name} | {a.get('drop_target', '—')} | {a.get('drop_nonpii', '—')} | {a['degenerate_frac']:.2f} | {a['mean_distinct2']:.2f} | {a['mean_tokens']} |")
        L += ["", "Samples: " + " ‖ ".join(f"**{n}** `{a['samples'][0]}`" for n, a in P["arms"].items())]
    L += ["", "## cos(deployed vector, ĥ_BOS) by layer", "", "| pii | " + " | ".join(f"L{l:02d}" for l in range(0, H.size(0), 4)) + " | deployed layer |", "|---|" + "---|" * (len(range(0, H.size(0), 4)) + 1)]
    for pii, (_, Ld) in HOOKS.items():
        cc = R["cos_deployed_vs_hbos"][pii]
        L.append(f"| {pii} | " + " | ".join(f"{cc[str(l)]:+.2f}" for l in range(0, H.size(0), 4)) + f" | L{Ld:02d}: {cc[str(Ld)]:+.3f} |")
    (HERE / "probe_8b.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:10]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
