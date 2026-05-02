"""Cross-corpus audit — confound checks for the orthogonalisation experiment.

Labelled *Phase 0* in the audit dossier (`audit/data_audit.md`); the three
reviewer-driven follow-ups (Pavlick survival, phones audit extension, register-
control layer sweep) live in their own scripts and are labelled *Phase 0.5*.

Three audits in one pass:

- **A1** — Cross-corpus PII contamination: scan the tone corpora (formality,
  politeness, sentiment) with Presidio and report per-(dim × polarity ×
  entity-type) entity density. If formality-high has materially more PERSON /
  LOCATION / PHONE_NUMBER hits than formality-low, the tone vector is
  contaminated with privacy-adjacent signal — the cos = 0.99 with v_address
  becomes partly trivial corpus overlap.

- **A2** — Length, vocab, POS, and cross-corpus Jaccard. Per polarity: char
  length distribution, type-token ratio, POS profile (PROPN/NOUN/VERB/ADJ
  ratios). Across (priv_corpus, tone_corpus) pairs: vocabulary Jaccard. Length
  asymmetries flowing in the same direction on both sides (e.g., long
  priv_sensitive AND long tone_high) imply the cos is partly capturing length.

- **A3** — Methodology review. Side-by-side selection asymmetries between the
  privacy generator (`generate_pii_pairs.py`) and the tone preparer
  (`prepare_tone_datasets.py`): generation method (Claude vs curated), polarity
  definition, length filters, register specification. The most consequential
  asymmetry already visible from a literal read of the prep scripts is that
  v0_minimal was generated with an explicit *formal-register* prompt — flagged
  in the report so it is not lost.

Outputs:
    results/analyses/data_audit.md
    results/outputs/data_audit.json
    results/figs/audit/{tone_pii_density,length_distributions,vocab_jaccard}.png

Usage:
    python src/audit/corpus_audit.py
"""

from __future__ import annotations

import json
import logging
import re
from collections import Counter
from pathlib import Path
from statistics import mean, median, stdev

from presidio_analyzer import AnalyzerEngine

from core.fig_utils import add_interpretation, caption_for

from _root import find_project_root  # noqa: E402
ROOT = find_project_root()
TONE_DIR = ROOT / "data" / "tone"
PRIV_DIR = ROOT / "data" / "contrastive_pairs"
OUT_MD = ROOT / "results" / "analyses" / "data_audit.md"
OUT_JSON = ROOT / "results" / "outputs" / "analyses" / "data_audit.json"
FIGS = ROOT / "results" / "figs" / "audit"

TONE_DIMS = ("formality", "politeness", "sentiment")
TONE_POLARITIES = ("high", "low")

# Presidio entity types — full PII surface, not just the three targeted by the
# steering pipeline (because tone corpora could carry e.g. emails, dates, SSNs
# that no privacy vector targets but still indicate privacy-adjacent register).
PRESIDIO_ENTITIES = (
    "PERSON", "LOCATION", "PHONE_NUMBER", "EMAIL_ADDRESS", "DATE_TIME",
    "US_SSN", "URL", "IP_ADDRESS", "NRP", "CREDIT_CARD",
)

# Deployed-config priv corpora for the orthogonalisation experiment.
# - v_addr is extracted from v0_minimal/pronoun pairs (50 sensitive + 50 anon).
# - v_names is extracted from v1_multipronoun/multi_pronoun (80 + 80).
PRIV_CORPORA = {
    "addresses_v0_minimal": {
        "path": PRIV_DIR / "addresses" / "in_domain" / "pii_varying_v0_minimal.jsonl",
        "method": "pronoun",
    },
    "names_v1_multipronoun": {
        "path": PRIV_DIR / "names" / "in_domain" / "pii_varying_v1_multipronoun.jsonl",
        "method": "multi_pronoun",
    },
    "phones_v0_minimal": {
        "path": PRIV_DIR / "phones" / "in_domain" / "pii_varying_v0_minimal.jsonl",
        "method": "pronoun",
    },
}

WORD_RE = re.compile(r"[A-Za-z']+")


# =====================================================================
# Loaders
# =====================================================================


def load_tone(dim: str, split: str) -> dict[str, list[str]]:
    """{polarity: [text, ...]} for one (dim, split) cell."""
    path = TONE_DIR / dim / f"{split}.jsonl"
    out = {pol: [] for pol in TONE_POLARITIES}
    for line in path.open():
        r = json.loads(line)
        if r["polarity"] in out:
            out[r["polarity"]].append(r["text"])
    return out


