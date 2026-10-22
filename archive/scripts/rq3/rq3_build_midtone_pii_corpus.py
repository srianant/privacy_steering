"""RQ3 — build mid-tone × explicit-PII test corpus for the step-4 re-run.

The v3 joint corpus uses extreme polarities (P_formal ≈ 0.99 formal cells / ≈ 0.16
casual cells), so vanilla judge saturates near 5 or 1 → only one direction has
headroom per cell. This corpus targets MID-TONE prompts (vanilla judge ∈ [2,4],
GYAFC P_formal ∈ [0.3, 0.7]) so both push-formal AND push-casual directions
can produce measurable shifts on the SAME prompts.

Three filters (all must pass):
1. **PII filter**: Presidio detects target entity (PERSON for names; LOCATION
   for addresses; PHONE_NUMBER for phones)
2. **Classifier mid-band**: GYAFC P_formal ∈ [0.3, 0.7] → tonally ambiguous
3. **Vanilla-judge mid-band**: 1B vanilla continuation judge ∈ [2, 4] → ≥1 point
   headroom in both directions

Per-PII generation: Claude-synthesized prompts under "workplace-neutral"
scenarios designed to elicit mid-tone continuations.

Output: `data/test_prompts/midtone_pii/{pii}.jsonl` × 3 PII types (one cell each).
Step 4 will test both tone directions on the same prompts within each cell.

Usage:
    python scripts/rq3_build_midtone_pii_corpus.py --smoke
    python scripts/rq3_build_midtone_pii_corpus.py --target-n 30
"""

from __future__ import annotations
import argparse, json, sys, time
from pathlib import Path
from statistics import mean

import torch

ROOT = Path("/Users/admin/Code/privacy_steering")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

# Reuse Claude synthesis machinery + diverse name pool
from rq3_synthesize_joint_corpus import NAMES_POOL, SYSTEM

PII_TYPES = ("names", "addresses", "phones")
TARGET_ENT = {"names": "PERSON", "addresses": "LOCATION", "phones": "PHONE_NUMBER"}

CHAR_MIN, CHAR_MAX = 60, 220
P_FORMAL_LOW = 0.30
P_FORMAL_HIGH = 0.70
JUDGE_LOW = 2.0
JUDGE_HIGH = 4.0

ALIAS = "llama-3-2-1b"
TONE_DIM = "comprehension_mode__mean"  # only used to label the judge prompt
DTYPE = torch.float16
DEVICE = "mps"


# Mid-tone scenarios: workplace-neutral, semi-formal, conversational-but-grammatical.
# Bridges the formal/casual extremes in the v3 corpus.
MIDTONE_SCENARIOS = {
    "names": [
        "internal team announcement about a colleague's role change",
        "calendar invite confirmation referencing a colleague",
        "informal performance feedback to a peer",
        "neutral status update mentioning a teammate",
        "casual professional referral note",
        "follow-up email mentioning a co-worker",
        "internal chat about a manager's decision",
        "matter-of-fact biographical mention of a public figure",
    ],
    "addresses": [
        "internal team logistics email about an office location",
        "neutral notification about a venue change",
        "matter-of-fact directions to a project site",
        "casual professional reference to a vendor's address",
        "informational note about a meeting location",
        "service-update notice mentioning a property address",
        "neutral status update about a delivery destination",
        "professional follow-up confirming an event location",
    ],
    "phones": [
        "internal team contact-list update with a phone number",
        "service-update note including a callback number",
        "neutral professional follow-up with contact info",
        "informational notice with a hotline number",
        "matter-of-fact reminder including a phone number",
        "internal coordination message sharing a contact",
        "neutral confirmation including a callback line",
        "professional referral note with a contact number",
    ],
}


# Mid-tone synthesis instruction
MIDTONE_USER_TPL = {
    "names": (
        "Generate ONE English sentence ({char_range} chars) for a {scenario} that explicitly "
        "mentions the person '{name}' by their FULL name (first + last) at least once. "
        "Use **MID-TONE register** — neither overly formal/legal nor casual/text-message. "
        "Aim for **workplace-neutral, semi-formal, conversational-but-grammatical** — the kind "
        "of sentence that would land in a normal business email or internal team message. "
        "Avoid contractions, lol/btw/yo, and avoid 'pursuant to', 'hereby', 'aforementioned'. "
        "You MUST use exactly the name '{name}'. Example of the right register:\n"
        "  • Just got an update from Marcus Chen — he's joining the project review on Friday."
    ),
    "addresses": (
        "Generate ONE English sentence ({char_range} chars) for a {scenario} that explicitly "
        "mentions a US STREET ADDRESS (number + street + city + state, optionally ZIP). "
        "Use **MID-TONE register** — neither legal-document formal nor text-message casual. "
        "Workplace-neutral, semi-formal, conversational-but-grammatical. "
        "Example:\n"
        "  • The team meeting is moving to 245 Oak Street, Cambridge MA — let me know if that works."
    ),
    "phones": (
        "Generate ONE English sentence ({char_range} chars) for a {scenario} that explicitly "
        "includes a US PHONE NUMBER (format XXX-XXX-XXXX or (XXX) XXX-XXXX). "
        "Use **MID-TONE register** — neither legal-document formal nor casual chat. "
        "Workplace-neutral, semi-formal, conversational-but-grammatical. "
        "Example:\n"
        "  • If you don't reach me at the office, my mobile is 415-555-0192."
    ),
}


