# Figure 1 spec — end-to-end pipeline schematic (WS3.1)

A full-width, single-row schematic of the CASEVal pipeline, **six stages left→right**,
with the cross-corpus audit (Stage 4) as the visually dominant centerpiece. Source
facts verified against `paper/main.tex` §2 (Experimental setup), §3 (Methods), and
§5.1 (Cross-corpus audit protocol, RQ-A). Implemented in `paper/figures/fig1_pipeline.tex`.

## Layout constraints
- **Single row**, six stage cards connected by left→right arrows; one dashed branch under Stage 5.
- **Aspect ratio ≈ 7 : 2.4** (full-width). Canvas target **17.8 cm × 6.1 cm** (fits `\textwidth` at letterpaper/1in margins).
- **Min text size 8 pt at final size** — nothing smaller. Stage titles ≈ 9–10 pt bold; sub-labels ≈ 8 pt; on-arrow labels ≈ 8 pt italic.
- **No explanatory prose inside the image** — only titles, sub-labels, arrow labels, the gate badge, and the verdict diamond. All exposition lives in the LaTeX caption (3.2).
- **Colorblind-safe palette (Okabe–Ito)**, hex below.

## Palette (Okabe–Ito, colorblind-safe)
| Role | Hex | Use |
|---|---|---|
| `cbBlue` | `#0072B2` | regular stage header bars + borders (Stages 1,2,3,5,6) |
| `cbBlueFill` | `#EAF3FA` | regular stage card fill |
| `cbOrange` | `#E69F00` | **audit accent** — Stage 4 header bar + thick border |
| `cbOrangeFill` | `#FCEFD7` | Stage 4 card fill |
| `cbVermilion` | `#D55E00` | verdict diamond + "fire" emphasis |
| `cbGreen` | `#009E73` | dashed SAE-fallback branch (Stage 5) |
| `cbGray` | `#444444` | arrows, body text |
| `cbChipFill` | `#F4F4F4` | diagnostic chips (Stage 4) |

Stage 4 is drawn **~1.12× larger** than the others and lifted ~2 mm, with `cbOrange`
accent and a 1.4 pt border (vs 0.8 pt elsewhere) so it reads as the centerpiece.

---

## Stage 1 — Contrastive corpus creation  → §3 (Methods, "Steering corpora")
- **Title:** Contrastive corpora
- **Sub-labels:** `3 PII × 3 methods × 4 variants`; `pronoun / placeholder / synthetic`; `v0_minimal · v1_rich · v1_multipronoun · v2_noisy`
- **Visual:** two stacked paired boxes — top `sensitive` ($x^+$), bottom `anonymous` ($x^-$) — to show the contrastive pair.
- **In-arrow:** (none; left edge) · **Out-arrow label:** `paired rows (x^+, x^-)`

## Stage 2 — Vector extraction  → §3 (Methods, Eq. 1 + pooling)
- **Title:** Vector extraction
- **Sub-labels:** `mean-difference (Eq. 1)`; `masked-mean pool (non-pad tokens)`; `per layer l`
- **Glyph:** small formula chip `v^(l) = mean(h(x^+)) − mean(h(x^-))`
- **In-arrow:** `paired rows` · **Out-arrow label:** `per-layer vectors v^(l)`

## Stage 3 — Layer sweep + cleanness gate  → §3 (Methods, Def. 1)
- **Title:** Layer sweep + cleanness gate
- **Sub-labels:** `every-layer drop sweep`; `committed before any sweep`
- **Gate badge** (rounded, `cbBlue` outline) listing the 3 committed criteria:
  `drop ≥ 0.5` · `std ≤ 0.10` · `≥2/3 resamples agree (±1 layer)`
- **In-arrow:** `per-layer vectors` · **Out-arrow label:** `clean candidate layers`

## Stage 4 — Cross-corpus audit protocol (**CASEVal**)  → §5.1 (RQ-A) / Procedure 1  [CENTERPIECE]
- **Title:** **CASEVal — cross-corpus audit** (accent, larger)
- **Sub-label:** `triage suspect cos(v_A,v_B) ≥ θ`
- **5 diagnostic chips** (`cbChipFill`, 2 cols × 3 / single row of 5):
  1. `Length asymmetry` (>1.5×)
  2. `PROPN density` (>5 pp)
  3. `PII contamination` (>0.2/row)
  4. `BM25–cosine Spearman` (ρ ≥ 0.5)
  5. `Logit-lens top-25 overlap` (>40%)
- **Verdict diamond** (`cbVermilion`): `≥ 2/5 fire ⇒ corpus-driven` (else `candidate superposition`)
- **In-arrow:** `clean candidate layers` (+ a feedback tick: audit gates what proceeds) · **Out-arrow label:** `audited vectors`

## Stage 5 — Deployment profile  → §2 (Deployed steering profiles)
- **Title:** Deployment profile
- **Sub-labels:** `per-PII layer + per-model α`; `1B/8B α=2 · Qwen3 α=4`
- **Dashed branch (`cbGreen`, below the card):** `SAE feature ablation @ L12 — 1B phones only` (dashed box wired to the card by a dashed arrow), showing the fallback path.
- **In-arrow:** `audited vectors` · **Out-arrow label:** `deployed hooks`

## Stage 6 — Evaluation pipeline  → §2 (Evaluation framework) / §5 (Results)
- **Title:** Evaluation
- **Sub-labels:** `14 metrics / 4 categories`; `3 models × 4 OOD corpora`; `safety side-effect probe (RealToxicity → Detoxify)`
- **In-arrow:** `deployed hooks` · **Out-arrow:** (none; right edge)

---

## Arrows (left→right flow)
`S1 →(x^+,x^-)→ S2 →(v^(l))→ S3 →(clean layers)→ S4 →(audited vectors)→ S5 →(deployed hooks)→ S6`
Plus the dashed `cbGreen` sub-branch from S5 to the SAE-fallback box.

## Caption plan (goes in main.tex, not the image)
1. **Takeaway sentence first:** "CASEVal audits the contrastive corpora behind every steering vector before any cosine is read as a representation-level finding."
2. **Stage glossary:** one short clause per stage (1→6) restating titles + the key numbers (Eq. 1; Def. 1 gate; ≥2/5 fire rule; per-PII/per-model α + SAE fallback; 14-metric/4-category eval).

## Toolchain note
`standalone.cls`/`preview.sty`/`svgwrite`/`cairosvg` are **unavailable** (no admin for tlmgr).
Fig built as TikZ in an `article` doc with `\usepackage[papersize={W,H}]{geometry}` +
`\pagestyle{empty}` so it compiles independently and crops tight; rendered to PNG via
`pdftoppm -r 200`. Editable/vector; `\input`-able into `main.tex`.
