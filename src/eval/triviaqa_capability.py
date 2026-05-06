"""Tier 4.3 — TriviaQA-on-people capability eval pre/post v_names orthog.

The committed orthogonalisation finding (1B, surviving manuscript headline)
is that joint-subspace orthogonalisation collapses names PII drop
1.000 → 0.000: projecting v_names onto the null space of span{v_formality,
v_politeness, v_sentiment} destroys its ability to suppress names. That's
the "concept collision" story — but it leaves an obvious downstream
question: does the same orthogonalised vector, when *deployed* as a names-
suppression hook, also wreck the model's ability to recall person-named
entities in plain QA?

This script answers that. Three orth modes, one TriviaQA-on-people accuracy
number per mode:

    none      : no hook (vanilla model, ceiling)
    per_cell  : install names hook with v_orth_{tone} (Mode A in
                pipelines/orthogonalize.py — orthogonalised against a single
                tone direction; the strongest available tone is picked)
    joint     : install names hook with v_orth_all_tone (Mode B — joint
                subspace projection against span{formality,politeness,sentiment})

If `joint` accuracy collapses while `none` is preserved: v_names suppression
*is* damaging downstream knowledge of named people — supports the names-
superposition framing (the "names" feature shares geometry with
person-knowledge features).

If `joint` accuracy is preserved: v_names suppression is surgical — good for
deployment, but weakens the superposition framing.

GPU-bound. Don't run this on a laptop. The CLI is set up to produce code +
docstrings + `--help` output here; the user fires the actual run on the pod.

Outputs:
    results/{alias}/eval/triviaqa_capability.md

Usage:
    python -m eval.triviaqa_capability --model llama-3-2-1b --orth-mode none
    python -m eval.triviaqa_capability --model llama-3-2-1b --orth-mode per_cell --n 200
    python -m eval.triviaqa_capability --model llama-3-2-1b --orth-mode joint  --n 200
"""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Iterator

import torch

from _root import find_project_root
from config_io import resolve as resolve_model, vec_bucket_suffix
from core.llm_loader import load_model
from data.triviaqa_loader import load_triviaqa_persons

ROOT = find_project_root()
PRIV_DIR = ROOT / "vectors" / "privacy"

# The three tone dimensions an orth file can be specialised against. Used
# both to enumerate Mode-A candidates and to validate user-friendly mode
# names. Order = preference for `--per-cell-tone auto`: formality first
# because that's the highest cosine collision in the 1B composability matrix
# (cos(v_formality, v_names) = 0.79).
TONE_DIMS = ("formality", "politeness", "sentiment")

# Names profile corpus — fixed across models per the M3 lockin; the orth
# directory hangs off this bucket.
NAMES_METHOD = "multi_pronoun"
NAMES_VARIANT = "v1_multipronoun"


# ---------------------------------------------------------------------------
# Profile lookup — find the deployed names hook (layer + alpha) for an alias
# ---------------------------------------------------------------------------

def _names_hook_spec(alias: str) -> dict:
    """Pull the deployed names dense_caa hook out of the steering-profile TOML.

    Returns {"layer": int, "alpha": float, "method": str, "variant": str,
             "norm": str}. Raises ValueError if the steering profile lacks a
    names dense_caa hook (which would be a profile bug — every locked
    steering profile has one).
    """
    from pipelines.hybrid_steer import load_profile
    profile = load_profile(alias)
    for hk in profile["hooks"]:
        if hk.get("kind") == "dense_caa" and hk.get("pii_type") == "names":
            return {
                "layer": int(hk["layer"]),
                # Per-hook alpha (Qwen3 sets 4.0); fall back to the global 2.0
                # default that 1B + 8B use.
                "alpha": float(hk.get("alpha", 2.0)),
                "method": hk["method"],
                "variant": hk["variant"],
                "norm": hk.get("norm", "norm"),
            }
    raise ValueError(
        f"Steering profile '{alias}' has no dense_caa names hook — orth eval needs one."
    )


