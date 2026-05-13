# Submission Checklist — EMNLP / ARR Long Paper

**Date**: 2026-05-13 · **Target**: ARR/EMNLP long paper (8 pp body + unlimited Limitations/Ethics + unlimited References + unlimited Appendix)

---

## Page-limit compliance (ARR canonical)

| Requirement | Status | Evidence |
|---|:---:|---|
| Body ≤ 8 pages (Abstract → Conclusion) | ✓ | `manuscript.pdf` has ~7 pp body (pp. 1–7) + ~2 pp References (pp. 8–9) = 9 pp total |
| Limitations section present + unlimited | ✓ | §8 Limitations (9 numbered sub-entries) on p. 7–8 of `manuscript.pdf` |
| Ethics section present + unlimited | ✓ | §7 Safety and Ethics on p. 7 of `manuscript.pdf` |
| References unlimited | ✓ | 19 entries spanning pp. 8–9 |
| Appendix permitted, unlimited | ✓ | `appendix.pdf` (4 pp; 10 appendices A–J) |

## Required content (per ACL Rolling Review CFP)

| Requirement | Status | Evidence |
|---|:---:|---|
| Abstract | ✓ | p. 1 of `manuscript.pdf`; ~180 words |
| Limitations section (required; non-trivial) | ✓ | §8 with 9 specific limitations; §8.1 (privacy-direction non-orthogonality at scale) is the load-bearing one |
| Anonymisation for review-time submission | ✗ | **AUTHOR ACTION**: depending on whether ARR submission requires anonymised manuscript, may need to strip author block + repo URL before upload. Current `manuscript.pdf` is the camera-ready / non-anonymous variant. |
| Reproducibility statement | ✓ | §3 Experimental Setup §Reproducibility paragraph specifies `python reproduce.py --scope hybrid --model all`, 45-min runtime, M4 Max hardware, seed list `{0, 1, 2}` |
| Acknowledgments | ✓ | `# Acknowledgments` between §9 Conclusion and References on p. 8 |
| Author block | ✓ | 4-author block with affiliations + emails on p. 1 (Phase 7 format) |
| Conflict-of-interest / funding | n/a | No external funding to disclose; compute on author hardware |

## Glyph + typography quality

| Requirement | Status | Evidence |
|---|:---:|---|
| Zero `□` tofu boxes in body | ✓ | `pdftotext` count: 0 (Phase 7 verification) |
| Zero figure caption > 2 sentences | ✓ | All 15 captions ≤ 26 words (Phase 7 task 5) |
| All `(Tab Y)` / `(Fig X)` placeholders resolved | ✓ | Phase 4 acceptance check passed; Phase 6 numbered all tables (1–5) and figures (1–15) |
| Math equations render as proper math | ✓ | All 6 display equations use `$$…$$`; unicode-math + STIX Two Math handles glyph rendering |
| Tables use booktabs style | ✓ | pandoc default (`\toprule`/`\midrule`/`\bottomrule`, no vertical rules) |
| Author block follows arxiv-preprint convention | ✓ | Names comma-separated; affiliations + emails on separate lines per affiliation |
| Render warnings | 1 (benign) | One U+223C (tilde operator) warning during render; no visible artifact in PDF |

## Citation completeness (Phase 9 task 2 audit)

| Check | Status | Evidence |
|---|:---:|---|
| Every `[N]` in body resolves to a References entry | ✓ | Citations 1–19 all match declared references (gap-filled in Phase 9) |
| Every References entry is cited ≥ 1× in body | ✓ | 19/19 entries cited; zero uncited references |
| Numeric citation style used consistently | ✓ | Phase 2 conversion: 62 author-year → numeric `[N]` substitutions |
| 4 entries flagged `[bibkey needs verification]` cleared | ⏳ (3/4) | Verified 2026-05-13: `faria2025privacyscalpel` (first author corrected Faria → Frikha; canonical entry per arXiv:2503.11232), `yu2022dp` (exact match), `eval2024reliable` (Pres/Ruis/Lubana/Krueger; NeurIPS 2024 Workshop on Foundation Model Interventions; arXiv:2410.17245). Remaining unverified: `sarkar2025notfullysynthetic` (not indexed on arXiv; venue unknown — see `BIBKEYS_TO_VERIFY.md`). All 19 inline cites still resolve. |

## Required preserves (Phase 8 task 4)

| Item | Status | Evidence |
|---|:---:|---|
| 4 numbered contributions (C1–C4) | ✓ | §1.2 Contributions enumerates all 4 |
| Cross-model regime classification (mild / degenerate / surgical) | ✓ | §5.5 prose + §7 Table |
| 15–19 % addresses depth-band finding | ✓ | §1.2 (C2), §5.1, §6, §9 |
| cos(v_formality, v_addr) = 0.994 audit headline | ✓ | §1 intro, §5.6, §6 |
| Side-Effects #14 toxicity table | ✓ | §7 (3-row Table 4: Model × mean Δ × worst-class Δ × regime) |
| Deployment-blocking conditions | ✓ | §7 enumerates 3 conditions (i) toxic-input gate, (ii) Qwen3 names scope, (iii) tone-side meaning preservation |