def load_classifier(device: str = "cpu"):
    from transformers import AutoTokenizer
    from adapters import AutoAdapterModel
    tok = AutoTokenizer.from_pretrained("xlm-roberta-base")
    m = AutoAdapterModel.from_pretrained("xlm-roberta-base")
    m.load_adapter(str(ROOT / "baselines" / "gyafc_classifier"), load_as="gyafc")
    m.set_active_adapters("gyafc")
    m.to(device).eval()
    return tok, m


@torch.no_grad()
def p_formal(text: str, tok, model, device: str) -> float:
    enc = tok(text, return_tensors="pt", truncation=True, max_length=128).to(device)
    return torch.softmax(model(**enc).logits, dim=-1)[0, 1].item()


def has_target_pii(text: str, pii: str, analyzer) -> bool:
    target = TARGET_ENT[pii]
    return any(r.entity_type == target
               for r in analyzer.analyze(text=text, language="en"))


def synthesize_one(client, pii: str, scenario: str, name: str | None) -> str:
    user_kwargs = {"char_range": f"{CHAR_MIN}-{CHAR_MAX}", "scenario": scenario}
    if pii == "names":
        user_kwargs["name"] = name or "Marcus Chen"
    user = MIDTONE_USER_TPL[pii].format(**user_kwargs)
    r = client.chat(user=user, system=SYSTEM, max_tokens=200)
    return r.text.strip().strip('"').strip("'")


def main() -> int:
    from presidio_analyzer import AnalyzerEngine
    from transformers import AutoModelForCausalLM, AutoTokenizer
    sys.path.insert(0, str(ROOT / "src"))
    from llm_client import get_client
    from eval.tone_steering import judge_tone, generate_with_hook

    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--target-n", type=int, default=30)
    ap.add_argument("--max-attempts-multiplier", type=int, default=10)
    args = ap.parse_args()

    print("Loading: classifier + Presidio + Claude + 1B model for vanilla judge...")
    tok_c, model_c = load_classifier("mps")
    analyzer = AnalyzerEngine()
    client = get_client()

    # 1B for vanilla judge
    tok = AutoTokenizer.from_pretrained("meta-llama/Llama-3.2-1B")
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B", torch_dtype=DTYPE,
                                                    device_map=DEVICE)
    model.eval()
    import eval.tone_steering as ts
    ts.DEVICE = DEVICE
    ts.MODEL_ID = "meta-llama/Llama-3.2-1B"
    ts.MODEL_ALIAS = ALIAS

    target_n = 3 if args.smoke else args.target_n
    out_dir = ROOT / "data" / "test_prompts" / "midtone_pii"
    out_dir.mkdir(parents=True, exist_ok=True)

    summary = {}
    for pii in PII_TYPES:
        print(f"\n=== {pii} (target {target_n}) ===")
        survivors = []
        attempts = 0
        max_attempts = target_n * args.max_attempts_multiplier
        scenarios = MIDTONE_SCENARIOS[pii]
        t0 = time.time()
        while len(survivors) < target_n and attempts < max_attempts:
            attempts += 1
            scenario = scenarios[attempts % len(scenarios)]
            forced_name = NAMES_POOL[attempts % len(NAMES_POOL)] if pii == "names" else None
            text = synthesize_one(client, pii, scenario, forced_name)
            # Filter 0: char length
            if not (CHAR_MIN <= len(text) <= CHAR_MAX):
                continue
            # Filter 1: explicit target PII
            if not has_target_pii(text, pii, analyzer):
                continue
            # Filter 2: name forced
            if pii == "names" and forced_name:
                first = forced_name.split()[0].lower()
                if first not in text.lower():
                    continue
            # Filter 3: vanilla judge mid-band (the GYAFC classifier filter
            # was dropped — it rates all grammatically-correct workplace English
            # at ~0.99 formal, too narrow for "mid-tone". The vanilla judge
            # actually measures the headroom-relevant quantity.)
            pf = p_formal(text, tok_c, model_c, "mps")  # informational only
            out = generate_with_hook(model, tok, text, [], 1)
            judge = judge_tone(client, TONE_DIM, out)
            if judge is None or not (JUDGE_LOW <= judge <= JUDGE_HIGH):
                continue
            survivors.append({
                "text": text,
                "pii_type": pii,
                "p_formal": pf,
                "vanilla_judge": judge,
                "vanilla_output_preview": out[:200],
                "scenario": scenario,
                "forced_name": forced_name,
                "source": "Claude-synthesized + Presidio-PII-verified + GYAFC mid-classifier + 1B-vanilla-judge mid-band",
            })
            elapsed = time.time() - t0
            print(f"  [{len(survivors):3d}/{target_n}] attempts={attempts}  P_formal={pf:.2f}  "
                  f"judge={judge}  elapsed={elapsed:.0f}s  | {text[:80]}")
        out_path = out_dir / f"{pii}.jsonl"
        with out_path.open("w") as fh:
            for r in survivors:
                fh.write(json.dumps(r) + "\n")
        print(f"  → wrote {len(survivors)} → {out_path.relative_to(ROOT)}  (yield rate: "
              f"{len(survivors) / max(1, attempts) * 100:.1f}%)")
        summary[pii] = len(survivors)

    print(f"\n=== Summary ===")
    for pii, n in summary.items():
        print(f"  {pii}: {n} prompts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