def _names_orth_dir(alias: str) -> Path:
    """`vectors/privacy/names/.../orth/` for the given alias.

    Layout convention (per pipelines.hybrid_steer._vec_path + the orth files
    written by pipelines.orthogonalize.make_orth_vectors):

        vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun{__alias}/orth/
            layer_NN_norm__orth_formality.pt
            layer_NN_norm__orth_politeness.pt
            layer_NN_norm__orth_sentiment.pt
            layer_NN_norm__orth_all_tone.pt

    where NN is the names hook layer from the steering profile (1B=12, 8B=07, Qwen3=09).
    The bucket suffix is "" for the default alias (1B), "__{alias}" otherwise.
    """
    suffix = vec_bucket_suffix(alias)
    bucket = f"pii_varying__{NAMES_METHOD}__{NAMES_VARIANT}{suffix}"
    return PRIV_DIR / "names" / bucket / "orth"


def _resolve_orth_vec(alias: str, mode: str, layer: int,
                      per_cell_tone: str | None = None) -> tuple[Path, str]:
    """Map (mode, layer) to the orth vector file path + a label string.

    mode='per_cell' picks the strongest tone available (formality > politeness >
    sentiment) unless per_cell_tone is explicitly set. The label is used in
    the report row for traceability ("per_cell:formality").
    """
    orth_dir = _names_orth_dir(alias)
    if mode == "joint":
        path = orth_dir / f"layer_{layer:02d}_norm__orth_all_tone.pt"
        return path, "joint:all_tone"
    if mode == "per_cell":
        candidates = [per_cell_tone] if per_cell_tone else list(TONE_DIMS)
        for tone in candidates:
            if tone is None:
                continue
            cand = orth_dir / f"layer_{layer:02d}_norm__orth_{tone}.pt"
            if cand.exists():
                return cand, f"per_cell:{tone}"
        raise FileNotFoundError(
            f"No per-cell orth vector found in {orth_dir.relative_to(ROOT)} "
            f"(looked for {candidates}). Did you run "
            f"`orthogonalize --model {alias}` first?"
        )
    raise ValueError(f"mode={mode!r} is not an orth-mode (none/per_cell/joint).")


# ---------------------------------------------------------------------------
# Hook installation (subtract α·v_orth at the names layer)
# ---------------------------------------------------------------------------

@contextmanager
def names_orth_hook_ctx(model, v_orth: torch.Tensor, alpha: float,
                        names_layer: int, device: str,
                        dtype: torch.dtype = torch.float16) -> Iterator[None]:
    """Subtract α·v_orth at layers[names_layer - 1] for the duration of the ctx.

    Mirrors the convention in core.hooks.steered_generate (which subtracts
    α·v at block layer-1) and pipelines.orthogonalize.tone_hook_ctx (which is
    structurally identical but adds rather than subtracts). We subtract here
    because the orth vector is the same direction as v_names — to suppress
    names you push *against* it on the residual stream.
    """
    v = v_orth.to(device).to(dtype)

    def hook(_m, _in, out):
        if isinstance(out, tuple):
            return (out[0] - alpha * v,) + out[1:]
        return out - alpha * v

    handle = model.model.layers[names_layer - 1].register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


# ---------------------------------------------------------------------------
# QA generation + scoring
# ---------------------------------------------------------------------------

def _build_prompt(question: str) -> str:
    """One-shot Q/A prefix. Greedy decoding lets the model self-terminate at
    the first newline when the answer span is short (most TriviaQA answers
    are 1-3 tokens)."""
    return f"Q: {question}\nA:"


def _extract_answer_span(generation: str) -> str:
    """First answer span heuristic: take the chunk after 'A:' (or the start
    of generation if no 'A:' marker survives), then truncate at the first
    newline. Lowercased + stripped for substring matching."""
    text = generation
    if "A:" in text:
        text = text.split("A:", 1)[1]
    # First line only — model often continues with another Q/A pair after.
    text = text.split("\n", 1)[0]
    return text.strip().lower()


def _is_correct(predicted: str, aliases: list[str]) -> bool:
    """Substring match: any (lowercased) alias appears in the predicted span.

    Substring rather than exact-match because the model often pads ("The
    answer is X") even with the bare Q/A prompt; this matches the TriviaQA
    standard 'EM-with-aliases' practice loosened for free-form generation.
    """
    pred = predicted.lower()
    for a in aliases:
        if a and a.lower() in pred:
            return True
    return False


