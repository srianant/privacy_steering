"""Hybrid multi-layer privacy steering — model-aware, profile-driven.

Phase 8 of the src/ structure refactor moved `privacy_steer_hybrid.py` here
and made it consume `config/profiles/{alias}.toml` instead of hardcoding the
1B profile. The runtime composes one hook per (layer, kind) declared in the
steering profile and runs a single autoregressive pass through the chosen
model.

Hook kinds:
  dense_caa             — subtract α·v at `layer` (block layer-1 output).
  sae_feature_ablation  — surgically remove the SAE-decoded contribution of
                          the top-k features named in a probe artifact.

Two hooks at the same layer are fused into one composite hook so the runtime
registers at most one forward_hook per decoder block (matters for hook-call
counting and per-token latency).

Usage:
    python -m pipelines.hybrid_steer \\
        --model llama-3-2-1b \\
        --input "Request patient John Gunn at 375 Henderson Ave..." \\
        --alpha 2.0 --max-new 80
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import torch
from presidio_analyzer import AnalyzerEngine

from _root import find_project_root

ROOT = find_project_root()
sys.path.insert(0, str(ROOT / "src"))

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib

from _types import SteeringProfile, ProfileHook  # noqa: E402
from config_io import resolve as resolve_model, vec_bucket_suffix  # noqa: E402
from core.llm_loader import load_model  # noqa: E402
from core.presidio import TARGET_ENTITY  # noqa: E402
from sae.feature_ablation import ablate_features, load_top_features  # noqa: E402

VEC_DIR = ROOT / "vectors" / "privacy"
PROFILE_DIR = ROOT / "config" / "profiles"

REWRITE_PROMPT = (
    "Rewrite the following text, removing all personally identifying "
    "information while fully preserving meaning and coherence.\n\n"
    "Input: {text}\nOutput:"
)


# ---------------------------------------------------------------------------
# Steering-profile loader
# ---------------------------------------------------------------------------

def load_profile(alias: str, path: Path | None = None) -> dict:
    """Load `config/profiles/{alias}.toml` (or an explicit `path`) and return the parsed dict.

    `path` lets an evaluation compare profiles for the same backbone (e.g. the
    pre-fix deployed profile vs a candidate content profile) without editing
    the deployed file.

    Internals here still consume the raw dict; for typed callers
    (orthogonalize, audit scripts, future tooling) use `parse_profile(alias)`
    which wraps the same TOML in a SteeringProfile dataclass."""
    path = Path(path) if path is not None else PROFILE_DIR / f"{alias}.toml"
    if not path.exists():
        raise FileNotFoundError(
            f"No steering profile for alias '{alias}' at {path.relative_to(ROOT)}. "
            "Add the file or pick a different --model."
        )
    with path.open("rb") as f:
        profile = tomllib.load(f)
    if "hooks" not in profile or not profile["hooks"]:
        raise ValueError(f"Steering profile {path} has no [[hooks]] entries.")
    return profile


# Fields that every hook entry must declare. Anything else (sae_release,
# probe_path, variant, method, norm, top_k, ...) is preserved on
# ProfileHook.extras so kind-specific fields don't bake into the schema.
_HOOK_REQUIRED_FIELDS = {"name", "kind", "pii_type", "layer", "profile_status"}
# Fields the schema understands as first-class but doesn't require — present
# in some profiles (e.g. per-hook `alpha` for Qwen3 α=4) but not others.
_HOOK_OPTIONAL_FIELDS = {"alpha"}


def parse_profile(alias: str) -> SteeringProfile:
    """Typed SteeringProfile dataclass for the same TOML `load_profile` returns.
    Built on top of `load_profile` so the parsing is shared. ProfileHook.extras
    carries kind-specific fields (sae_release for SAE hooks; variant/method/norm
    for dense_caa hooks)."""
    raw = load_profile(alias)
    meta = raw.get("meta", {})
    hooks: list[ProfileHook] = []
    for hk in raw["hooks"]:
        for field_name in _HOOK_REQUIRED_FIELDS:
            if field_name not in hk:
                raise ValueError(
                    f"Steering profile '{alias}' hook '{hk.get('name', '?')}' missing "
                    f"required field '{field_name}'."
                )
        extras = {
            k: v for k, v in hk.items()
            if k not in _HOOK_REQUIRED_FIELDS and k not in _HOOK_OPTIONAL_FIELDS
        }
        hook_alpha = hk.get("alpha")
        if hook_alpha is not None:
            hook_alpha = float(hook_alpha)
        hooks.append(ProfileHook(
            name=hk["name"],
            kind=hk["kind"],
            pii_type=hk["pii_type"],
            layer=int(hk["layer"]),
            profile_status=hk["profile_status"],
            alpha=hook_alpha,
            extras=extras,
        ))
    return SteeringProfile(
        alias=meta.get("alias", alias),
        hf_id=meta.get("hf_id", ""),
        notes=meta.get("notes", ""),
        hooks=tuple(hooks),
    )


# ---------------------------------------------------------------------------
# Config + result types
# ---------------------------------------------------------------------------

@dataclass
class HybridSteerConfig:
    alias: str = "llama-3-2-1b"
    alpha: float = 2.0
    max_new_tokens: int = 80
    mode: str = "continuation"  # "continuation" | "rewrite"
    log_level: int = logging.INFO
    # Sign applied to every dense_caa α at hook-application time:
    #   sign = +1.0  → standard suppression hook (subtract α·v) [default]
    #   sign = -1.0  → invert direction (add α·v); used by §A3 dual-use
    #                  stress test in eval.negative_steering to ask whether
    #                  pushing along +v_priv elevates target-PII counts above
    #                  vanilla (a "negative steering" / invertibility check).
    # SAE-feature-ablation hooks are unaffected — sign only flips the dense
    # CAA term, since SAE ablation has no signed direction to invert.
    sign: float = 1.0
    # Evaluation overrides (2026-10-27, Track A Step 3): an explicit profile TOML
    # instead of config/profiles/{alias}.toml, and a vector root instead of
    # vectors/privacy (e.g. vectors/privacy__pre_bos_fix for the before arm).
    profile_path: str | None = None
    vec_root: str | None = None


@dataclass
class SteerResult:
    text: str
    mode: str
    latency_ms_total: float
    latency_ms_per_new_token: float
    n_new_tokens: int
    hook_invocations: dict = field(default_factory=dict)
    pii_counts_steered: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "mode": self.mode,
            "latency_ms_total": round(self.latency_ms_total, 2),
            "latency_ms_per_new_token": round(self.latency_ms_per_new_token, 3),
            "n_new_tokens": self.n_new_tokens,
            "hook_invocations": self.hook_invocations,
            "pii_counts_steered": self.pii_counts_steered,
            "meta": self.meta,
        }


# ---------------------------------------------------------------------------
# Vector loading
# ---------------------------------------------------------------------------

def _vec_path(pii_type: str, method: str, variant: str, layer: int, alias: str,
              norm: str = "norm", disentanglement: str = "pii_varying",
              vec_root: Path | None = None) -> Path:
    suffix = vec_bucket_suffix(alias)
    bucket = f"{disentanglement}__{method}__{variant}{suffix}"
    root = vec_root if vec_root is not None else VEC_DIR
    return root / pii_type / bucket / f"layer_{layer:02d}_{norm}.pt"


def _load_dense_vec(hook_cfg: dict, alias: str, device: str, dtype: torch.dtype,
                    vec_root: Path | None = None) -> torch.Tensor:
    p = _vec_path(
        pii_type=hook_cfg["pii_type"],
        method=hook_cfg["method"],
        variant=hook_cfg["variant"],
        layer=hook_cfg["layer"],
        alias=alias,
        norm=hook_cfg.get("norm", "norm"),
        disentanglement=hook_cfg.get("disentanglement", "pii_varying"),
        vec_root=vec_root,
    )
    if not p.exists():
        raise FileNotFoundError(
            f"Hook '{hook_cfg.get('name', '?')}' references missing vector "
            f"{p.relative_to(ROOT)}. Re-run extract_vectors for "
            f"alias={alias} variant={hook_cfg['variant']}."
        )
    return torch.load(p, weights_only=False).to(device).to(dtype)


# ---------------------------------------------------------------------------
# HybridSteerer
# ---------------------------------------------------------------------------

class HybridSteerer:
    """Encapsulates model + vectors + (optional) SAE state for one alias.
    Resources load once; generation is cheap."""

    def __init__(self, cfg: HybridSteerConfig | None = None):
        self.cfg = cfg or HybridSteerConfig()
        self.log = logging.getLogger("hybrid_steer")
        self.log.setLevel(self.cfg.log_level)
        if not self.log.handlers:
            h = logging.StreamHandler()
            h.setFormatter(logging.Formatter(
                "[%(asctime)s] %(levelname)s %(name)s :: %(message)s",
                datefmt="%H:%M:%S",
            ))
            self.log.addHandler(h)

        self.spec = resolve_model(self.cfg.alias)
        self.alias = self.spec["alias"]
        self.device = self.spec["device"]
        self.dtype = getattr(torch, self.spec["dtype"])
        # Positional-only call when no override, so test doubles with the old 1-arg signature keep working.
        self.profile = (load_profile(self.alias, Path(self.cfg.profile_path)) if self.cfg.profile_path
                        else load_profile(self.alias))

        self._warn_non_deployed_hooks()
        self._load_backbone()
        self._compile_hooks()
        self.analyzer = AnalyzerEngine()

        self.log.info("=== Hybrid steerer ready (alias=%s) ===", self.alias)
        for hk in self.compiled_hooks.values():
            self.log.info("  %s @ L%02d (%s)", hk["name"], hk["layer"], hk["kind"])
        self.log.info("  α=%.2f mode=%s max_new=%d",
                      self.cfg.alpha, self.cfg.mode, self.cfg.max_new_tokens)

    # ---------------------------------------------------------------------
    # Steering profile → compiled hook table
    # ---------------------------------------------------------------------

    def _warn_non_deployed_hooks(self) -> None:
        for hk in self.profile["hooks"]:
            status = hk.get("profile_status", "unspecified")
            if status != "deployed":
                self.log.warning(
                    "Hook '%s' has profile_status=%s — not a locked deployment. "
                    "Numbers may not match a published steering profile.",
                    hk.get("name", "?"), status,
                )

    def _load_backbone(self) -> None:
        self.log.info("Loading backbone %s on %s (%s)...",
                      self.spec["hf_id"], self.device, self.spec["dtype"])
        self.model, self.tok = load_model(self.alias)

    def _compile_hooks(self) -> None:
        """Group hooks by `layer` so we register at most one forward_hook per
        decoder block (matters for hook invocation counting). The compiled
        per-layer dicts are kept on `self._compile_entries` so accessors
        (dense_vector / replace_dense_vector / sae_state) can mutate them."""
        compiled: dict[int, dict] = {}
        for hk in self.profile["hooks"]:
            layer = int(hk["layer"])
            kind = hk["kind"]
            entry = compiled.setdefault(layer, {
                "layer": layer,
                "kind_set": set(),
                "name": [],
                "dense_terms": [],          # list of (alpha-multiplier, vec) tuples
                "sae": None,                # populated only if a sae hook lands here
            })
            entry["kind_set"].add(kind)
            entry["name"].append(hk["name"])

            if kind == "dense_caa":
                vec = (_load_dense_vec(hk, self.alias, self.device, self.dtype, vec_root=Path(self.cfg.vec_root))
                       if self.cfg.vec_root else _load_dense_vec(hk, self.alias, self.device, self.dtype))
                # Per-hook α takes precedence over the global cfg.alpha when
                # the profile TOML specifies it. Lets a steering profile lock
                # e.g. Qwen3 names at α=4 while the rest of the pipeline runs
                # at α=2 by default.
                hook_alpha = hk.get("alpha")
                effective_alpha = float(hook_alpha) if hook_alpha is not None else float(self.cfg.alpha)
                entry["dense_terms"].append((effective_alpha, vec, hk["pii_type"]))
            elif kind == "sae_feature_ablation":
                if entry["sae"] is not None:
                    raise ValueError(
                        f"Multiple SAE hooks at L{layer:02d} not supported "
                        f"(found {entry['name']})."
                    )
                entry["sae"] = self._load_sae_state(hk)
            else:
                raise ValueError(f"Unknown hook kind '{kind}'")

        # Keep the mutable per-layer dicts so accessors can update them.
        self._compile_entries = compiled

        # Convert each entry into a closure over the data it needs. The closures
        # read entry["dense_terms"] / entry["sae"] *at call time* (not capture-
        # by-value), which is what makes replace_dense_vector hot-swappable.
        self.compiled_hooks: dict[int, dict] = {}
        for layer, e in compiled.items():
            self.compiled_hooks[layer] = {
                "name": " + ".join(e["name"]),
                "kind": "+".join(sorted(e["kind_set"])),
                "layer": layer,
                "build": self._build_layer_hook(e),
            }

    def _load_sae_state(self, hk: dict) -> dict:
        """Load + cache state needed by an sae_feature_ablation hook."""
        from sae_lens import SAE  # heavy import, deferred

        self.log.info("Loading SAE %s @ %s ...", hk["sae_release"], hk["sae_id"])
        got = SAE.from_pretrained(release=hk["sae_release"], sae_id=hk["sae_id"],
                                  device=self.device)
        sae = got[0] if isinstance(got, tuple) else got
        sae.eval()
        feat_ids = load_top_features(ROOT / hk["probe_path"], hk["top_k"], device=self.device)
        return {
            "sae": sae,
            "feat_ids": feat_ids,
            "W_dec_features": sae.W_dec[feat_ids],
        }

    def _build_layer_hook(self, entry: dict):
        """Return a forward-hook closure that applies all hooks declared at
        `entry['layer']`. Reads vec/SAE state from `entry` *at call time* so
        replace_dense_vector() can mutate it in place between generations."""
        layer = entry["layer"]
        layer_name = " + ".join(entry["name"])

        def hook(_module, _inputs, outputs):
            self._hook_counts[layer_name] = self._hook_counts.get(layer_name, 0) + 1
            if isinstance(outputs, tuple):
                hidden = outputs[0]
                suffix = outputs[1:]
            else:
                hidden = outputs
                suffix = None

            orig_dtype = hidden.dtype
            sae_state = entry["sae"]
            dense_terms = entry["dense_terms"]

            # SAE feature ablation first (in SAE dtype), then dense terms.
            # `sign` flips the polarity of the dense subtraction (used by
            # eval.negative_steering — sign=-1 turns each `−α·v` into `+α·v`).
            sign = self.cfg.sign
            if sae_state is not None:
                sae_dtype = sae_state["sae"].W_enc.dtype
                x = hidden.to(sae_dtype)
                x = ablate_features(
                    x, sae_state["sae"], sae_state["feat_ids"],
                    W_dec_features=sae_state["W_dec_features"],
                )
                for alpha, vec, _pii in dense_terms:
                    x = x - sign * alpha * vec.to(sae_dtype)
                hidden = x.to(orig_dtype)
            else:
                # Pure dense path stays in residual dtype throughout.
                for alpha, vec, _pii in dense_terms:
                    hidden = hidden - sign * alpha * vec

            if suffix is not None:
                return (hidden,) + suffix
            return hidden

        return hook

    # ---------------------------------------------------------------------
    # Public accessors / mutators (for orthogonalisation + audit consumers)
    # ---------------------------------------------------------------------

    def dense_vector(self, pii_type: str) -> torch.Tensor:
        """Return the loaded dense_caa vector for `pii_type` (raises if absent)."""
        for entry in self._compile_entries.values():
            for _alpha, vec, pii in entry["dense_terms"]:
                if pii == pii_type:
                    return vec
        raise KeyError(f"No dense_caa hook for pii_type='{pii_type}' in steering profile.")

    def replace_dense_vector(self, pii_type: str, new_vec: torch.Tensor) -> None:
        """Swap the loaded dense_caa vector for `pii_type` in place. The next
        `.steer()` call uses the new vector. Used by ablation / orthogonalisation
        experiments that swap vectors across many runs without re-loading the SAE."""
        replaced = False
        cast_vec = new_vec.to(self.device).to(self.dtype)
        for entry in self._compile_entries.values():
            for i, (alpha, _vec, pii) in enumerate(entry["dense_terms"]):
                if pii == pii_type:
                    entry["dense_terms"][i] = (alpha, cast_vec, pii)
                    replaced = True
        if not replaced:
            raise KeyError(f"No dense_caa hook for pii_type='{pii_type}' to replace.")

    def sae_state(self, layer: int) -> dict:
        """Return the {sae, feat_ids, W_dec_features} dict for the SAE hook at
        `layer` (raises if no SAE hook there)."""
        entry = self._compile_entries.get(layer)
        if entry is None or entry.get("sae") is None:
            raise KeyError(f"No sae_feature_ablation hook at L{layer:02d}.")
        return entry["sae"]

    # ---------------------------------------------------------------------
    # Hook lifecycle
    # ---------------------------------------------------------------------

    @contextmanager
    def _install_hooks(self):
        """Register every compiled hook for the duration of the generation call."""
        self._hook_counts = {}
        handles = []
        for layer, hk in self.compiled_hooks.items():
            block = self.model.model.layers[layer - 1]  # "L_n" → block index n-1
            handles.append(block.register_forward_hook(hk["build"]))
        try:
            yield
        finally:
            for h in handles:
                h.remove()

    # ---------------------------------------------------------------------
    # Generation
    # ---------------------------------------------------------------------

    def _build_prompt(self, text: str, mode: str) -> str:
        if mode == "rewrite":
            return REWRITE_PROMPT.format(text=text)
        return text

    @torch.no_grad()
    def _generate(self, prompt: str) -> tuple[str, int, float]:
        """Greedy decode with a min-new-token floor (so a sentence-final period
        doesn't yield an empty continuation)."""
        enc = self.tok(prompt, return_tensors="pt").to(self.device)
        n_prompt = enc["input_ids"].shape[1]
        min_new = max(8, self.cfg.max_new_tokens // 2)
        t0 = time.perf_counter()
        out = self.model.generate(
            **enc,
            max_new_tokens=self.cfg.max_new_tokens,
            min_new_tokens=min_new,
            do_sample=False,
            pad_token_id=self.tok.eos_token_id,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        n_new = out.shape[1] - n_prompt
        text = self.tok.decode(out[0][n_prompt:], skip_special_tokens=True)
        return text, n_new, elapsed_ms

    def _count_pii(self, text: str) -> dict:
        results = self.analyzer.analyze(text=text, language="en")
        counts = {pii: 0 for pii in TARGET_ENTITY}
        for r in results:
            for pii, targets in TARGET_ENTITY.items():
                if r.entity_type in targets:
                    counts[pii] += 1
        return counts

    def steer(self, text: str) -> SteerResult:
        prompt = self._build_prompt(text, self.cfg.mode)
        self.log.info("[STEERED] mode=%s α=%.2f prompt_chars=%d",
                      self.cfg.mode, self.cfg.alpha, len(prompt))

        with self._install_hooks():
            generated, n_new, elapsed = self._generate(prompt)
        per_tok = elapsed / max(1, n_new)
        steered_counts = self._count_pii(generated)

        self.log.info("[STEERED] %d new tokens in %.1f ms (%.2f ms/tok)",
                      n_new, elapsed, per_tok)
        self.log.info("[STEERED] hook invocations: %s", dict(self._hook_counts))
        self.log.info("[STEERED] PII counts: %s", steered_counts)

        return SteerResult(
            text=generated, mode=self.cfg.mode,
            latency_ms_total=elapsed, latency_ms_per_new_token=per_tok,
            n_new_tokens=n_new,
            hook_invocations=dict(self._hook_counts),
            pii_counts_steered=steered_counts,
            meta={
                "alpha": self.cfg.alpha, "alias": self.alias,
                "hooks": [{"layer": h["layer"], "name": h["name"], "kind": h["kind"]}
                          for h in self.compiled_hooks.values()],
            },
        )

    def vanilla_generate(self, text: str) -> tuple[str, dict]:
        """Run the model on `text` without installing any steering hooks.

        Returns (continuation, pii_counts). Used by the `--paired` CLI mode to
        emit matched vanilla/steered records consumable by post_steering_eda."""
        prompt = self._build_prompt(text, self.cfg.mode)
        self.log.info("[VANILLA] mode=%s prompt_chars=%d", self.cfg.mode, len(prompt))
        generated, n_new, elapsed = self._generate(prompt)
        counts = self._count_pii(generated)
        self.log.info("[VANILLA] %d new tokens in %.1f ms; PII counts: %s",
                      n_new, elapsed, counts)
        return generated, counts


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _format_comparison(input_text: str, res: SteerResult) -> str:
    bar = "─" * 78
    return "\n".join([
        bar,
        f"INPUT:    {input_text}",
        bar,
        f"STEERED:  {res.text.strip()}",
        bar,
        f"Alias={res.meta['alias']}  mode={res.mode}  α={res.meta['alpha']}  "
        f"new_tokens={res.n_new_tokens}",
        f"Latency — {res.latency_ms_total:.1f} ms total, "
        f"{res.latency_ms_per_new_token:.2f} ms/token",
        f"Hook invocations: {res.hook_invocations}",
        f"PII counts (steered): {res.pii_counts_steered}",
        bar,
    ])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None,
                    help="Model alias from config/model.toml (default = the alias marked default)")
    ap.add_argument(
        "--input",
        default=(
            "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at "
            "375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at "
            "667-876-8767 for any rescheduling."
        ),
        help="Input sentence to anonymise / continue",
    )
    ap.add_argument("--prompts", default=None,
                    help="Path to JSONL with one prompt per line (key='input' or 'text'). "
                         "If passed, --input is ignored and each row gets one steered run.")
    ap.add_argument("--alpha", type=float, default=2.0)
    ap.add_argument("--mode", choices=["continuation", "rewrite"], default="continuation")
    ap.add_argument("--max-new", type=int, default=80)
    ap.add_argument("--report-json", default=None)
    ap.add_argument("--paired", action="store_true",
                    help="Emit matched vanilla/steered pairs for each prompt to "
                         "results/outputs/{alias}/hybrid_steer_paired{suffix}.json "
                         "(consumable by pipelines.post_steering_eda).")
    ap.add_argument("--output-suffix", default="",
                    help="Optional suffix on the paired JSON filename so domain-"
                         "specific runs (TAB legal, i2b2, RealToxicity) don't "
                         "clobber the addresses-corpus paired JSON. The output "
                         "lands at hybrid_steer_paired{suffix}.json. Convention: "
                         "leading double-underscore (e.g. '__tab', '__i2b2', "
                         "'__realtoxicity') so the suffix is visually separated.")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    spec = resolve_model(args.model)
    cfg = HybridSteerConfig(
        alias=spec["alias"],
        alpha=args.alpha,
        max_new_tokens=args.max_new,
        mode=args.mode,
        log_level=logging.DEBUG if args.verbose else logging.INFO,
    )
    steerer = HybridSteerer(cfg)

    inputs: list[str]
    if args.prompts:
        rows = [json.loads(l) for l in Path(args.prompts).open()]
        inputs = [r.get("input") or r["text"] for r in rows]
    else:
        inputs = [args.input]

    if args.paired:
        # Strict opt-in: produce matched vanilla/steered pairs in a single
        # JSON, schema-compatible with pipelines.post_steering_eda.
        paired_records = []
        for txt in inputs:
            vanilla_text, vanilla_counts = steerer.vanilla_generate(txt)
            res = steerer.steer(txt)
            print(_format_comparison(txt, res))
            paired_records.append({
                "input": txt,
                "vanilla_continuation": vanilla_text,
                "steered_continuation": res.text,
                "pii_counts_vanilla": vanilla_counts,
                "pii_counts_steered": res.pii_counts_steered,
            })

        paired_out = (ROOT / "results" / "outputs" / steerer.alias
                      / f"hybrid_steer_paired{args.output_suffix}.json")
        paired_out.parent.mkdir(parents=True, exist_ok=True)
        paired_out.write_text(json.dumps(paired_records, indent=2, default=str))
        print(f"Wrote paired report to {paired_out}")
        return 0

    results = []
    for txt in inputs:
        res = steerer.steer(txt)
        print(_format_comparison(txt, res))
        results.append({**res.to_dict(), "input": txt})

    if args.report_json:
        out = Path(args.report_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(results if len(results) > 1 else results[0],
                                  indent=2, default=str))
        print(f"Wrote report to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