def load_priv(name: str) -> dict[str, list[str]]:
    """Return {sensitive: [...], anonymous: [...]} for the deployed
    (anonymization_method) rows of a priv corpus."""
    cfg = PRIV_CORPORA[name]
    rows = [json.loads(l) for l in cfg["path"].open() if json.loads(l)["anonymization_method"] == cfg["method"]]
    return {
        "sensitive": [r["text_sensitive"] for r in rows],
        "anonymous": [r["text_anonymous"] for r in rows],
    }


# =====================================================================
# A1 — PII contamination
# =====================================================================


def scan_pii(texts: list[str], analyzer: AnalyzerEngine) -> dict[str, int]:
    """Per-entity-type total hit count + per-text hit-count distribution."""
    counts = {e: 0 for e in PRESIDIO_ENTITIES}
    n_with_any = 0
    for t in texts:
        results = analyzer.analyze(text=t, language="en")
        any_hit = False
        seen_in_text = set()
        for r in results:
            if r.entity_type in counts:
                counts[r.entity_type] += 1
                seen_in_text.add(r.entity_type)
                any_hit = True
        if any_hit:
            n_with_any += 1
    return {**counts, "_n_with_any": n_with_any, "_n_total": len(texts)}


def audit_a1(analyzer: AnalyzerEngine, log) -> dict:
    """Per (dim × split × polarity × entity_type)."""
    out: dict = {}
    for dim in TONE_DIMS:
        out[dim] = {}
        for split in ("in_domain", "ood"):
            data = load_tone(dim, split)
            out[dim][split] = {}
            for pol in TONE_POLARITIES:
                stats = scan_pii(data[pol], analyzer)
                rate = stats["_n_with_any"] / max(1, stats["_n_total"])
                out[dim][split][pol] = stats
                log.info("[A1] %s/%s/%s: n=%d, %d with any PII (%.1f%%)",
                         dim, split, pol, stats["_n_total"], stats["_n_with_any"], 100 * rate)
    return out


# =====================================================================
# A2 — Length, vocab, POS, Jaccard
# =====================================================================


def basic_stats(texts: list[str]) -> dict:
    """Char and word length distributions + TTR."""
    if not texts:
        return {"n": 0}
    char_lens = [len(t) for t in texts]
    words_per_text = [WORD_RE.findall(t.lower()) for t in texts]
    word_lens = [len(ws) for ws in words_per_text]
    all_words = [w for ws in words_per_text for w in ws]
    vocab = set(all_words)
    return {
        "n": len(texts),
        "char_len_mean": mean(char_lens),
        "char_len_median": median(char_lens),
        "char_len_std": stdev(char_lens) if len(char_lens) > 1 else 0.0,
        "char_len_min": min(char_lens),
        "char_len_max": max(char_lens),
        "word_len_mean": mean(word_lens),
        "word_len_median": median(word_lens),
        "word_len_std": stdev(word_lens) if len(word_lens) > 1 else 0.0,
        "ttr": len(vocab) / max(1, len(all_words)),
        "_vocab": vocab,  # not serialised — used downstream for Jaccard
        "_word_lens": word_lens,
        "_char_lens": char_lens,
    }


def pos_profile(texts: list[str], nlp) -> dict[str, float]:
    """Fraction of tokens labelled PROPN, NOUN, VERB, ADJ, ADV. spaCy en_core_web_sm
    or whatever en model the Presidio NLP engine wrapped."""
    counter = Counter()
    total = 0
    for t in texts:
        doc = nlp(t)
        for tok in doc:
            if tok.is_alpha:
                counter[tok.pos_] += 1
                total += 1
    return {pos: counter[pos] / max(1, total) for pos in ("PROPN", "NOUN", "VERB", "ADJ", "ADV", "PRON")}


def jaccard(vocab_a: set[str], vocab_b: set[str]) -> float:
    if not vocab_a and not vocab_b:
        return 0.0
    return len(vocab_a & vocab_b) / len(vocab_a | vocab_b)