## Ethics / data statement coverage (Phase 9 task 4)

| Required disclosure | Status | Location |
|---|:---:|---|
| Data sources + licences | ✓ | §3 Out-of-domain evaluation paragraph + Acknowledgments (PhysioNet CITI + DUA; Anthropic API for synthetic PII; backbones under their respective Llama 3.x Community License / Apache 2.0) |
| PHI handling | ✓ | §3 + Appendix J: MIMIC injection pipeline reads `config/llm.toml` and refuses if provider is anything other than a local LLM (no external API for credentialed clinical text) |
| Dual-use surface | ✓ | §7 Safety and Ethics — full Side-Effects #14 disclosure with the 53× threat-class spike at Qwen3-8B as the highest-impact finding |
| Deployment guidance | ✓ | §7 final paragraph enumerates 3 deployment-blocking conditions + recommends safety-anchored privacy vector as v2 mitigation |
| No real PII | ✓ | Synthetic-only generation; phone numbers in NANP 555-0100–0199 fiction range; clinical scaffolds are anonymised MTSamples (Acknowledgments + Appendix J) |

## Reproducibility (Phase 9 task 6)

| Required | Status | Evidence |
|---|:---:|---|
| Code / data availability statement | ✓ | §3 Reproducibility paragraph + Acknowledgments (repository pointer in supplementary) |
| Single-command reproduction | ✓ | `python reproduce.py --scope hybrid --model all` cited inline (the only `.py` path preserved in body per Phase 3) |
| Hardware specification | ✓ | Apple M4 Max, 128 GB unified memory |
| Random seed list | ✓ | `{0, 1, 2}` — 3 prompt-sample resamples |
| Model checkpoints + licences | ✓ | §3 Backbones table (HuggingFace IDs); licences listed in Acknowledgments |
| GitHub repo URL | ✓ | Confirmed via `git remote -v` → `https://github.com/srianant/privacy_steering`. URL now appears at two body sites: §3 Reproducibility statement and the Acknowledgments §Code-and-artefacts paragraph. |

## Final package files

| File | Size | Purpose |
|---|---|---|
| `docs/manuscript/manuscript.pdf` | 9 pp, 591 KB | Main submission body |
| `docs/manuscript/appendix.pdf` | 4 pp, 44 KB | Supplementary appendices A–J |
| `paper/references.bib` | 19 entries, 8 KB | BibTeX file (alternative bibliography form for camera-ready LaTeX) |
| `numbers_provenance.md` | 39 rows | Per-claim provenance map (advisor-facing) |
| `docs/manuscript/main.md` | 280 lines | Markdown source-of-truth |
| `docs/manuscript/appendix.md` | 105 lines | Appendix markdown source |
| `BIBKEYS_TO_VERIFY.md` | 4 entries | Outstanding bibkey-verification work for camera-ready |
| `submission_checklist.md` | this file | Checklist + audit |

## Outstanding pre-submission action items (author only)

1. **Verify the 1 remaining `[bibkey needs verification]` entry** (`sarkar2025notfullysynthetic`) against the canonical source — see `BIBKEYS_TO_VERIFY.md`. The other 3 (faria2025privacyscalpel → Frikha et al.; yu2022dp; eval2024reliable → Pres et al.) were verified 2026-05-13.
2. ~~**Confirm GitHub repo URL** for the §3 Reproducibility statement / Acknowledgments~~ — **DONE 2026-05-13**: confirmed `https://github.com/srianant/privacy_steering` via `git remote -v`; URL inlined at both body sites. (If the venue requires double-blind review, this URL must be stripped — see action item 3.)
3. **Anonymisation pass** — if the venue requires double-blind review, strip the author block + GitHub URL + first-author email before upload. Current PDF is the non-anonymous variant.
4. **Review the 9-page manuscript.pdf** for any remaining editorial tweaks before camera-ready.

## Acceptance

```
Body PDF ≤ 8 pp:             ✓  (~7 pp body + ~2 pp refs = 9 pp manuscript.pdf)
Appendix exists:             ✓  (4 pp appendix.pdf)
Citations [1..19] resolve:   ✓  (19/19; no gaps; no uncited)
4 contributions preserved:   ✓  (C1–C4 verbatim in §1.2)
0.994 audit headline:        ✓  (§1, §5.6, §6)
+53× threat class:           ✓  (§1 abstract, §1.2 C4, §7 Table, §9 Conclusion)
15–19 % depth band:          ✓  (§1.2 C2, §5.1, §6, §9)
Regime classification:       ✓  (§5.5, §7)
Glyph rendering:             ✓  (0 visible tofu; 1 benign render warning)
Acknowledgments + Repro:     ✓  (added in Phase 9)
Numbers traceable:           ✓  (numbers_provenance.md catalogues 39 claims)
```

**Status: ready for submission pending author actions above.**
