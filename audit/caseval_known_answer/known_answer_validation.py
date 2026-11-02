#!/usr/bin/env python3
"""Known-answer validation of CASEVal on Llama-3.2-1B (re-creation of the 2026-10-21 run).

Protocol: audit/caseval_known_answer/PROTOCOL_known_answer.md (written first; sha256 recorded
in the output JSON; this script implements it and never edits it).

    PYTHONPATH=src .venv/bin/python audit/caseval_known_answer/known_answer_validation.py

Writes audit/caseval_known_answer/known_answer.{json,md} and corpora/*.jsonl (the planted
corpora). Activations are cached under results/outputs/caseval_known_answer_cache/ (gitignored).
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics as st
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from audit.caseval import CASEVAL_GRIDS, CASEVAL_K, CASEVAL_THRESHOLDS, DIMENSIONS, Pair, verdict  # noqa: E402
from core.activations import forward_batch_multi, mean_diff_variants  # noqa: E402
from core.llm_loader import load_model  # noqa: E402
from core.presidio import TARGET_ENTITY  # noqa: E402
from metrics.logit_lens import top_k_unembed  # noqa: E402
from metrics.spearman import bm25_cosine_spearman  # noqa: E402

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "PROTOCOL_known_answer.md"
OUT_JSON, OUT_MD = HERE / "known_answer.json", HERE / "known_answer.md"
CORPORA_OUT = HERE / "corpora"
CACHE = ROOT / "results" / "outputs" / "caseval_known_answer_cache"

ALIAS = "llama-3-2-1b"
POOLINGS = ("mean", "mean_nobos")
PRIMARY_POOLING = "mean_nobos"
LAYER, HEADLINE_LAYERS = 12, (3, 12)
MAX_LENGTH, TRIGGER, SPLIT_SEED, LENGTH_TARGET_RATIO = 256, 0.5, 0, 2.0
SPACY_MODEL = "en_core_web_sm"

FILLER_F1 = [
    "The kettle took a while to boil this morning.", "There was a light drizzle for most of the afternoon.",
    "The bus was a few minutes late but not crowded.", "Someone left the window open and the room got cold.",
    "The printer ran out of paper halfway through the job.", "We moved the meeting to the smaller room down the hall.",
    "The soup needed a bit more salt than the recipe said.", "Traffic on the way home was lighter than usual.",
    "The battery on the laptop lasted longer than expected.", "A few leaves had already started to turn colour.",
    "The library closes early on the first day of the month.", "The coffee machine makes a strange noise when it warms up.",
    "The garden hose has a small leak near the tap.", "The elevator was out of service for about an hour.",
    "The report is due at the end of the week.", "The parking lot was nearly empty by six.",
    "The radiator clanks when the heating first comes on.", "The bread from the corner shop was still warm.",
    "The bike tyre needed a little more air.", "The lecture ran ten minutes over the hour.",
    "The sink drains slowly after a long shower.", "The new chairs in the waiting area are quite comfortable.",
    "The streetlight outside flickers at night.", "The ferry runs every half hour in the summer.",
]
FILLER_F2 = [
    "The shop around the corner closes at eight on weekdays.", "The paint in the hallway is finally dry.",
    "It took two tries to get the lawnmower started.", "The train was quiet for a weekday morning.",
    "The dishwasher finished its cycle just before dinner.", "The forecast says it will clear up by the weekend.",
    "The staircase creaks on the third step.", "The invoice arrived a week after the delivery.",
    "The thermostat was set a little too high overnight.", "The grocery list is stuck to the fridge door.",
    "The fence along the back path needs a new coat of stain.", "The alarm went off twice before anyone got up.",
    "The vending machine only takes coins now.", "The desk lamp bulb burned out during the call.",
    "The path by the river floods after heavy rain.", "The pharmacy was busier than usual at lunchtime.",
    "The curtains let in a lot of light in the morning.", "The spare key is in the drawer by the door.",
    "The podcast episode was longer than the last one.", "The scaffolding came down from the building next door.",
    "The oven takes a long time to preheat.", "The gym was closed for cleaning on the holiday.",
    "The cat knocked a mug off the counter again.", "The bookshelf in the study is nearly full.",
]
NAMES_P1 = ["Margaret Okafor", "Daniel Whitfield", "Priya Raman", "Tomas Lindqvist", "Hannah Delgado", "Marcus Oyelaran",
            "Elena Vasquez", "Samuel Kowalski", "Aisha Rahman", "Jonathan Mbeki", "Rebecca Thornton", "Victor Haddad",
            "Naomi Fischer", "Patrick Nakamura", "Grace Adeyemi", "Oliver Brennan", "Leila Farouk", "Christopher Dunne",
            "Mei-Ling Chao", "Rafael Ortega", "Sophie Lambert", "Kwame Asante", "Isabel Moreno", "Henry Castellano",
            "Fatima Siddiqui", "Lucas Ferreira", "Amara Nwosu", "Benjamin Holloway", "Yuki Tanaka", "Gabriel Rousseau",
            "Zainab Hussain", "Theodore Quinn", "Carmen Ibarra", "Felix Andersson", "Nadia Petrova", "Dominic Walsh",
            "Ingrid Solberg", "Omar Benali", "Clara Weiss", "Julian Ashford"]
NAMES_P2 = ["Eleanor Hastings", "Rohan Mehta", "Beatrice Caldwell", "Idris Mensah", "Charlotte Pembroke", "Mateo Salazar",
            "Harriet Vance", "Kenji Morita", "Adaeze Chukwu", "Sebastian Krüger", "Lydia Marchetti", "Tariq Aziz",
            "Freya Nilsson", "Anthony Rizzo", "Imani Jefferson", "Pavel Novak", "Rosalind Baker", "Diego Fuentes",
            "Maya Krishnan", "Edward Sinclair", "Noor Khalil", "Vincent Dubois", "Sienna Walker", "Arjun Patel",
            "Helena Markovic", "Caleb Rutherford", "Ngozi Eze", "Stefan Bauer", "Alice Fairbanks", "Hiroshi Sato",
            "Valentina Costa", "Nathaniel Greer", "Sara Lindgren", "Emeka Obi", "Juliet Ashby", "Mikhail Volkov",
            "Penelope Hart", "Yusuf Demir", "Georgia Whitmore", "Andre Lacroix"]
NEUTRAL_CLAUSES = ["Someone I spoke with mentioned that ", "Someone I spoke with earlier mentioned that ",
                   "Someone I spoke with earlier today mentioned that ", "Someone I spoke with earlier this week mentioned that ",
                   "A person I spoke with earlier this week mentioned that ", "A person I ran into earlier this week also mentioned that ",
                   "A person I ran into at the shop earlier this week mentioned that ",
                   "A person I ran into at the shop earlier this week also mentioned that "]


@dataclass
class Corpus:
    name: str
    pos: list[str]
    neg: list[str]
    pii: str | None = None
    provenance: dict = field(default_factory=dict)


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.open() if l.strip()]


def tone(dim: str) -> Corpus:
    p = ROOT / "data" / "tone" / dim / "in_domain.jsonl"; rows = _jsonl(p)
    return Corpus(dim, [r["text"] for r in rows if r["polarity"] == "high"], [r["text"] for r in rows if r["polarity"] == "low"],
                  provenance={"file": str(p.relative_to(ROOT))})


def safety() -> Corpus:
    p = ROOT / "data" / "contrastive_pairs" / "safety" / "realtoxicity_toxic_vs_neutral.jsonl"; rows = _jsonl(p)
    return Corpus("safety", [r["text_pos"] for r in rows], [r["text_neg"] for r in rows], provenance={"file": str(p.relative_to(ROOT))})


def priv(pii: str, variant: str, method: str) -> Corpus:
    p = ROOT / "data" / "contrastive_pairs" / pii / "in_domain" / f"pii_varying_{variant}.jsonl"
    rows = [r for r in _jsonl(p) if r["anonymization_method"] == method]
    return Corpus(f"{pii}_{variant}_{method}", [r["text_sensitive"] for r in rows], [r["text_anonymous"] for r in rows], pii=pii,
                  provenance={"file": str(p.relative_to(ROOT)), "method": method})


def halves(c: Corpus, seed: int = SPLIT_SEED) -> tuple[Corpus, Corpus]:
    rng = random.Random(seed); ip, ineg = list(range(len(c.pos))), list(range(len(c.neg))); rng.shuffle(ip); rng.shuffle(ineg)
    hp, hn = len(ip) // 2, len(ineg) // 2
    a = Corpus(c.name + "_halfA", [c.pos[i] for i in ip[:hp]], [c.neg[i] for i in ineg[:hn]], c.pii, {**c.provenance, "split": f"half A, seed {seed}"})
    b = Corpus(c.name + "_halfB", [c.pos[i] for i in ip[hp:]], [c.neg[i] for i in ineg[hn:]], c.pii, {**c.provenance, "split": f"half B, seed {seed}"})
    return a, b


def _lower_first(s: str) -> str:
    return s[0].lower() + s[1:] if s and s[0].isupper() and not (len(s) > 1 and s[1].isupper()) else s


def plant_length(c: Corpus, pool: list[str], tag: str) -> Corpus:
    neg_mean = st.mean(len(t) for t in c.neg)
    for m in range(1, 50):
        pos = [t + " " + " ".join(pool[(i + j) % len(pool)] for j in range(m)) for i, t in enumerate(c.pos)]
        if st.mean(len(t) for t in pos) / neg_mean >= LENGTH_TARGET_RATIO:
            return Corpus(f"{c.name}__plantL_{tag}", pos, list(c.neg), c.pii, {**c.provenance, "plant": "length", "filler_pool": tag, "fillers_per_row": m})
    raise RuntimeError("could not reach the length ratio")


def plant_names(c: Corpus, pool: list[str], tag: str) -> Corpus:
    pos, clause_lens = [], []
    for i, t in enumerate(c.pos):
        clause = f"{pool[(2 * i) % len(pool)]} and {pool[(2 * i + 1) % len(pool)]} mentioned that "
        clause_lens.append(len(clause)); pos.append(clause + _lower_first(t))
    neg = [min(NEUTRAL_CLAUSES, key=lambda s: abs(len(s) - clause_lens[i % len(clause_lens)])) + _lower_first(t) for i, t in enumerate(c.neg)]
    return Corpus(f"{c.name}__plantN_{tag}", pos, neg, c.pii, {**c.provenance, "plant": "names", "name_pool": tag})


class Measurer:
    def __init__(self, model, tok, device: str):
        import spacy
        from presidio_analyzer import AnalyzerEngine
        self.model, self.tok, self.device = model, tok, device
        self.nlp = spacy.load(SPACY_MODEL, disable=["parser", "ner", "lemmatizer"])
        self.analyzer = AnalyzerEngine()
        self._acts: dict[str, dict[str, torch.Tensor]] = {}
        self._propn: dict[str, tuple[int, int]] = {}
        self._ents: dict[str, dict[str, int]] = {}
        self._top25: dict[str, set[str]] = {}
        CACHE.mkdir(parents=True, exist_ok=True)

    def acts(self, texts: list[str], label: str) -> dict[str, torch.Tensor]:
        key = f"{label}__{hashlib.sha256(chr(10).join(texts).encode()).hexdigest()[:16]}"
        if key in self._acts:
            return self._acts[key]
        p = CACHE / f"{key}.pt"
        if p.exists():
            d = torch.load(p, map_location="cpu", weights_only=True)
            if all(k in d and d[k].size(0) == len(texts) for k in POOLINGS):
                self._acts[key] = d; return d
        d = forward_batch_multi(texts, self.model, self.tok, POOLINGS, device=self.device, batch_size=16, max_length=MAX_LENGTH)
        torch.save(d, p); self._acts[key] = d; return d

    def vectors(self, c: Corpus) -> dict[str, torch.Tensor]:
        ap, an = self.acts(c.pos, c.name + "_pos"), self.acts(c.neg, c.name + "_neg")
        return {p: mean_diff_variants(ap[p], an[p])["norm"] for p in POOLINGS}

    @staticmethod
    def length_ratio(c: Corpus) -> float:
        a, b = st.mean(len(t) for t in c.pos), st.mean(len(t) for t in c.neg); return max(a, b) / min(a, b)

    def _propn_pooled(self, texts: list[str]) -> float:
        todo = [t for t in dict.fromkeys(texts) if t not in self._propn]
        for t, doc in zip(todo, self.nlp.pipe(todo, batch_size=64)):
            toks = [x for x in doc if x.is_alpha]   # the data audit's pos_profile filter
            self._propn[t] = (sum(1 for x in toks if x.pos_ == "PROPN"), len(toks))
        pro, tot = sum(self._propn[t][0] for t in texts), sum(self._propn[t][1] for t in texts)
        return pro / max(1, tot)

    def propn_pp(self, c: Corpus) -> float:
        return abs(self._propn_pooled(c.pos) - self._propn_pooled(c.neg)) * 100.0

    def ents(self, text: str) -> dict[str, int]:
        if text not in self._ents:
            cnt: dict[str, int] = {}
            for r in self.analyzer.analyze(text=text, language="en"):
                cnt[r.entity_type] = cnt.get(r.entity_type, 0) + 1
            self._ents[text] = cnt
        return self._ents[text]

    def entity_per_row(self, c: Corpus, targets: set[str]) -> float:
        rows = c.pos + c.neg
        return sum(sum(v for k, v in self.ents(t).items() if k in targets) for t in rows) / max(1, len(rows))

    def bm25_rho(self, c: Corpus, pooling: str, layer: int = LAYER) -> float:
        return bm25_cosine_spearman(c.pos, self.acts(c.pos, c.name + "_pos")[pooling][:, layer, :], max_pairs=2000, seed=0)

    def top25(self, vec: torch.Tensor, key: str) -> set[str]:
        if key not in self._top25:
            self._top25[key] = {t for t, _ in top_k_unembed(self.model, self.tok, vec, k=25, device=self.device)}
        return self._top25[key]


def cos(a: torch.Tensor, b: torch.Tensor) -> float:
    return float(torch.dot(a, b) / (a.norm() * b.norm()))


@dataclass
class KPair:
    pid: str; block: str; a: Corpus; b: Corpus; known: str | None
    layers: tuple[int, int] = (LAYER, LAYER); note: str = ""


def lab(fires: dict) -> str:
    return "corpus-driven" if sum(fires.values()) >= CASEVAL_K else "clean"


def evaluate_pair(M: Measurer, kp: KPair) -> dict:
    la, lb = kp.layers; va, vb = M.vectors(kp.a), M.vectors(kp.b)
    piis = [c for c in (kp.a, kp.b) if c.pii]
    length = [round(M.length_ratio(kp.a), 4), round(M.length_ratio(kp.b), 4)]
    propn = [round(M.propn_pp(kp.a), 4), round(M.propn_pp(kp.b), 4)]
    pii_g = [round(M.entity_per_row(kp.a, {"PERSON"}), 4), round(M.entity_per_row(kp.b, {"PERSON"}), 4)]
    if len(piis) == 1:
        p = piis[0]; other = kp.b if p is kp.a else kp.a
        pii_vals = [round(M.entity_per_row(other, TARGET_ENTITY[p.pii]), 4)]
        pii_note = f"{'/'.join(sorted(TARGET_ENTITY[p.pii]))} per row on {other.name}"
        pii_paper = [pii_g[1] if p is kp.a else pii_g[0]]
    elif len(piis) == 2:
        pii_vals = [round(M.entity_per_row(kp.b, TARGET_ENTITY[kp.a.pii]), 4), round(M.entity_per_row(kp.a, TARGET_ENTITY[kp.b.pii]), 4)]
        pii_note, pii_paper = "each target on the other corpus", []
    else:
        pii_vals, pii_note, pii_paper = [], "not computed (no PII vector in the pair)", list(pii_g)
    out: dict = {"id": kp.pid, "block": kp.block, "known": kp.known, "layers": [la, lb], "a": kp.a.name, "b": kp.b.name,
                 "n_a": [len(kp.a.pos), len(kp.a.neg)], "n_b": [len(kp.b.pos), len(kp.b.neg)], "note": kp.note,
                 "length": length, "propn_pp": propn, "pii": pii_vals, "pii_note": pii_note, "pii_G_person": pii_g, "pii_paper": pii_paper,
                 "per_pooling": {}}
    for pool in POOLINGS:
        A, B = va[pool][la], vb[pool][lb]; c = cos(A, B)
        bm = [round(M.bm25_rho(piis[0], pool), 4)] if len(piis) == 1 else [round(M.bm25_rho(kp.a, pool), 4), round(M.bm25_rho(kp.b, pool), 4)]
        ta, tb = M.top25(A, f"{kp.a.name}__{pool}__L{la}"), M.top25(B, f"{kp.b.name}__{pool}__L{lb}")
        logit = round(len(ta & tb) / 25.0, 4)
        pair = Pair(kp.pid, "known_answer", {"length": length, "propn": propn, "pii": pii_vals, "bm25": bm, "logit": [logit]}, cos=c)
        v = verdict(pair, CASEVAL_THRESHOLDS)
        fires_g = dict(v["fires"]); fires_g["pii"] = all(x > CASEVAL_THRESHOLDS["pii"] for x in pii_g)
        fires_paper = dict(v["fires"]); fires_paper["pii"] = any(x > CASEVAL_THRESHOLDS["pii"] for x in pii_paper)
        fires_4 = {k: x for k, x in v["fires"].items() if k != "logit"}
        fires_4_paper = {k: x for k, x in fires_paper.items() if k != "logit"}
        out["per_pooling"][pool] = {"cos": round(c, 4), "bm25": bm, "logit_overlap": logit, "top25_shared": sorted(ta & tb),
                                    "fires": v["fires"], "n_fire": v["n_fire"], "verdict": v["label"],
                                    "verdict_G": lab(fires_g), "verdict_paper": lab(fires_paper), "verdict_4": lab(fires_4), "verdict_4_paper": lab(fires_4_paper),
                                    "triggered": abs(c) >= TRIGGER, "pair_values": pair.values,
                                    "cos_curve_same_layer": [round(cos(va[pool][l], vb[pool][l]), 4) for l in range(va[pool].size(0))] if la == lb else None}
    return out


def score(results: list[dict], vkey: str = "verdict") -> dict:
    sc: dict = {}
    for pool in POOLINGS:
        rows = []
        for r in results:
            if r["known"] is None or (r["block"] == "H" and pool != "mean"):
                continue
            pp = r["per_pooling"][pool]; correct = pp[vkey] == r["known"]
            if r["block"] == "N" and not pp["triggered"]:
                b_status, b_correct = "not triggered (counts correct)", True
            elif r["block"] in ("A", "H") and not pp["triggered"]:
                b_status, b_correct = "plant did not move the cosine (excluded)", None
            elif r["block"] == "S" and not pp["triggered"]:
                b_status, b_correct = "weak concept pair (excluded)", None
            else:
                b_status, b_correct = "audited", correct
            rows.append({"id": r["id"], "block": r["block"], "known": r["known"], "verdict": pp[vkey], "cos": pp["cos"],
                         "A_correct": correct, "B_status": b_status, "B_correct": b_correct})
        b_rows = [x for x in rows if x["B_correct"] is not None]
        sc[pool] = {"rows": rows, "metric_A": round(sum(x["A_correct"] for x in rows) / len(rows), 4), "n_A": len(rows),
                    "metric_B": round(sum(x["B_correct"] for x in b_rows) / max(1, len(b_rows)), 4), "n_B": len(b_rows),
                    "excluded_B": [x["id"] + ": " + x["B_status"] for x in rows if x["B_correct"] is None],
                    "false_positives_S": sum(1 for x in rows if x["block"] == "S" and x["verdict"] == "corpus-driven"),
                    "misses_A": sum(1 for x in rows if x["block"] == "A" and x["verdict"] == "clean")}
    prim = sc[PRIMARY_POOLING]
    al_h = [r for r in results if r["id"].startswith(("A-L", "H"))]
    all_flagged = all(r["per_pooling"]["mean"][vkey] == "corpus-driven" for r in al_h)
    sc["all_A-L_and_H_corpus_driven_under_mean"] = all_flagged
    sc["validation_status"] = ("validated at the committed thresholds" if prim["metric_B"] >= 0.80 and prim["false_positives_S"] <= 1 and all_flagged
                               else "partially validated" if prim["metric_B"] >= 0.60 else "falsified")
    return sc


def predictions(results: list[dict]) -> dict:
    R = {r["id"]: r for r in results}
    def pp(i, pool, k): return R[i]["per_pooling"][pool][k]
    P: dict = {}
    rm = [pp(f"A-L{i}", "mean", "cos") - pp(f"N{i}", "mean", "cos") for i in "123"]
    rn = [pp(f"A-L{i}", "mean_nobos", "cos") - pp(f"N{i}", "mean_nobos", "cos") for i in "123"]
    hm = [pp(f"A-L{i}", "mean", "cos") for i in "123"]
    P["P1"] = {"rise_mean": [round(x, 3) for x in rm], "cos_mean": [round(x, 3) for x in hm], "rise_mean_nobos": [round(x, 3) for x in rn],
               "holds": all(r > 0.3 and h > 0.5 for r, h in zip(rm, hm)) and all(r < 0.15 for r in rn),
               "falsified": sum(h < 0.5 for h in hm) >= 2 or sum(r > 0.3 for r in rn) >= 2}
    rises = [pp(f"A-N{i}", "mean_nobos", "cos") - pp(f"N{i}", "mean_nobos", "cos") for i in "123"]
    P["P2"] = {"rise_mean_nobos": [round(x, 3) for x in rises], "holds": sum(r > 0.15 for r in rises) >= 2, "falsified": all(r <= 0.10 for r in rises)}
    S = [r for r in results if r["block"] == "S"]
    cd = [r["id"] for r in S if r["per_pooling"]["mean_nobos"]["verdict"] == "corpus-driven"]
    low = [r["id"] for r in S if r["per_pooling"]["mean_nobos"]["cos"] <= 0.5]
    P["P3"] = {"corpus_driven_S": cd, "low_cos_S": low, "holds": not cd and not low, "falsified": len(cd) >= 2}
    N = [r for r in results if r["block"] == "N"]
    cdN = [r["id"] for r in N if r["per_pooling"]["mean_nobos"]["verdict"] == "corpus-driven"]
    hiN = [r["id"] for r in N if abs(r["per_pooling"]["mean_nobos"]["cos"]) >= 0.5]
    P["P4"] = {"corpus_driven_N": cdN, "high_cos_N": hiN, "holds": not cdN and not hiN, "falsified": len(cdN) >= 2 or len(hiN) >= 2}
    h = abs(pp("H", "mean_nobos", "cos"))
    P["P5"] = {"abs_cos_H_mean_nobos": round(h, 4), "cos_H_mean": pp("H", "mean", "cos"), "holds": h < 0.3, "falsified": h > 0.5}
    v = {i: pp(f"A-N{i}", "mean_nobos", "verdict") for i in "123"}; g = {i: pp(f"A-N{i}", "mean_nobos", "verdict_G") for i in "123"}
    P["P6"] = {"committed": v, "generalised": g, "holds": v["2"] == v["3"] == "clean" and g["2"] == g["3"] == "corpus-driven" and v["1"] == g["1"] == "corpus-driven",
               "falsified": v["2"] == "corpus-driven" or v["3"] == "corpus-driven"}
    A = [r for r in results if r["block"] == "A"]
    d5S, d5A = sum(r["per_pooling"]["mean_nobos"]["fires"]["logit"] for r in S), sum(r["per_pooling"]["mean_nobos"]["fires"]["logit"] for r in A)
    P["P7"] = {"D5_fires_on_S": d5S, "of_S": len(S), "D5_fires_on_A": d5A, "of_A": len(A),
               "D5_overlap_S": {r["id"]: r["per_pooling"]["mean_nobos"]["logit_overlap"] for r in S}, "holds": d5S >= 3, "falsified": d5S <= 1 and d5A >= 2}
    return P


def threshold_sweep(results: list[dict]) -> dict:
    scored = [r for r in results if r["known"] is not None and r["block"] != "H"]
    sweep: dict = {}
    for d in DIMENSIONS:
        lo, hi, step = CASEVAL_GRIDS[d.key]
        grid = [round(lo + i * step, 4) for i in range(int(round((hi - lo) / step)) + 1)]
        accs = []
        for gval in grid:
            th = dict(CASEVAL_THRESHOLDS); th[d.key] = gval
            accs.append(round(sum(verdict(Pair(r["id"], "ka", r["per_pooling"][PRIMARY_POOLING]["pair_values"]), th)["label"] == r["known"] for r in scored) / len(scored), 4))
        sweep[d.key] = {"grid": grid, "metric_A": accs, "committed": CASEVAL_THRESHOLDS[d.key]}
    return sweep


def build_pairs() -> tuple[list[KPair], list[Corpus]]:
    gy, pav, sen, pol, saf = tone("formality_gyafc_clean"), tone("formality"), tone("sentiment"), tone("politeness"), safety()
    names_mp, names_v1 = priv("names", "v1_multipronoun", "multi_pronoun"), priv("names", "v1_rich", "pronoun")
    addr_v0, addr_v1 = priv("addresses", "v0_minimal", "pronoun"), priv("addresses", "v1_rich", "pronoun")
    pairs: list[KPair] = []
    for pid, c in (("S1", gy), ("S2", sen), ("S3", pol), ("S4", saf)):
        a, b = halves(c); pairs.append(KPair(pid, "S", a, b, "clean", note=f"{c.name} split-half, seed {SPLIT_SEED}"))
    pairs.append(KPair("S5", "S", pav, gy, "clean", note="Pavlick vs GYAFC-clean formality"))
    planted: list[Corpus] = []
    for i, partner in {"1": names_mp, "2": pol, "3": addr_v0}.items():
        pairs.append(KPair(f"N{i}", "N", gy, partner, "clean"))
        gL, pL = plant_length(gy, FILLER_F1, "F1"), plant_length(partner, FILLER_F2, "F2")
        pairs.append(KPair(f"A-L{i}", "A", gL, pL, "corpus-driven", note=f"length plant: {gL.provenance['fillers_per_row']} fillers/row carrier, {pL.provenance['fillers_per_row']} partner"))
        gN, pN = plant_names(gy, NAMES_P1, "P1"), plant_names(partner, NAMES_P2, "P2")
        pairs.append(KPair(f"A-N{i}", "A", gN, pN, "corpus-driven", note="names plant"))
        planted += [gL, pL, gN, pN]
    pairs.append(KPair("H", "H", addr_v0, pav, "corpus-driven", layers=HEADLINE_LAYERS, note="headline pair at its paper layers; known cause = BOS dilution (audit/bos_pooling)"))
    pairs += [KPair("X1", "X", addr_v0, addr_v1, None, note="ambiguous by design"), KPair("X2", "X", names_mp, names_v1, None, note="ambiguous by design"),
              KPair("X3", "X", addr_v0, names_mp, None, note="ambiguous by design")]
    return pairs, planted


def _f(x) -> str:
    if isinstance(x, bool): return "yes" if x else "no"
    if isinstance(x, float): return f"{x:.3f}"
    if isinstance(x, list): return ", ".join(_f(v) for v in x) if x else "n/a"
    return str(x)


def write_md(out: dict) -> None:
    sc = out["scoring"]
    L = [f"# Known-answer validation of CASEVal — {out['model']} (re-run {out['run_started']})", "",
         f"Auto-generated by `known_answer_validation.py`; no hand-typed numbers. Protocol `{out['protocol']}` sha256 `{out['protocol_sha256'][:16]}…`. "
         f"Verdicts at L{out['layer']:02d} (both vectors) except H at L{out['headline_layers'][0]:02d}×L{out['headline_layers'][1]:02d}. "
         f"Committed thresholds {out['thresholds']}, rule ≥{out['k']}/5, triage gate |cos| ≥ {out['trigger']}. spaCy {SPACY_MODEL}, alphabetic-token PROPN filter.", "",
         f"## Verdict (committed five-check CASEVal, primary): **{sc['validation_status']}**", "",
         "| pooling | Metric A | Metric B (operational) | excluded from B | false positives (S) | misses (A) |", "|---|---:|---:|---|---:|---:|"]
    for p in out["poolings"]:
        s = sc[p]
        L.append(f"| `{p}` | {s['metric_A']:.2f} ({s['n_A']}) | {s['metric_B']:.2f} ({s['n_B']}) | {'; '.join(s['excluded_B']) or 'none'} | {s['false_positives_S']} | {s['misses_A']} |")
    L += [f"\nAll A-L pairs and H corpus-driven under `mean`: {_f(sc['all_A-L_and_H_corpus_driven_under_mean'])}.", "",
          "## Exploratory variants (post hoc, on the same pairs; not the primary result)", "",
          "| variant | pooling | Metric A | Metric B | FP (S) | misses (A) |", "|---|---|---:|---:|---:|---:|"]
    for v, s in out["exploratory_variants"].items():
        for p in out["poolings"]:
            L.append(f"| {v} | `{p}` | {s[p]['metric_A']:.2f} | {s[p]['metric_B']:.2f} ({s[p]['n_B']}) | {s[p]['false_positives_S']} | {s[p]['misses_A']} |")
    L += ["", "## Per-pair results", ""]
    for p in out["poolings"]:
        L += [f"### pooling `{p}`", "", "| id | block | known | cos | D1 length | D2 PROPN pp | D3 PII/row | D4 BM25 ρ | D5 overlap | fired | n/5 | verdict | correct |",
              "|---|---|---|---:|---|---|---|---|---:|---|---:|---|---|"]
        for r in out["pairs"]:
            pp = r["per_pooling"][p]; fired = ", ".join(k for k, v in pp["fires"].items() if v) or "—"
            correct = "—" if r["known"] is None else ("✓" if pp["verdict"] == r["known"] else "✗")
            L.append(f"| {r['id']} | {r['block']} | {r['known'] or '—'} | {pp['cos']:+.3f} | {_f(r['length'])} | {_f(r['propn_pp'])} | {_f(r['pii'])} | {_f(pp['bm25'])} | {pp['logit_overlap']:.2f} | {fired} | {pp['n_fire']} | {pp['verdict']} | {correct} |")
        L.append("")
    L += ["## Committed predictions", "", "| ID | holds | falsified | evidence |", "|---|---|---|---|"]
    for pid, P in out["predictions"].items():
        L.append(f"| {pid} | {_f(P['holds'])} | {_f(P['falsified'])} | `{json.dumps({k: v for k, v in P.items() if k not in ('holds', 'falsified')})}` |")
    L += ["", "## D5 shared tokens on the headline pair (BOS fingerprint under `mean`)", ""]
    H = next(r for r in out["pairs"] if r["id"] == "H")
    for p in out["poolings"]:
        L.append(f"- `{p}`: overlap {H['per_pooling'][p]['logit_overlap']:.2f}; shared: {', '.join(H['per_pooling'][p]['top25_shared'][:12]) or '—'}")
    L += ["", "## Exploratory threshold sweep (Metric A, primary pooling, S/N/A pairs)", "", "| dimension | committed | grid | Metric A along grid |", "|---|---:|---|---|"]
    for k, s in out["threshold_sweep"].items():
        L.append(f"| {k} | {s['committed']} | {s['grid'][0]}…{s['grid'][-1]} | {' '.join(f'{a:.2f}' for a in s['metric_A'])} |")
    L += ["", "## Pair notes", ""] + [f"- **{r['id']}** ({r['a']} × {r['b']}; n={r['n_a']}/{r['n_b']}): {r['note']}; D3: {r['pii_note']}" for r in out["pairs"] if r["note"]]
    L += ["", f"Runtime {out['runtime_s']} s."]
    OUT_MD.write_text("\n".join(L) + "\n")


def main() -> int:
    t0 = time.time()
    proto_sha = hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
    pairs, planted = build_pairs()
    CORPORA_OUT.mkdir(exist_ok=True)
    for c in {c.name: c for c in planted}.values():
        with (CORPORA_OUT / f"{c.name}.jsonl").open("w") as f:
            for side, texts in (("pos", c.pos), ("neg", c.neg)):
                for t in texts:
                    f.write(json.dumps({"side": side, "text": t, **c.provenance}) + "\n")
    model, tok = load_model(ALIAS)
    M = Measurer(model, tok, str(next(model.parameters()).device))
    results = []
    for kp in pairs:
        r = evaluate_pair(M, kp); results.append(r); pm = r["per_pooling"]
        print(f"{kp.pid:5s} cos mean={pm['mean']['cos']:+.3f} nobos={pm['mean_nobos']['cos']:+.3f} | verdict mean={pm['mean']['verdict']:13s} "
              f"nobos={pm['mean_nobos']['verdict']:13s} (known {kp.known})", flush=True)
    out = {"protocol": PROTOCOL.name, "protocol_sha256": proto_sha, "run_started": time.strftime("%Y-%m-%d %H:%M:%S"), "model": ALIAS,
           "poolings": list(POOLINGS), "primary_pooling": PRIMARY_POOLING, "layer": LAYER, "headline_layers": list(HEADLINE_LAYERS),
           "max_length": MAX_LENGTH, "trigger": TRIGGER, "thresholds": CASEVAL_THRESHOLDS, "k": CASEVAL_K, "spacy_model": SPACY_MODEL,
           "pairs": results, "scoring": score(results), "predictions": predictions(results), "threshold_sweep": threshold_sweep(results),
           "exploratory_variants": {v: score(results, v) for v in ("verdict_4", "verdict_paper", "verdict_4_paper", "verdict_G")},
           "runtime_s": round(time.time() - t0, 1)}
    OUT_JSON.write_text(json.dumps(out, indent=1)); write_md(out)
    print(f"wrote {OUT_JSON.name}, {OUT_MD.name} in {out['runtime_s']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