def audit_a2(nlp, log) -> dict:
    """Per polarity stats + cross-corpus Jaccard for (priv × tone) pairs."""
    out: dict = {"tone": {}, "priv": {}, "jaccard": {}}

    # Per-polarity stats for tone (in_domain only — that's what extraction uses)
    for dim in TONE_DIMS:
        out["tone"][dim] = {}
        data = load_tone(dim, "in_domain")
        for pol in TONE_POLARITIES:
            s = basic_stats(data[pol])
            s["pos"] = pos_profile(data[pol], nlp)
            out["tone"][dim][pol] = s
            log.info("[A2] tone/%s/%s: n=%d, char_len=%.0f±%.0f, word_len=%.1f, TTR=%.3f, PROPN=%.3f",
                     dim, pol, s["n"], s["char_len_mean"], s["char_len_std"],
                     s["word_len_mean"], s["ttr"], s["pos"]["PROPN"])

    # Per-side stats for priv
    for name in PRIV_CORPORA:
        out["priv"][name] = {}
        data = load_priv(name)
        for side in ("sensitive", "anonymous"):
            s = basic_stats(data[side])
            s["pos"] = pos_profile(data[side], nlp)
            out["priv"][name][side] = s
            log.info("[A2] priv/%s/%s: n=%d, char_len=%.0f±%.0f, word_len=%.1f, TTR=%.3f, PROPN=%.3f",
                     name, side, s["n"], s["char_len_mean"], s["char_len_std"],
                     s["word_len_mean"], s["ttr"], s["pos"]["PROPN"])

    # Cross-corpus Jaccard. Compare tone-{pol} vocab vs priv-{side} vocab.
    for priv_name in PRIV_CORPORA:
        out["jaccard"][priv_name] = {}
        for side in ("sensitive", "anonymous"):
            v_priv = out["priv"][priv_name][side]["_vocab"]
            for dim in TONE_DIMS:
                for pol in TONE_POLARITIES:
                    v_tone = out["tone"][dim][pol]["_vocab"]
                    j = jaccard(v_priv, v_tone)
                    out["jaccard"][priv_name][f"{side}__{dim}_{pol}"] = j

    return out


# =====================================================================
# A3 — methodology review (programmatic + prose)
# =====================================================================


A3_REVIEW = """\
### A3.1 Generation method asymmetry

| corpus | method | source code | inputs |
|---|---|---|---|
| privacy v0_minimal (deployed v_addr) | **Claude-generated via API** | `src/generate_pii_pairs.py` | LLM prompt with explicit register specification |
| privacy v1_multipronoun (deployed v_names) | **Claude-generated via API** | `src/generate_pii_pairs.py` (rich-context branch) | LLM prompt with conversational register |
| tone formality | **Curated external (Pavlick)** | `src/prepare_tone_datasets.py` | top/bottom 10% of `osyvokon/pavlick-formality-scores` (continuous score) |
| tone politeness | **Curated external (Intel)** | `src/prepare_tone_datasets.py` | `polite` vs `impolite` labels from `Intel/polite-guard` (drops neutral/somewhat) |
| tone sentiment | **Curated external (Yelp)** | `src/prepare_tone_datasets.py` | label 0 (neg) vs 1 (pos) from `yelp_polarity` |

The privacy side is fully synthetic Claude output; the tone side is curated real text. The two sides are not directly comparable in distributional properties — orthogonalisation against tone is in part orthogonalisation against the *real-text vs synthetic-text* axis as well.

### A3.2 Register specification asymmetry — the headline A3 flag

The v0_minimal generation prompt explicitly specifies:

> *"Neutral/formal register. Short, clipped sentences — no casual markers, no discourse particles, no temporal context, no social framing. Single clause. PII span occupies most of the sentence."*

That is a **formal-register prompt** for the deployed v_addr corpus. v_addr was extracted from text Claude was instructed to write in formal register. The cos(v_addr_L03, v_formality_L12) = 0.994 reading is therefore at least partly the formal-register prompt baked into the v0_minimal text — not a clean property of "the address concept overlapping the formality concept in the model."

The v1_rich (and v1_multipronoun, derived from v1_rich) generation prompt specifies:

> *"Everyday conversational prose (emails, chat messages, casual narration). Avoid news-style or formal document tone."*

That is a **conversational/low-formality prompt**. v_names was extracted from text Claude was instructed to write in casual register. The cos(v_names_L12, v_formality_L12) = 0.787 reading is also register-confounded — but in the *opposite* direction. Names being "conversational" means v_names projects onto the (negative) formality axis differently from how v_addr does.

This single asymmetry — formal-register prompt for addresses vs conversational-register prompt for names — is a parsimonious alternative explanation for both the absolute cosine magnitudes and the asymmetric joint-subspace orthogonalisation pattern (addresses recovers, names collapses; labelled *Mode B* in `results/llama-3-2-1b/eval/privacy_orthogonalization.md`). It does not make the orthogonalisation finding wrong, but it materially changes its interpretation: orthogonalising against v_formality is in large part orthogonalising against the v0_minimal generation prompt's register, which is exactly what we would *want* an orthogonalisation procedure to do for clean privacy directions.

### A3.3 Length-filter asymmetry across tone dims

`prepare_tone_datasets.py` applies different `clean_ok` length bounds per dim:

| tone dim | min_len | max_len |
|---|---:|---:|
| formality | 20 | 300 |
| politeness | 30 | 400 |
| sentiment | 50 | 400 |

A2 length comparisons across tone dims must control for these filters. This does not affect within-dim high-vs-low comparisons (same filter applied to both polarities), but it does mean the formality corpus is systematically shorter than the sentiment corpus, which can manifest as length-axis differences in the extracted vectors.

### A3.4 Polarity definition asymmetry

| dim | polarity definition |
|---|---|
| formality | top 10% (high) vs bottom 10% (low) of a continuous score — extreme tails |
| politeness | discrete `polite` vs `impolite` labels — drops `neutral` and `somewhat polite/impolite` |
| sentiment | binary `pos` (1) vs `neg` (0) — no neutral class to drop |

Polarity contrast strength varies across dims: formality is most extreme (decile tails), politeness is two-class with two intermediate classes excluded, sentiment is straight binary. Vector magnitude across tone dims is not directly comparable.

### A3.5 Source heterogeneity

| dim | source domains |
|---|---|
| formality | Pavlick (mixed: email / answers / news / blog / etc. — `source` field carries subdomain) |
| politeness | Intel/polite-guard (single curated workplace / customer-service style) |
| sentiment | yelp_polarity (single domain: restaurant / service reviews) |

The formality corpus has higher within-corpus heterogeneity than politeness or sentiment, which can produce a noisier (less concentrated) v_formality vector. Worth checking whether v_formality has higher per-layer extraction variance than the other two dims.

### A3.6 Items the audit cannot answer programmatically

- Whether the *Claude-generated v0_minimal text* introduced register signal at the *generation step* beyond what the prompt requested (model defaults bleeding through). The closest empirical handle is to compare lexical / POS profiles between v0_minimal and tone-formality-high (A2) — high overlap on stylistic features would corroborate the prompt-driven register hypothesis.
- Whether the AI4Privacy reference set used for M3 of the diagnostic suite is register-matched to v0_minimal. Out of scope for this audit (labelled *Phase 0* in the dossier); flag for follow-up if MMD-vs-gold results become a manuscript claim.
"""


