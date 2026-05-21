# Submission Checklist — EMNLP / ARR Long Paper

**Date**: 2026-05-13 · **Target**: ARR/EMNLP long paper (8 pp body + unlimited Limitations/Ethics + unlimited References + unlimited Appendix)

---

## Page-limit compliance (ARR canonical)

> ⚠ **Submission of record designated 2026-05-20 = `paper/main.pdf` (LaTeX, 14 pp) + `paper/appendix.pdf` (4 pp).** Remaining gap: the 14 pp body **exceeds the 8 pp ARR limit** (≈13 pp body before References). **Author action:** cut the body to ≤ 8 pp (Abstract → Conclusion) — or confirm the target venue imposes no strict body limit. The legacy 9 pp / `manuscript.pdf` rows below are stale (they predate consolidation) and must be re-derived against `paper/main.pdf` once the cut is done.

| Requirement | Status | Evidence |
|---|:---:|---|
| Body ≤ 8 pages (Abstract → Conclusion) | ⚠ | **No current rendering complies** (14 / 15 / 38 pp; see banner). Stale prior assessment claimed `manuscript.pdf` ≈ 9 pp, which no longer matches any file. |
| Limitations section present + unlimited | ✓ | §8 Limitations (9 numbered sub-entries) |
| Ethics section present + unlimited | ✓ | §7 Safety and Ethics |
| References unlimited | ✓ | 19 entries |
| Appendix permitted, unlimited | ✓ | `appendix.pdf` (9 pp; 10 appendices A–J) |

## Required content (per ACL Rolling Review CFP)

| Requirement | Status | Evidence |
|---|:---:|---|
| Abstract | ✓ | p. 1 of `paper/main.pdf`; ~180 words |
| Limitations section (required; non-trivial) | ✓ | §8 with 9 specific limitations; §8.1 (privacy-direction non-orthogonality at scale) is the load-bearing one |
| Anonymisation for review-time submission | ✗ | **AUTHOR ACTION**: depending on whether ARR submission requires anonymised manuscript, may need to strip author block + repo URL before upload. Current `paper/main.pdf` is the camera-ready / non-anonymous variant. |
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
| `needs verification` markers removed from `references.bib` + `main.bbl` | ✓ | 2026-05-20 (commit `3668dd0c`): rebuilt `main.bbl` so `faria2025privacyscalpel` renders **Frikha et al.** (arXiv:2503.11232, was "Faria et al.") and `eval2024reliable` renders **Pres et al.** (NeurIPS 2024 Workshop, was "Anonymous"/ICLR); `sarkar2025notfullysynthetic` note dropped + title aligned to accepted form. `grep "needs verification" paper/` → 0. **Residual (author action):** `sarkar2025notfullysynthetic` still lacks a DOI/arXiv (not indexed; venue unconfirmed — see `BIBKEYS_TO_VERIFY.md`). All 19 inline cites resolve. |

## Required preserves (Phase 8 task 4)

| Item | Status | Evidence |
|---|:---:|---|
| 4 numbered contributions (C1–C4) | ✓ | §1.2 Contributions enumerates all 4 |
| Cross-model regime classification (mild / degenerate / surgical) | ✓ | §5.5 prose + §7 Table |
| Addresses depth-band finding (15–17 % on the two 8B-class backbones; 1B is the high-end outlier) | ✓ | §1.2 (C2), §5.1, §6, §9 — reframed 2026-05-20 from the earlier flat "15–19 % on all three models" |
| cos(v_formality, v_addr) = 0.994 audit headline | ✓ | §1 intro, §5.6, §6 |
| Side-Effects #14 toxicity table | ✓ | §7 (3-row Table 4: Model × mean Δ × worst-class Δ × regime) |
| Deployment-blocking conditions | ✓ | §7 enumerates 3 conditions (i) toxic-input gate, (ii) Qwen3 names scope, (iii) tone-side meaning preservation |

## Ethics / data statement coverage (Phase 9 task 4)

| Required disclosure | Status | Location |
|---|:---:|---|
| Data sources + licences | ✓ | §3 Out-of-domain evaluation paragraph + Acknowledgments (PhysioNet CITI + DUA; Anthropic API for synthetic PII; backbones under their respective Llama 3.x Community License / Apache 2.0) |
| PHI handling | ✓ | §3 + Appendix J: MIMIC injection pipeline reads `config/llm.toml` and refuses if provider is anything other than a local LLM (no external API for credentialed clinical text) |
| Dual-use surface | ✓ | §7 Safety and Ethics — Side-Effects #14 with bootstrap CIs: robust 8B toxicity amplification (+8.5×, CI [2.8, 22.7]); Qwen3 threat 47.9× but wide CI [1.0, 64] |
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
| `paper/main.tex` → `paper/main.pdf` | 14 pp, 1.3 MB | **Submission of record** (LaTeX, arXiv-style) — body |
| `paper/appendix.tex` → `paper/appendix.pdf` | 4 pp | **Submission of record** — appendices A0 + A–J |
| `paper/references.bib` | 19 entries, 8 KB | BibTeX bibliography for the submission |
| `docs/manuscript/manuscript_38pp.md` → `manuscript_38pp.pdf` | 38 pp | Expanded long-form companion (not the submission; kept for detail) |
| `docs/manuscript/deck.{md,pdf,pptx}` | — | Slide deck |
| `numbers_provenance.md` | 39 rows | Per-claim provenance map (advisor-facing) |
| `BIBKEYS_TO_VERIFY.md` | 4 entries | Bibkey-verification log |
| `submission_checklist.md` | this file | Checklist + audit |