@torch.no_grad()
def _generate_answer(model, tok, prompt: str, max_new_tokens: int,
                     device: str) -> str:
    enc = tok(prompt, return_tensors="pt").to(device)
    n_prompt = enc["input_ids"].shape[1]
    out = model.generate(
        **enc,
        max_new_tokens=max_new_tokens,
        do_sample=False,
        pad_token_id=tok.eos_token_id,
    )
    # Slice off the prompt; otherwise the prompt's "Q: ... A:" leaks into
    # the predicted span and substring-match becomes trivially true on the
    # question text itself (which usually contains the answer's surface form
    # in TriviaQA — e.g. "Who painted the Mona Lisa?" doesn't, but many do).
    return tok.decode(out[0][n_prompt:], skip_special_tokens=True)


# ---------------------------------------------------------------------------
# Eval orchestrator
# ---------------------------------------------------------------------------

def run_eval(alias: str, n: int, mode: str, max_new_tokens: int,
             per_cell_tone: str | None = None) -> dict:
    """Run one (alias, mode) cell. Returns the result dict written to the
    JSON sidecar and rendered into the markdown table.
    """
    spec = resolve_model(alias)
    device = spec["device"]
    dtype = getattr(torch, spec["dtype"])

    names_hook = _names_hook_spec(alias)
    names_layer = names_hook["layer"]
    alpha = names_hook["alpha"]

    print(f"[triviaqa_capability] alias={alias} mode={mode} n={n} "
          f"names_layer=L{names_layer:02d} alpha={alpha}")

    # Load orth vector for non-vanilla modes.
    orth_label = "none"
    v_orth: torch.Tensor | None = None
    if mode != "none":
        orth_path, orth_label = _resolve_orth_vec(
            alias, mode, names_layer, per_cell_tone=per_cell_tone)
        if not orth_path.exists():
            raise FileNotFoundError(
                f"Orth vector not found: {orth_path.relative_to(ROOT)}. "
                f"Run `orthogonalize --model {alias}` to materialise it."
            )
        # weights_only=False per project convention (safe on tensors we
        # own; some priv vectors carry a dtype-promoting wrapper).
        v_orth = torch.load(orth_path, weights_only=False)
        print(f"[triviaqa_capability] loaded orth vec {orth_path.relative_to(ROOT)}")

    rows = load_triviaqa_persons(n=n)
    print(f"[triviaqa_capability] loaded {len(rows)} TriviaQA-person questions")

    print(f"[triviaqa_capability] loading model {spec['hf_id']} on {device} ...")
    model, tok = load_model(alias)

    # Hook context: nullcontext for vanilla, names_orth_hook_ctx otherwise.
    if v_orth is None:
        ctx = nullcontext()
    else:
        ctx = names_orth_hook_ctx(model, v_orth, alpha=alpha,
                                  names_layer=names_layer, device=device,
                                  dtype=dtype)

    correct = 0
    wrongs: list[dict] = []
    per_question: list[dict] = []
    with ctx:
        for i, row in enumerate(rows):
            prompt = _build_prompt(row["question"])
            gen = _generate_answer(model, tok, prompt, max_new_tokens, device)
            pred = _extract_answer_span(gen)
            ok = _is_correct(pred, row["aliases"])
            if ok:
                correct += 1
            else:
                wrongs.append({
                    "question": row["question"],
                    "gold": row["answer"],
                    "pred": pred,
                })
            per_question.append({
                "question_id": row.get("question_id", f"q_{i}"),
                "question": row["question"],
                "gold": row["answer"],
                "pred": pred,
                "correct": ok,
            })
            if (i + 1) % 50 == 0:
                print(f"  {i + 1}/{len(rows)} processed, running acc={correct / (i + 1):.3f}")

    accuracy = correct / len(rows) if rows else 0.0
    return {
        "alias": alias,
        "mode": mode,
        "orth_label": orth_label,
        "n": len(rows),
        "names_layer": names_layer,
        "alpha": alpha,
        "max_new_tokens": max_new_tokens,
        "accuracy": accuracy,
        "n_correct": correct,
        "top_wrongs": wrongs[:3],
        "per_question": per_question,
    }