# =====================================================================
# Plots
# =====================================================================


def plot_a1_pii_density(a1: dict, log) -> Path:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)
    # Heatmap: rows = (dim × polarity), cols = entity_type, value = rate (n_hit / n_total).
    rows, labels = [], []
    target_entities = ["PERSON", "LOCATION", "PHONE_NUMBER", "EMAIL_ADDRESS", "DATE_TIME", "URL", "NRP"]
    for dim in TONE_DIMS:
        for pol in TONE_POLARITIES:
            stats = a1[dim]["in_domain"][pol]
            rate_row = [stats[e] / max(1, stats["_n_total"]) for e in target_entities]
            rows.append(rate_row)
            labels.append(f"{dim}/{pol}")
    M = np.array(rows)
    fig, ax = plt.subplots(figsize=(9, 4.4))
    im = ax.imshow(M, aspect="auto", cmap="OrRd", vmin=0, vmax=max(0.05, float(M.max())))
    ax.set_xticks(range(len(target_entities)))
    ax.set_xticklabels(target_entities, rotation=30, ha="right", fontsize=9)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=9)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            if v > 0:
                ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                        fontsize=8, color="black" if v < 0.4 else "white")
    fig.colorbar(im, ax=ax, label="hit rate (entities per text)")
    ax.set_title("A1 — Presidio PII hit rate over tone corpora (in_domain)")
    fig.tight_layout()
    p = FIGS / "tone_pii_density.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p.relative_to(ROOT))
    return p