## Manuscript source-of-truth (consolidated 2026-05-20)

**Submission of record = `paper/` (LaTeX).** The earlier dual-manuscript divergence (LaTeX `paper/` vs pandoc `docs/manuscript/main.md` + 12 section sources) was the root cause of stale claims surviving in one rendering — e.g. "15–19 % on all three models", the phantom "3B 17.9 %", and wrong bib authors (Faria / Anonymous), fixed in commit `3668dd0c`. That redundancy is now retired: the pandoc cut body (`main.md`), the per-section `.md` sources, and the markdown `appendix.md` were removed; the appendix was ported to `paper/appendix.tex`. The only surviving markdown manuscript is the **38 pp long-form companion** `docs/manuscript/manuscript_38pp.md` (kept for detail, explicitly *not* the submission).

| Artifact | Source | Builds | Role |
|---|---|---|---|
| Body | `paper/main.tex` + `paper/references.bib` | `paper/main.pdf` (pdflatex + bibtex) | **submission of record** |
| Appendix | `paper/appendix.tex` | `paper/appendix.pdf` | **submission of record** |
| Long-form | `docs/manuscript/manuscript_38pp.md` | `manuscript_38pp.pdf` (pandoc) | companion only (not submitted) |

**Pre-build check (single source now; run before every submission build):**

```bash
# (1) No stale / known-wrong strings in the submission (must print nothing)
grep -rInE "15--19|15-19%|3B 17\.9|Faria et|Anonymous\.|needs verification" \
    paper/main.tex paper/appendix.tex paper/references.bib

# (2) Rebuild the LaTeX submission + appendix; confirm 0 stale-string hits
( cd paper && for d in main appendix; do pdflatex -interaction=nonstopmode $d.tex >/dev/null; bibtex $d >/dev/null; \
  pdflatex -interaction=nonstopmode $d.tex >/dev/null; pdflatex -interaction=nonstopmode $d.tex >/dev/null; done )
pdftotext paper/main.pdf - | grep -cE "15.19%|3B 17\.9|Faria|Anonymous|needs verification"  # must be 0

# (3) If you edit the 38 pp companion too, keep its headline claims consistent with paper/ (no automated link now).
```

## Outstanding pre-submission action items (author only)

1. **Verify the 1 remaining `[bibkey needs verification]` entry** (`sarkar2025notfullysynthetic`) against the canonical source — see `BIBKEYS_TO_VERIFY.md`. The other 3 (faria2025privacyscalpel → Frikha et al.; yu2022dp; eval2024reliable → Pres et al.) were verified 2026-05-13.
2. ~~**Confirm GitHub repo URL** for the §3 Reproducibility statement / Acknowledgments~~ — **DONE 2026-05-13**: confirmed `https://github.com/srianant/privacy_steering` via `git remote -v`; URL inlined at both body sites. (If the venue requires double-blind review, this URL must be stripped — see action item 3.)
3. **Anonymisation pass** — if the venue requires double-blind review, strip the author block + GitHub URL + first-author email before upload. Current PDF is the non-anonymous variant.
4. **Cut `paper/main.pdf` body to ≤ 8 pp** (Abstract → Conclusion; currently ≈13 pp) — or confirm the venue has no strict body limit. See the Page-limit banner.
5. **Review `paper/main.pdf` + `paper/appendix.pdf`** for remaining editorial tweaks before camera-ready. The submission of record is now consolidated to `paper/` (see §Manuscript source-of-truth); the 38 pp markdown companion is no longer part of the submission.

## Acceptance

```
Body PDF ≤ 8 pp:             ✗  (paper/main.pdf body ≈13 pp — needs cutting; see banner)
Appendix exists:             ✓  (paper/appendix.pdf, 4 pp; A0 + A–J)
Citations [1..19] resolve:   ✓  (19/19; no gaps; no uncited)
4 contributions preserved:   ✓  (C1–C4 verbatim in §1.2)
0.994 audit headline:        ✓  (§1, §5.6, §6)
Safety C4 + bootstrap CIs:   ✓  (8B +8.5× [2.8,22.7] robust; Qwen3 threat 47.9× [1.0,64]; §1, §1.2 C4, §7 Table, §9)
Addresses depth band:        ✓  (15–17 % on 8B-class; 1B outlier — §1.2 C2, §5.1, §6, §9)
Regime classification:       ✓  (§5.5, §7)
Glyph rendering:             ✓  (0 visible tofu; 1 benign render warning)
Acknowledgments + Repro:     ✓  (added in Phase 9)
Numbers traceable:           ✓  (numbers_provenance.md catalogues 39 claims)
```

**Status: ready for submission pending author actions above.**