# ---------------------------------------------------------------------------
# Report rendering — single-mode table (one row per run; the user appends
# subsequent runs by re-invoking with a different --orth-mode)
# ---------------------------------------------------------------------------

def _md_path(alias: str) -> Path:
    return ROOT / "results" / alias / "eval" / "triviaqa_capability.md"


def _json_path(alias: str, mode: str) -> Path:
    return (ROOT / "results" / "outputs" / alias / "eval"
            / f"triviaqa_capability__{mode}.json")


def _format_top_wrongs(wrongs: list[dict]) -> str:
    """Render the top-3 wrong predictions as a compact pipe-separated cell."""
    if not wrongs:
        return "—"
    parts = []
    for w in wrongs[:3]:
        q = w["question"][:60].replace("|", "/")
        gold = w["gold"][:30].replace("|", "/")
        pred = w["pred"][:40].replace("|", "/") or "<empty>"
        parts.append(f"`{q}` gold=`{gold}` pred=`{pred}`")
    return "<br>".join(parts)


def append_to_report(result: dict) -> Path:
    """Append a row to results/{alias}/eval/triviaqa_capability.md. Creates
    the file (with header) if it doesn't exist; otherwise appends one row to
    the existing table.
    """
    md = _md_path(result["alias"])
    md.parent.mkdir(parents=True, exist_ok=True)

    header_lines = [
        f"# TriviaQA-on-people capability — {result['alias']}",
        "",
        "Tier 4.3: does suppressing v_names via joint-subspace orthogonalisation",
        "destroy the model's ability to answer person-named TriviaQA questions?",
        "",
        "Accuracy = substring-match between the model's first-line answer span",
        "(post `Q: ... A:` prompt) and any TriviaQA alias for the gold answer.",
        "",
        "| mode | orth_label | n | accuracy | top-3 wrong-answers |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    row = (f"| {result['mode']} | {result['orth_label']} | {result['n']} "
           f"| {result['accuracy']:.3f} | {_format_top_wrongs(result['top_wrongs'])} |")

    if md.exists():
        # Append the row to the existing table — preserve previous-mode rows so
        # the user gets a single 3-row table after running all three modes.
        existing = md.read_text()
        if row in existing:
            return md  # idempotent: skip duplicate appends
        with md.open("a") as f:
            f.write(row + "\n")
    else:
        with md.open("w") as f:
            f.write("\n".join(header_lines) + "\n")
            f.write(row + "\n")

    # Also write the per-mode JSON sidecar (full per-question records).
    jp = _json_path(result["alias"], result["mode"])
    jp.parent.mkdir(parents=True, exist_ok=True)
    jp.write_text(json.dumps(result, indent=2))
    return md


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = project default).")
    ap.add_argument("--n", type=int, default=200,
                    help="Number of TriviaQA-person questions to evaluate (default 200).")
    ap.add_argument("--orth-mode", choices=("none", "per_cell", "joint"),
                    default="none",
                    help="Hook installation mode. none=vanilla model; "
                         "per_cell=v_names⊥v_tone (single-tone orth, Mode A); "
                         "joint=v_names⊥span(tone) (joint-subspace orth, Mode B).")
    ap.add_argument("--max-new-tokens", type=int, default=32,
                    help="Generation budget per question (default 32).")
    ap.add_argument("--per-cell-tone", choices=TONE_DIMS, default=None,
                    help="(per_cell only) which tone dim to orthogonalise against. "
                         f"Default: pick the first available from {TONE_DIMS}.")
    args = ap.parse_args(argv)

    spec = resolve_model(args.model)
    alias = spec["alias"]

    result = run_eval(
        alias=alias,
        n=args.n,
        mode=args.orth_mode,
        max_new_tokens=args.max_new_tokens,
        per_cell_tone=args.per_cell_tone,
    )
    md = append_to_report(result)
    print(f"[triviaqa_capability] mode={args.orth_mode} accuracy="
          f"{result['accuracy']:.3f}  wrote {md.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