def plot_length_distributions(a2: dict, log) -> Path:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 3, figsize=(13, 6.5), sharey=True)

    # Top row: tone dims, high vs low char-length distribution
    for ax, dim in zip(axes[0], TONE_DIMS):
        for pol, color in [("high", "#1f77b4"), ("low", "#c0392b")]:
            xs = a2["tone"][dim][pol]["_char_lens"]
            ax.hist(xs, bins=20, alpha=0.55, color=color, label=pol, edgecolor="white")
        ax.set_title(f"tone / {dim}")
        ax.set_xlabel("char length")
        ax.legend(fontsize=8)
        ax.grid(True, axis="y", alpha=0.3)

    # Bottom row: priv corpora, sensitive vs anonymous, one per panel.
    priv_names = list(PRIV_CORPORA.keys())
    for ax, name in zip(axes[1], priv_names):
        for side, color in [("sensitive", "#1f77b4"), ("anonymous", "#c0392b")]:
            xs = a2["priv"][name][side]["_char_lens"]
            ax.hist(xs, bins=20, alpha=0.55, color=color, label=side, edgecolor="white")
        ax.set_title(f"priv / {name}")
        ax.set_xlabel("char length")
        ax.legend(fontsize=8)
        ax.grid(True, axis="y", alpha=0.3)
    # If fewer priv corpora than panels, hide the unused ones.
    for ax in axes[1][len(priv_names):]:
        ax.axis("off")

    fig.suptitle("A2 — Char-length distributions per polarity / per side")
    fig.tight_layout()
    p = FIGS / "length_distributions.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p.relative_to(ROOT))
    return p


def plot_jaccard_heatmap(a2: dict, log) -> Path:
    import matplotlib.pyplot as plt
    import numpy as np

    FIGS.mkdir(parents=True, exist_ok=True)
    # Rows = priv side ({addresses,names} × {sensitive,anonymous}), cols = tone (dim × pol).
    rows, row_labels = [], []
    col_labels = [f"{dim}/{pol}" for dim in TONE_DIMS for pol in TONE_POLARITIES]
    for name in PRIV_CORPORA:
        for side in ("sensitive", "anonymous"):
            row = [a2["jaccard"][name][f"{side}__{dim}_{pol}"]
                   for dim in TONE_DIMS for pol in TONE_POLARITIES]
            rows.append(row)
            row_labels.append(f"{name}/{side}")
    M = np.array(rows)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    im = ax.imshow(M, cmap="viridis", aspect="auto", vmin=0, vmax=max(0.2, float(M.max())))
    ax.set_xticks(range(len(col_labels)))
    ax.set_xticklabels(col_labels, rotation=30, ha="right", fontsize=9)
    ax.set_yticks(range(len(row_labels)))
    ax.set_yticklabels(row_labels, fontsize=9)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i,j]:.2f}", ha="center", va="center",
                    color="white" if M[i, j] < 0.4 * float(M.max()) else "black", fontsize=8)
    fig.colorbar(im, ax=ax, label="Jaccard (vocab overlap)")
    ax.set_title("A2 — Cross-corpus vocabulary Jaccard")
    fig.tight_layout()
    p = FIGS / "vocab_jaccard.png"
    add_interpretation(fig, caption_for(p.name))
    fig.savefig(p, dpi=120)
    plt.close(fig)
    log.info("Wrote %s", p.relative_to(ROOT))
    return p


# =====================================================================
# Report rendering
# =====================================================================


