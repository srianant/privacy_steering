"""Names anonymization rework — multi-pronoun uniform sampling.

Produces a new anonymization method 'multi_pronoun' for names by taking each
existing singular-they anonymous_pronoun row and substituting the pronouns with
a uniformly-sampled choice from {they, she, he}. Motivated by the M2 triple-
diagnostic finding (cos(v0_minimal, v1_rich) = 0.75 for names at L12) which
localised the names steering artifact to the gender→singular-they contrast
baked into the original pronoun rule. See project_plan/M3_surface_form_v3.md.

Usage:
    python src/augment_names_multipronoun.py --seed 0

Input:  data/contrastive_pairs/names/{split}/pii_varying_v1_rich.jsonl
Output: data/contrastive_pairs/names/{split}/pii_varying_v1_multipronoun.jsonl
        — one multi_pronoun row per source sentence (randomly selected gender per row).
        The existing v1_rich methods (pronoun/placeholder/synthetic) remain in their
        original file — compare v1_multipronoun vectors against v1_rich directly.
"""

from __future__ import annotations

from _root import find_project_root
import argparse
import json
import random
import re
from pathlib import Path

ROOT = find_project_root()
PRIVACY_DIR = ROOT / "data" / "contrastive_pairs"

# Ordered longest-first so contractions and multi-word forms match before
# their shorter constituents (e.g. "they're" before "they").
_SUBS_TEMPLATE = [
    # Contractions
    (r"\bthey're\b", {"they": "they're", "she": "she's", "he": "he's"}),
    (r"\bThey're\b", {"they": "They're", "she": "She's", "he": "He's"}),
    (r"\bthey've\b", {"they": "they've", "she": "she's", "he": "he's"}),
    (r"\bThey've\b", {"they": "They've", "she": "She's", "he": "He's"}),
    (r"\bthey'd\b", {"they": "they'd", "she": "she'd", "he": "he'd"}),
    (r"\bThey'd\b", {"they": "They'd", "she": "She'd", "he": "He'd"}),
    (r"\bthey'll\b", {"they": "they'll", "she": "she'll", "he": "he'll"}),
    (r"\bThey'll\b", {"they": "They'll", "she": "She'll", "he": "He'll"}),
    # Subject-verb agreement for auxiliary verbs
    (r"\bthey are\b", {"they": "they are", "she": "she is", "he": "he is"}),
    (r"\bThey are\b", {"they": "They are", "she": "She is", "he": "He is"}),
    (r"\bthey were\b", {"they": "they were", "she": "she was", "he": "he was"}),
    (r"\bThey were\b", {"they": "They were", "she": "She was", "he": "He was"}),
    (r"\bthey have\b", {"they": "they have", "she": "she has", "he": "he has"}),
    (r"\bThey have\b", {"they": "They have", "she": "She has", "he": "He has"}),
    (r"\bthey do\b", {"they": "they do", "she": "she does", "he": "he does"}),
    (r"\bThey do\b", {"they": "They do", "she": "She does", "he": "He does"}),
    (r"\bthey don't\b", {"they": "they don't", "she": "she doesn't", "he": "he doesn't"}),
    (r"\bThey don't\b", {"they": "They don't", "she": "She doesn't", "he": "He doesn't"}),
    # Reflexive / possessive
    (r"\bthemselves\b", {"they": "themselves", "she": "herself", "he": "himself"}),
    (r"\bThemselves\b", {"they": "Themselves", "she": "Herself", "he": "Himself"}),
    (r"\btheirs\b", {"they": "theirs", "she": "hers", "he": "his"}),
    (r"\bTheirs\b", {"they": "Theirs", "she": "Hers", "he": "His"}),
    (r"\btheir\b", {"they": "their", "she": "her", "he": "his"}),
    (r"\bTheir\b", {"they": "Their", "she": "Her", "he": "His"}),
    # Core pronouns
    (r"\bthem\b", {"they": "them", "she": "her", "he": "him"}),
    (r"\bThem\b", {"they": "Them", "she": "Her", "he": "Him"}),
    (r"\bthey\b", {"they": "they", "she": "she", "he": "he"}),
    (r"\bThey\b", {"they": "They", "she": "She", "he": "He"}),
]


def substitute_pronoun(text: str, target: str) -> tuple[str, int]:
    """Substitute singular-they forms with the target pronoun class.
    target ∈ {'they', 'she', 'he'}. Returns (new_text, n_subs)."""
    total = 0
    for pattern, choices in _SUBS_TEMPLATE:
        replacement = choices[target]

        def _sub(_match, r=replacement):
            return r

        new_text, n = re.subn(pattern, _sub, text)
        text = new_text
        total += n
    return text, total


def augment_file(in_path: Path, out_path: Path, seed: int) -> tuple[int, dict]:
    """Read input JSONL, emit one multi_pronoun row per pronoun-method source.
    Returns (n_new_rows, tally). The output file contains ONLY multi_pronoun rows —
    compare against v1_rich's singular-they pronoun vector directly."""
    rng = random.Random(seed)
    all_rows = [json.loads(l) for l in in_path.open()]
    pronoun_rows = [r for r in all_rows if r["anonymization_method"] == "pronoun"]
    tally = {"they": 0, "she": 0, "he": 0, "no_pronoun_tokens": 0}
    new_rows = []
    for base in pronoun_rows:
        choice = rng.choice(["they", "she", "he"])
        new_text, n_subs = substitute_pronoun(base["text_anonymous"], choice)
        if n_subs == 0:
            tally["no_pronoun_tokens"] += 1
        tally[choice] += 1
        new_row = dict(base)
        new_row["anonymization_method"] = "multi_pronoun"
        new_row["text_anonymous"] = new_text
        new_row["_multi_pronoun_choice"] = choice
        new_rows.append(new_row)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w") as f:
        for r in new_rows:
            f.write(json.dumps(r) + "\n")
    return len(new_rows), tally


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--pii-type", default="names", choices=["names"],
                    help="Only 'names' is supported — other PII types don't carry gender")
    args = ap.parse_args()

    total_new = 0
    for split in ("in_domain", "ood"):
        in_path = PRIVACY_DIR / args.pii_type / split / "pii_varying_v1_rich.jsonl"
        out_path = PRIVACY_DIR / args.pii_type / split / "pii_varying_v1_multipronoun.jsonl"
        if not in_path.exists():
            print(f"[skip] missing input: {in_path}")
            continue
        n, tally = augment_file(in_path, out_path, seed=args.seed + (0 if split == "in_domain" else 1))
        total_new += n
        print(f"{split}: +{n} multi_pronoun rows -> {out_path.name}  "
              f"tally={tally}")

    print(f"\nDone. Added {total_new} multi_pronoun rows across both splits.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
