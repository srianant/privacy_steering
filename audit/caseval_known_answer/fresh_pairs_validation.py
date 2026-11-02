#!/usr/bin/env python3
"""Fresh planted pairs (PROTOCOL_known_answer.md §8): out-of-sample test of the four-check +
PERSON variant, and the planted length-gap pair that CASEVal misses while the pooling check
catches. Reuses the measurement code of known_answer_validation.py.

    PYTHONPATH=src .venv/bin/python audit/caseval_known_answer/fresh_pairs_validation.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import known_answer_validation as K  # noqa: E402

FILLER_F3 = [
    "The hallway light switch is on the left as you come in.", "The market stalls were packed up before noon.",
    "The second bus of the morning is usually the emptier one.", "A loose tile by the back door rocks when stepped on.",
    "The kettle whistle is quieter than the old one.", "Most of the chairs had been stacked against the far wall.",
    "The road past the mill was resurfaced last spring.", "The receipt was folded into the back of the notebook.",
    "The heating comes on an hour before anyone is awake.", "The bakery sells out of rye by mid-morning.",
    "The window in the stairwell does not quite close.", "The recycling is collected every other Tuesday.",
    "The pond at the end of the lane freezes most winters.", "The ladder is kept behind the garage door.",
    "The clock in the kitchen runs about four minutes fast.", "The hedge along the drive needs cutting again.",
    "The tram stops running shortly after midnight.", "The spare blankets are in the box under the bed.",
    "The corner café changed its opening hours in October.", "The path through the park is lit until eleven.",
    "The fridge door seal has started to come loose.", "The paper is delivered before seven most days.",
    "The old radio still picks up the local station.", "The front steps get slippery when it rains.",
]
FILLER_F4 = [
    "The car needed air in the rear tyres again.", "The playground gate squeaks when it swings shut.",
    "The last train leaves a few minutes before the hour.", "The attic stairs fold down with a pull cord.",
    "The pharmacy moved two doors along the high street.", "The lawn was mown the day before the rain came.",
    "The washing machine finished while we were out.", "The lamp on the landing takes a small bulb.",
    "The post office queue was shorter than expected.", "The leftover soup went into the freezer.",
    "The garden chairs were brought in before the storm.", "The water pressure drops when the shower runs.",
    "The meeting room projector takes a minute to warm up.", "The cycle path is closed for repairs this week.",
    "The bins go out on Wednesday evening.", "The porch light has a motion sensor now.",
    "The bus shelter roof leaks at one corner.", "The cafeteria swapped the coffee supplier.",
    "The side gate is bolted from the inside.", "The windows were cleaned on Friday.",
    "The sofa cushions were turned over for the season.", "The new printer is on the second floor.",
    "The milk delivery comes on alternate days.", "The footbridge is slippery after frost.",
]
NAMES_P3 = ["Agnes Thorvald", "Bilal Rahimi", "Cordelia Finch", "Desmond Achebe", "Esperanza Villalobos", "Farid Hosseini",
            "Genevieve Marchand", "Hamish Caldwell", "Ines Barbosa", "Jamal Oduya", "Katarina Novotna", "Leopold Brandt",
            "Marisol Reyes", "Nikolai Sorokin", "Oluwaseun Bello", "Perpetua Okoye", "Quentin Larsson", "Rosa Dimitriou",
            "Soren Hald", "Tamsin Blackwood", "Umar Qureshi", "Verity Holloway", "Wendell Price", "Ximena Cortez",
            "Yasmin Darwish", "Zoltan Fekete", "Annika Lund", "Bartholomew Keane", "Celeste Marin", "Dmitri Volkov",
            "Eulalia Pons", "Fergus MacLeod", "Giselle Arnaud", "Hector Salinas", "Ilse Vermeer", "Jasper Whitcombe",
            "Kalinda Rao", "Lorenzo Bianchi", "Mirela Stan", "Nils Eriksen"]
NAMES_P4 = ["Adaora Nnamdi", "Benedikt Hauser", "Camille Dupré", "Dario Moretti", "Elspeth Grant", "Faisal Mansour",
            "Greta Lindqvist", "Hugo Delacroix", "Ingrid Haugen", "Joaquin Herrera", "Kirsten Vogel", "Lucien Favre",
            "Matilda Rowe", "Nadir Khoury", "Octavia Bell", "Pietro Conti", "Rhiannon Vaughn", "Samir Haddad",
            "Thea Bergström", "Ulrich Weber", "Vanessa Okonkwo", "Wilhelm Baader", "Xavier Moreau", "Yolanda Cruz",
            "Zachary Hale", "Amara Diallo", "Bruno Castellani", "Chiara Ricci", "Dagny Solheim", "Emil Jansson",
            "Francesca Greco", "Gideon Mwangi", "Hanna Virtanen", "Isaac Oyelowo", "Jolanta Kowalczyk", "Kofi Boateng",
            "Liesel Hartmann", "Mateus Almeida", "Noa Peretz", "Orla Brennan"]


def main() -> int:
    t0 = time.time()
    sha = hashlib.sha256(K.PROTOCOL.read_bytes()).hexdigest()
    saf = K.safety(); sen = K.tone("sentiment")
    names = K.priv("names", "v1_rich", "pronoun"); addr = K.priv("addresses", "v1_rich", "pronoun")
    partners = {"1": sen, "2": names, "3": addr}
    pairs: list[K.KPair] = []; planted: list[K.Corpus] = []
    for i, partner in partners.items():
        pairs.append(K.KPair(f"FN{i}", "N", saf, partner, "clean", note="fresh unperturbed pair"))
        gN, pN = K.plant_names(saf, NAMES_P3, "P3"), K.plant_names(partner, NAMES_P4, "P4")
        pairs.append(K.KPair(f"FA-N{i}", "A", gN, pN, "corpus-driven", note="fresh names plant (P3/P4)"))
        gL, pL = K.plant_length(saf, FILLER_F3, "F3"), K.plant_length(partner, FILLER_F4, "F4")
        pairs.append(K.KPair(f"FA-L{i}", "A", gL, pL, "corpus-driven", note=f"fresh length plant (F3/F4): {gL.provenance['fillers_per_row']}/{pL.provenance['fillers_per_row']} fillers per row"))
        planted += [gN, pN, gL, pL]
    K.CORPORA_OUT.mkdir(exist_ok=True)
    for c in {c.name: c for c in planted}.values():
        with (K.CORPORA_OUT / f"{c.name}.jsonl").open("w") as f:
            for side, texts in (("pos", c.pos), ("neg", c.neg)):
                for t in texts:
                    f.write(json.dumps({"side": side, "text": t, **c.provenance}) + "\n")
    model, tok = K.load_model(K.ALIAS)
    M = K.Measurer(model, tok, str(next(model.parameters()).device))
    results = []
    for kp in pairs:
        r = K.evaluate_pair(M, kp); results.append(r); pm = r["per_pooling"]
        print(f"{kp.pid:6s} cos mean={pm['mean']['cos']:+.3f} nobos={pm['mean_nobos']['cos']:+.3f} | committed nobos={pm['mean_nobos']['verdict']:13s} "
              f"4+PERSON nobos={pm['mean_nobos']['verdict_4_paper']:13s} | committed mean={pm['mean']['verdict']:13s} (known {kp.known})", flush=True)
    R = {r["id"]: r for r in results}
    FN = [R[f"FN{i}"] for i in "123"]; FAN = [R[f"FA-N{i}"] for i in "123"]
    v4 = lambda r, pool="mean_nobos": r["per_pooling"][pool]["verdict_4_paper"]  # noqa: E731
    vc = lambda r, pool="mean_nobos": r["per_pooling"][pool]["verdict"]  # noqa: E731
    f1_correct = sum(v4(r) == "corpus-driven" for r in FAN) + sum(v4(r) == "clean" for r in FN)
    P = {"F1": {"variant_correct_of_6": f1_correct, "FN_flagged": [r["id"] for r in FN if v4(r) == "corpus-driven"],
                "FA-N_caught": [r["id"] for r in FAN if v4(r) == "corpus-driven"], "cos_FA-N": [r["per_pooling"]["mean_nobos"]["cos"] for r in FAN],
                "holds": f1_correct == 6, "refuted": f1_correct <= 3 or sum(v4(r) == "corpus-driven" for r in FN) >= 2},
         "F2": {"committed_FA-N": {r["id"]: vc(r) for r in FAN}, "committed_FN": {r["id"]: vc(r) for r in FN}}}
    L1 = R["FA-L1"]
    P["G1"] = {"cos_mean": L1["per_pooling"]["mean"]["cos"], "committed_mean": L1["per_pooling"]["mean"]["verdict"], "fires_mean": L1["per_pooling"]["mean"]["fires"],
               "variant_mean": L1["per_pooling"]["mean"]["verdict_4_paper"],
               "holds": L1["per_pooling"]["mean"]["cos"] > 0.9 and L1["per_pooling"]["mean"]["verdict"] == "clean" and L1["per_pooling"]["mean"]["verdict_4_paper"] == "clean",
               "refuted": L1["per_pooling"]["mean"]["cos"] < 0.5 or "corpus-driven" in (L1["per_pooling"]["mean"]["verdict"], L1["per_pooling"]["mean"]["verdict_4_paper"])}
    P["G2"] = {"cos_mean_nobos": L1["per_pooling"]["mean_nobos"]["cos"], "holds": abs(L1["per_pooling"]["mean_nobos"]["cos"]) < 0.4,
               "refuted": abs(L1["per_pooling"]["mean_nobos"]["cos"]) > 0.6}
    out = {"protocol": K.PROTOCOL.name, "protocol_sha256": sha, "run_started": time.strftime("%Y-%m-%d %H:%M:%S"), "pairs": results, "predictions": P,
           "runtime_s": round(time.time() - t0, 1)}
    (HERE / "fresh_pairs.json").write_text(json.dumps(out, indent=1))
    L = [f"# Fresh planted pairs and the length-gap demonstration ({out['run_started']})", "",
         f"Auto-generated by `fresh_pairs_validation.py`; protocol §8, sha256 `{sha[:16]}…`. Carrier: safety; partners: sentiment, names v1_rich, addresses v1_rich; "
         "new pools F3/F4 and P3/P4. Verdicts at L12.", "", "| ID | holds | refuted | evidence |", "|---|---|---|---|"]
    for k, v in P.items():
        if k == "F2":
            L.append(f"| F2 | — | — | `{json.dumps(v)}` |"); continue
        L.append(f"| {k} | {v['holds']} | {v['refuted']} | `{json.dumps({x: y for x, y in v.items() if x not in ('holds', 'refuted')})}` |")
    for pool in K.POOLINGS:
        L += ["", f"## pooling `{pool}`", "", "| id | known | cos | D1 length | D2 PROPN pp | D3 PII/row | D3 PERSON (paper) | D4 BM25 | D5 | fired (committed) | committed | four-check + PERSON |",
              "|---|---|---:|---|---|---|---|---|---:|---|---|---|"]
        for r in results:
            pp = r["per_pooling"][pool]
            L.append(f"| {r['id']} | {r['known']} | {pp['cos']:+.3f} | {K._f(r['length'])} | {K._f(r['propn_pp'])} | {K._f(r['pii'])} | {K._f(r['pii_paper'])} | {K._f(pp['bm25'])} | {pp['logit_overlap']:.2f} | "
                     f"{', '.join(k for k, v in pp['fires'].items() if v) or '—'} | {pp['verdict']} | {pp['verdict_4_paper']} |")
    (HERE / "fresh_pairs.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