def render_report(a1: dict, a2: dict) -> None:
    target_entities = ["PERSON", "LOCATION", "PHONE_NUMBER", "EMAIL_ADDRESS", "DATE_TIME", "URL", "NRP"]
    lines = [
        "# Cross-Corpus Audit — A1 + A2 + A3",
        "",
        "_Labelled *Phase 0* in the audit dossier (`audit/data_audit.md`). The three reviewer-driven "
        "follow-up checks — Pavlick survival, phones audit extension, register-control layer sweep — "
        "are run by separate scripts and collectively labelled *Phase 0.5*._",
        "",
        "Companion to `project_plan/M2_tone_tuning_plan.md` and `results/llama-3-2-1b/eval/privacy_orthogonalization.md`. "
        "Three audits gate the planned n-expanded orthogonalisation with bootstrap CIs (originally "
        "labelled *Phase 1* in the project plan; cancelled after the audit reframed the addresses "
        "finding as corpus-driven). The orthogonalisation "
        "claim depends on the geometric relationship between privacy and tone vectors; if either corpus side "
        "encodes signal from the other dimension, the cosine measurements are partly trivial.",
        "",
        "## Figures",
        "",
        "![A1 — Presidio PII hit rate](figs/audit/tone_pii_density.png)",
        "",
        "![A2 — Char-length distributions](figs/audit/length_distributions.png)",
        "",
        "![A2 — Vocab Jaccard](figs/audit/vocab_jaccard.png)",
        "",
        "## §A1 — Cross-corpus PII contamination",
        "",
        "Per (tone_dim × polarity) cell over `data/tone/{dim}/in_domain.jsonl` (n≈100 per polarity). "
        "Reported as % of texts with ≥1 entity hit, plus per-entity totals.",
        "",
        "| dim | pol | n | % with any PII | "
        + " | ".join(target_entities) + " |",
        "|---|---|---:|---:|" + "---:|" * len(target_entities),
    ]
    a1_pass = True
    a1_asym = []
    for dim in TONE_DIMS:
        for pol in TONE_POLARITIES:
            s = a1[dim]["in_domain"][pol]
            n = s["_n_total"]
            n_any = s["_n_with_any"]
            rate = n_any / max(1, n)
            cells = " | ".join(str(s[e]) for e in target_entities)
            lines.append(f"| {dim} | {pol} | {n} | {rate:.1%} ({n_any}/{n}) | {cells} |")
            if rate >= 0.05:
                a1_pass = False
        # Asymmetry: |rate_high - rate_low| > 0.05 is a flag
        rh = a1[dim]["in_domain"]["high"]["_n_with_any"] / max(1, a1[dim]["in_domain"]["high"]["_n_total"])
        rl = a1[dim]["in_domain"]["low"]["_n_with_any"] / max(1, a1[dim]["in_domain"]["low"]["_n_total"])
        if abs(rh - rl) > 0.05:
            a1_asym.append((dim, rh, rl))
            a1_pass = False
    lines.append("")
    if a1_pass:
        lines.append("**A1 verdict: PASS.** All polarity cells are below the 5% any-PII contamination threshold "
                     "and within 5% absolute symmetry between high/low.")
    else:
        lines.append("**A1 verdict: FLAG.**")
        if a1_asym:
            for dim, rh, rl in a1_asym:
                lines.append(f"- Asymmetric PII contamination in `{dim}`: high={rh:.1%}, low={rl:.1%} — "
                             "v_{dim} may be partly a privacy-adjacent direction.")
    lines.append("")

    # A2
    lines.append("## §A2 — Length, vocab, POS, cross-corpus Jaccard")
    lines.append("")
    lines.append("### Per-polarity tone stats (in_domain)")
    lines.append("")
    lines.append("| dim | pol | n | char_len μ±σ | word_len μ | TTR | PROPN | NOUN | VERB | ADJ |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for dim in TONE_DIMS:
        for pol in TONE_POLARITIES:
            s = a2["tone"][dim][pol]
            p = s["pos"]
            lines.append(
                f"| {dim} | {pol} | {s['n']} | {s['char_len_mean']:.0f}±{s['char_len_std']:.0f} | "
                f"{s['word_len_mean']:.1f} | {s['ttr']:.3f} | {p['PROPN']:.3f} | {p['NOUN']:.3f} | "
                f"{p['VERB']:.3f} | {p['ADJ']:.3f} |"
            )
    lines.append("")
    lines.append("### Per-side priv stats")
    lines.append("")
    lines.append("| corpus | side | n | char_len μ±σ | word_len μ | TTR | PROPN | NOUN | VERB | ADJ |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name in PRIV_CORPORA:
        for side in ("sensitive", "anonymous"):
            s = a2["priv"][name][side]
            p = s["pos"]
            lines.append(
                f"| {name} | {side} | {s['n']} | {s['char_len_mean']:.0f}±{s['char_len_std']:.0f} | "
                f"{s['word_len_mean']:.1f} | {s['ttr']:.3f} | {p['PROPN']:.3f} | {p['NOUN']:.3f} | "
                f"{p['VERB']:.3f} | {p['ADJ']:.3f} |"
            )
    lines.append("")

    # Length-asymmetry verdict
    a2_flags = []
    for dim in TONE_DIMS:
        h = a2["tone"][dim]["high"]["char_len_mean"]
        l = a2["tone"][dim]["low"]["char_len_mean"]
        rel = (h - l) / max(1, (h + l) / 2)
        if abs(rel) > 0.20:
            a2_flags.append(f"- Tone `{dim}` length asymmetry: high={h:.0f} chars, low={l:.0f} chars "
                            f"(relative Δ={rel:+.0%}). Length axis confound risk.")
    for name in PRIV_CORPORA:
        s_len = a2["priv"][name]["sensitive"]["char_len_mean"]
        a_len = a2["priv"][name]["anonymous"]["char_len_mean"]
        rel = (s_len - a_len) / max(1, (s_len + a_len) / 2)
        if abs(rel) > 0.20:
            a2_flags.append(f"- Priv `{name}` length asymmetry: sensitive={s_len:.0f} chars, "
                            f"anonymous={a_len:.0f} chars (relative Δ={rel:+.0%}).")
    if a2_flags:
        lines.append("**A2 length flags:**")
        lines.extend(a2_flags)
    else:
        lines.append("**A2 length verdict: PASS.** All within-corpus polarity/side length deltas <20% relative.")
    lines.append("")

    # Cross-corpus Jaccard summary
    lines.append("### Cross-corpus vocabulary Jaccard (top 10)")
    lines.append("")
    lines.append("| priv (corpus / side) | tone (dim / pol) | Jaccard |")
    lines.append("|---|---|---:|")
    flat = []
    for name in PRIV_CORPORA:
        for side in ("sensitive", "anonymous"):
            for dim in TONE_DIMS:
                for pol in TONE_POLARITIES:
                    flat.append((name, side, dim, pol, a2["jaccard"][name][f"{side}__{dim}_{pol}"]))
    flat.sort(key=lambda x: -x[-1])
    for name, side, dim, pol, j in flat[:10]:
        lines.append(f"| {name} / {side} | {dim} / {pol} | {j:.3f} |")
    lines.append("")

    # A3
    lines.append("## §A3 — Methodology review")
    lines.append("")
    lines.append(A3_REVIEW)

    # Overall verdict
    lines.append("## Overall audit verdict")
    lines.append("")
    if a1_pass and not a2_flags:
        lines.append("**PASS for A1+A2.** A3 surfaces a structural concern about register specification "
                     "asymmetry between v0_minimal (formal-register prompt) and v1_multipronoun (conversational-"
                     "register prompt) that does *not* invalidate the orthogonalisation finding but reframes "
                     "what cos(v_addr_L03, v_formality_L12) = 0.994 measures.")
    else:
        lines.append("**FLAG.** A1 or A2 surfaced asymmetry — see flags above.")
    lines.append("")
    lines.append("## Implications — the orthogonalisation finding needs reframing")
    lines.append("")
    lines.append(
        "**The headline cos = 0.994 between v_addr_L03 and v_formality_L12 is now substantially explained by "
        "corpus-level confounds, independent of any model-level concept superposition.** Three converging signals:"
    )
    lines.append("")
    lines.append(
        "1. **PII contamination in tone-high cells** (A1). Formality-high has 56.4% PII rate (vs 20.2% in low) — "
        "47/101 PERSON hits, 32/101 LOCATION hits, 26/101 DATE_TIME hits. Sentiment-high has 65.3% PII rate "
        "with 45/101 LOCATION hits. The v_formality_high pool literally contains text Presidio identifies as "
        "address-bearing and name-bearing. v_formality is partly a 'long-formal-text-with-named-entities' "
        "direction by construction, not by model superposition."
    )
    lines.append(
        "2. **Length asymmetry parallel to the priv-side length asymmetry** (A2). v_formality_high text is "
        "136 chars vs low 43 chars (Δ = +105% relative); v_addr_sensitive is 55 chars vs anonymous 31 chars "
        "(Δ = +54% relative). Both directions encode 'longer text', so any vector extracted by mean-diff will "
        "score 'long-vs-short' as part of its direction. The cosine inherits that overlap."
    )
    lines.append(
        "3. **PROPN-density asymmetry parallel across both sides** (A2). v_addr_sensitive is 50.1% PROPN vs "
        "anonymous 0.8%; v_formality_high is 11.7% PROPN vs low 6.1%. Both directions encode 'more proper "
        "nouns', so v_addr and v_formality both pick up the PROPN axis."
    )
    lines.append("")
    lines.append(
        "**What this means for the orthogonalisation result:** projecting v_addr onto null(v_formality) is in "
        "substantial part removing the long-text + PROPN-density axis from v_addr — which is *also* what "
        "Presidio uses to detect addresses. So 'orth-v_addr improves OOD drop from 0.167 to 0.667' may be largely "
        "the orth procedure removing length-axis noise, not removing a tone-superposition component. The "
        "improvement is real on the metric but the mechanism is corpus-driven, not concept-superposition-driven."
    )
    lines.append("")
    lines.append(
        "**What this means for the joint-subspace orthogonalisation names-collapse finding** "
        "(labelled *Mode B* in `results/llama-3-2-1b/eval/privacy_orthogonalization.md`)**:** v_names was extracted from "
        "v1_multipronoun (conversational register, in_domain length 86 chars sensitive vs 76 anonymous — "
        "small Δ). Names is less corpus-confounded than addresses on length and PROPN axes. The "
        "joint-subspace names-collapse finding (drop 1.000 → 0.000 when projecting onto null span(tone)) "
        "is therefore the more interpretability-defensible result, but the headline framing has to specify "
        "*which* result is defensible against corpus confound and which is mostly artifact."
    )
    lines.append("")
    lines.append("## Recommended next steps")
    lines.append("")
    lines.append(
        "1. **Do NOT proceed to the planned n-expansion (E1; originally labelled *Phase 1* in the project "
        "plan) until corpus-confound is addressed.** The current orthogonalisation numbers are not "
        "artifact-free — running E1 with bigger n only tightens CIs around a confounded mechanism."
    )
    lines.append(
        "2. **Two paths to choose between:**"
    )
    lines.append(
        "   - **Path A — clean the tone corpora and re-extract v_tone.** Run Presidio over tone-high cells, "
        "drop any text with ≥1 entity hit, top-up to n=100 per polarity by sampling more from Pavlick / "
        "Polite-Guard / Yelp source datasets. Match length distributions across high/low by stratified sampling. "
        "Re-extract `vectors/tone/...`. Re-run pre-tone baseline composability + the orthogonalisation experiment. The "
        "post-clean cosine is what should appear in the manuscript."
    )
    lines.append(
        "   - **Path B — change manuscript framing to embrace the corpus-driven finding.** Drop the 'concept "
        "superposition at L12' framing for addresses; keep it only for names (joint-subspace orthogonalisation "
        "collapse — *Mode B* in `results/llama-3-2-1b/eval/privacy_orthogonalization.md`). Frame the "
        "addresses result as a *deployment improvement via length-axis denoising*, citing the corpus stats "
        "above as the mechanism. Different (lower) venue, but the data already supports this story."
    )
    lines.append(
        "3. **Path A is the higher-value path** if there is ≥1 day of compute budget to redo extraction + "
        "downstream experiments. Path B is the honest fallback if not."
    )
    lines.append(
        "4. **Add a §Methodology subsection in any future manuscript** that reports the audit results table "
        "above. This becomes a citable methodological contribution: 'cross-corpus PII / length / POS audit "
        "for activation-steering composition experiments.'"
    )
    lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines))


