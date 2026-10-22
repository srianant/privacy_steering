"""RQ3 step 2 — geometric audit on v_tone_clean.

Compares cos(v_tone, v_priv) across three tone-corpus generations on each model:
- v1 = `formality` (Pavlick) — historic baseline
- v2 = `formality_gyafc` (B7.1, GYAFC classifier on raw C4+RTP, no PII filter)
- v3 = `formality_gyafc_clean` (RQ3 step 1, GYAFC classifier on PII-filtered C4+RTP)

Layer pairing: tone at 75% depth (L_tone = ¾ × n_layers, the project-locked tone layer
matching tone_alpha_sweep.py); privacy (addresses) at the per-profile deployed layer.

Output: results/analysis/rq3_geometric_audit_v3.md
"""

import sys, json, torch
from pathlib import Path
sys.path.insert(0, "/Users/admin/Code/privacy_steering/src")
from config_io import resolve as resolve_model
from pipelines.hybrid_steer import parse_profile

ROOT = Path("/Users/admin/Code/privacy_steering")
VEC = ROOT / "vectors"

def vec_suffix(alias: str, default: str = "llama-3-2-1b") -> str:
    return "" if alias == default else f"__{alias}"

def load_priv(alias: str, pii: str, layer: int, method: str, variant: str,
              norm: str = "norm") -> torch.Tensor:
    bucket = f"pii_varying__{method}__{variant}{vec_suffix(alias)}"
    return torch.load(VEC / "privacy" / pii / bucket / f"layer_{layer:02d}_{norm}.pt",
                      map_location="cpu", weights_only=True)

def load_tone(alias: str, dim: str, layer: int, norm: str = "norm") -> torch.Tensor:
    name = f"{dim}{vec_suffix(alias)}"
    p = VEC / "tone" / name / f"layer_{layer:02d}_{norm}.pt"
    if not p.exists():
        return None
    return torch.load(p, map_location="cpu", weights_only=True)

def cos(a, b) -> float:
    return float(torch.nn.functional.cosine_similarity(a.unsqueeze(0), b.unsqueeze(0)))

# Per-model setup. addresses layer comes from deployed profile (config/profiles/{alias}.toml);
# 3B has no profile yet so use L04 (~14% depth = the cross-model addresses band).
SPECS = [
    ("llama-3-2-1b",  16),
    ("llama-3-1-8b",  32),
    ("qwen-3-8b",     36),
    ("llama-3-2-3b",  28),
]

def addresses_layer(alias: str, n_layers: int) -> tuple[int, str, str]:
    if alias == "llama-3-2-3b":
        return 4, "v0_minimal", "pronoun"  # presumptive — 3B layer sweep still running
    p = parse_profile(alias)
    for h in p.hooks:
        if h.kind == "dense_caa" and h.pii_type == "addresses":
            return h.layer, h.extras["variant"], h.extras["method"]
    raise ValueError(f"No addresses hook for {alias}")

print("=" * 90)
print("RQ3 Step 2 — Geometric audit: cos(v_tone, v_priv_addresses) across 3 tone-corpus generations")
print("=" * 90)
rows = []
for alias, n_layers in SPECS:
    L_tone = (3 * n_layers) // 4
    L_addr, variant, method = addresses_layer(alias, n_layers)
    print(f"\n--- {alias} (L_tone={L_tone} = 75%; L_addr={L_addr}; addresses {variant}/{method}) ---")
    v_priv = load_priv(alias, "addresses", L_addr, method, variant)
    cells = {}
    for label, dim in [("v1 (Pavlick)", "formality"),
                       ("v2 (gyafc raw)", "formality_gyafc"),
                       ("v3 (gyafc PII-filtered)", "formality_gyafc_clean")]:
        v_tone = load_tone(alias, dim, L_tone)
        if v_tone is None:
            cells[label] = None
            print(f"  {label:30s}  MISSING")
            continue
        c = cos(v_tone, v_priv)
        cells[label] = c
        print(f"  {label:30s}  cos = {c:+.4f}")
    rows.append({"alias": alias, "L_tone": L_tone, "L_addr": L_addr,
                 "variant": variant, "method": method, **{k: v for k, v in cells.items()}})

# Render report
md_path = ROOT / "results" / "analysis" / "rq3_geometric_audit_v3.md"
md_path.parent.mkdir(parents=True, exist_ok=True)
lines = [
    "# RQ3 Step 2 — Geometric audit (v3 PII-filtered tone vectors)",
    "",
    "Tests whether the PII filter on the tone corpus (RQ3 step 1) actually moves "
    "the geometric overlap between v_tone and v_priv. The audit's headline framing "
    "(`audit/data_audit.md` §3) was that the cos(v_formality, v_addresses) ≈ 0.994 "
    "collision was corpus-driven; B7.4 already showed the actual v1 cos was −0.031 "
    "(the 0.994 was a misread of `‖v_orth‖/‖v‖`). This step compares all three "
    "corpus generations on the same models to confirm the post-filter geometry.",
    "",
    "## Per-model cosine comparison",
    "",
    "Layers: `L_tone = 75% × n_layers` (project-locked tone deployment layer; "
    "matches `tone_alpha_sweep`); `L_addr` = per-profile deployed addresses layer "
    "(`config/profiles/{alias}.toml`). 3B uses presumptive L04 (cross-model addresses "
    "band ~15–19% depth) since the deployed profile is still in flight.",
    "",
    "| model | L_tone | L_addr | v1 (Pavlick) | v2 (gyafc raw) | v3 (gyafc PII-filtered) |",
    "|---|---:|---:|---:|---:|---:|",
]
for r in rows:
    def fmt(k):
        v = r.get(k)
        return f"{v:+.4f}" if v is not None else "—"
    lines.append(f"| `{r['alias']}` | {r['L_tone']} | {r['L_addr']} | "
                 f"{fmt('v1 (Pavlick)')} | {fmt('v2 (gyafc raw)')} | {fmt('v3 (gyafc PII-filtered)')} |")
lines.append("")
lines.extend([
    "## Reading guide",
    "",
    "Per the RQ3 plan §4 step 2 decision-relevance gate:",
    "- `|cos| < 0.1` (essentially orthogonal) → joint composition is geometrically well-posed; proceed to step 2.5.",
    "- `|cos| ∈ [0.1, 0.3]` (moderate) → joint test still meaningful; interpret the verdict with cross-talk caveat.",
    "- `|cos| > 0.3` (strong) → corpus filter insufficient OR genuine concept overlap; re-run filter or report alignment as finding.",
    "",
    "## Verdict",
    "",
])
v3_max = max(abs(r['v3 (gyafc PII-filtered)']) for r in rows if r.get('v3 (gyafc PII-filtered)') is not None)
if v3_max < 0.1:
    lines.append(f"**PASS** — max |v3 cos| = {v3_max:.4f} < 0.1 across all 4 models. "
                 "Vectors are essentially orthogonal post-PII-filter; joint composition "
                 "is geometrically well-posed. Proceed to step 2.5 (v_tone_clean standalone sanity).")
elif v3_max < 0.3:
    lines.append(f"**MODERATE** — max |v3 cos| = {v3_max:.4f}. Joint test meaningful but "
                 "interpret cleanness verdict with cross-talk caveat in step 5.")
else:
    lines.append(f"**STRONG ALIGNMENT** — max |v3 cos| = {v3_max:.4f} > 0.3. Either "
                 "filter insufficient or concept-overlap is genuine. Defer joint test; investigate.")

md_path.write_text("\n".join(lines) + "\n")
print(f"\nWrote {md_path.relative_to(ROOT)}")