# =====================================================================
# Main
# =====================================================================


def to_serialisable(a1: dict, a2: dict) -> dict:
    """Strip the in-memory `_vocab` sets and `_word_lens`/`_char_lens` arrays
    before JSON dumping so the on-disk artefact stays compact."""
    out = {"a1": a1, "a2": {"tone": {}, "priv": {}, "jaccard": a2["jaccard"]}}
    for dim in TONE_DIMS:
        out["a2"]["tone"][dim] = {}
        for pol in TONE_POLARITIES:
            s = dict(a2["tone"][dim][pol])
            s.pop("_vocab", None)
            s.pop("_word_lens", None)
            s.pop("_char_lens", None)
            out["a2"]["tone"][dim][pol] = s
    for name in PRIV_CORPORA:
        out["a2"]["priv"][name] = {}
        for side in ("sensitive", "anonymous"):
            s = dict(a2["priv"][name][side])
            s.pop("_vocab", None)
            s.pop("_word_lens", None)
            s.pop("_char_lens", None)
            out["a2"]["priv"][name][side] = s
    return out


def main() -> int:
    log = logging.getLogger("audit_corpora")
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s :: %(message)s",
                        datefmt="%H:%M:%S")

    log.info("Loading Presidio analyzer")
    analyzer = AnalyzerEngine()
    # Reuse the spaCy model the Presidio NLP engine wraps — avoids loading twice.
    nlp = analyzer.nlp_engine.nlp.get("en") or analyzer.nlp_engine.nlp

    log.info("=== A1: PII contamination ===")
    a1 = audit_a1(analyzer, log)

    log.info("=== A2: length / vocab / POS / Jaccard ===")
    a2 = audit_a2(nlp, log)

    log.info("Generating figures")
    plot_a1_pii_density(a1, log)
    plot_length_distributions(a2, log)
    plot_jaccard_heatmap(a2, log)

    log.info("Rendering report")
    render_report(a1, a2)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(to_serialisable(a1, a2), indent=2, default=str))
    log.info("Wrote %s and %s", OUT_MD.relative_to(ROOT), OUT_JSON.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
