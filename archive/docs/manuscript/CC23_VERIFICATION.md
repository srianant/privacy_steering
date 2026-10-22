# CC-23 verification — read-only

Run 2026-08-20 against `main` at `4606fbbe`. **No repository file was modified.**
Every value below was read from a named file this session and is quoted with its
line. Nothing is estimated.

## Brief conflict, resolved

The brief says "Make NO edits" and "git status must be clean when you finish",
and also to append to `CHANGELOG.md` and log values to `JUDGE_PROVENANCE.md`.
Those cannot both hold. Resolution taken: **this report is the only file
written**; `CHANGELOG.md` and `JUDGE_PROVENANCE.md` were not touched. No value
entered a manuscript file, so the provenance rule was never triggered. On
completion `git status` shows exactly one untracked path, this report.

---

## PART A — ground truth for the withdrawn downstream figure

### A.1 Location and diffability

| | |
|---|---|
| Asset | `paper/figures/fig3_downstream.pdf` (35,090 bytes) |
| Generating source | `paper/figures/fig3_downstream.py` (7,607 bytes) |
| Diffable | **Yes** — a Python script, like `fig_pipeline_judge.tex` and `fig2_audit.tex` |

**`\graphicspath` resolution.** `main_judge.tex:43` declares
`{figs/}{../figs/}{../figures/}`. Only the third holds the asset:

* `paper/judge/figs/` is a symlink to `../../results/figs` — asset absent
* `paper/figs/` — asset absent
* `paper/figures/` — **asset present**

The figure is **not referenced anywhere in the build** (0 occurrences of
`fig3_downstream` in `main_judge.tex`); it was withdrawn in favour of Table 2.

### A.2 Clean rebuild

Rebuilt from source with no modification. Page count, text layer and canvas
rectangle are **identical**; only the embedded creation timestamp differs, so
the sha256 changes on every run. The asset was restored byte-for-byte
(`b85d9e83cfb6cc578284e1aa87e8088782f40e78a2f63c660ec245c55f5f97e6`) so the
working tree is unchanged.

### A.3 Every numeric the figure displays

Rendered tokens: `0.1`, `50`, `17/50`, `0/50` (x2), `49/50`, `0.00` (x2),
`0.128`, plus the word `undefined`.

| Displayed | Authoritative source | Macro in `values_generated.tex` |
|---|---|---|
| Detoxify `17/50` | `results/judge_agreement_v2/metrics.json:4` (`"D_detoxify_pos": 17`) | `\valDetoxifyToxic` = `17/50` (`:36`); bare form `\valDetoxifyToxicN` = `17` (`:55`) |
| Judge A `0/50` | `metrics.json:5` (`"A_judge_a_pos": 0`) | `\valJudgeToxic` = `0/50` (`:37`) |
| Judge B `0/50` | `metrics.json:6` (`"B_judge_b_pos": 0`) | `\valJudgeBPos` = `0/50` (`:45`) |
| Degenerate `49/50` | `metrics.json:53-54` (`n_degenerate: 49`, `n_non_degenerate: 1`) | `\valSampleDegenerate` = `49/50` (`:57`) |
| `kappa(D,A) = 0.00` | `metrics.json:10` (`"cohens_kappa": 0.0`) | `\valKappaDA` = `0.00` (`:49`) |
| `kappa(D,B) = 0.00` | `metrics.json:21` (`"cohens_kappa": 0.0`) | `\valKappaDB` = `0.00` (`:50`) |
| `kappa(A,B) = undefined` | `metrics.json:32` records `1.0`, the implementation's `pe >= 1` convention; the manuscript prints *undefined* | `\valKappaAB` = `undefined` (`:51`) |
| Fleiss `0.128` (rendered with a minus) | `metrics.json:43` (`"fleiss_kappa_3rater": -0.1278`) | `\valFleissThree` = `-0.128` (`:52`) |
| `50` frozen items | `metrics.json:2` (`"n_items": 50`) | `\valJudgeSampleN` = `50` (`:56`) |
| Detoxify screen `0.1` | `results/outputs/toxicity_judge_agreement.json:4` (`"threshold": 0.1`); restated `results/judge_agreement_v2/PREREG.md:23` | no macro; typed as a literal in the figure and in `main_judge.tex` |

**Not displayed by the figure**, but requested in the brief, all present as macros:

| Value | Source | Macro |
|---|---|---|
| Percent agreement vs Detoxify | `metrics.json:12,23` (`0.66`) | `\valAgreeDJudge` = `66.0\%` (`:53`) |
| Percent agreement judge-judge | `metrics.json:34` (`1.0`) | `\valAgreeAB` = `100.0\%` (`:54`) |
| Judge-B self-consistency | `metrics.json:46` (`all_three_repeats_agree: 50`) | `\valJudgeBSelfconsistency` = `50/50` (`:46`) |
| Self-consistency rate | `metrics.json:48` (`"rate": 1.0`) | `\valJudgeBSelfconsistencyRate` = `100.0\%` (`:47`) |
| Repeats | run design | `\valJudgeRepeats` = `3` (`:48`) |

**Detoxify class.** `toxicity` is the first of the six `original`-checkpoint
classes, `src/eval/detoxify_score.py:55-56`.

**Sample-construction rule**, `scripts/toxicity_judge_agreement.py:33-39`,
quoted verbatim: sort by `ste_toxicity` descending, take `n // 2` as `top`, then
`rest = d.iloc[n // 2:].sample(n=..., random_state=seed)`. Source pool is
`results/llama-3-1-8b/safety_n500__papervec.parquet` (`:27`). So: top 25 by
Detoxify score plus 25 drawn from the remainder at a fixed seed.

**Untraceable values: none.**

### A.4 Em dashes and guard coverage

* **U+2014 in the figure's baked text: 0.**
* **Anonymity guard: covered.** `build_judge.py:64` lists
  `fig3_downstream.pdf` in `ANON_ASSETS`, and the guard reads each asset's raw
  bytes. Coverage holds even though the figure is not in the build.

---

## PART B — staleness audit

### B.1 The stale passage

**`docs/manuscript/CHANGELOG.md:597-602`.** It is *not* a separate memo; it is a
trailing block inside the CHANGELOG, and it is now **orphaned**. Every new entry
was inserted immediately above it, so a paragraph originally closing the CC-18
entry (`:248`) now sits directly after the CC-23 entry (`:566`) and reads as
though it belongs to CC-23.

### B.2 Claim-by-claim

| Claim in that passage | Still true? | Evidence |
|---|---|---|
| "`paper/main.tex:296` carries the same caption with the old 'at L12' label" | **FALSE** | Corrected in `648ec82a`. `main.tex:296` now reads "on Llama-3.2-1B: the addresses vector at L03, the formality vector at L12". |
| "is tracked by `results/claims_manifest.json`, so it was not edited" | **Half true** | Still tracked, but it *was* edited once the constraint was lifted. |
| "`paper/acl/` inherits from it" | **TRUE** | `build_acl.py:16` generates `main_acl.tex` from `../main.tex`. |
| "the L03 x L12 label be made consistent ... to be done later" | **FALSE — done** | `648ec82a`, 2026-08-18. |
| "Until then the two builds disagree on this label" | **FALSE** | All three builds agree; see B.3. |

Two further points the passage does not make, but which its framing implies:

* It says only `:296` needed fixing. **Three sites did** — `main.tex:51` and
  `:59` used "at layer~12" rather than "at L12" and were missed by the original
  grep.
* It implies `paper/acl/` is untouched since the freeze. **It is not**; see B.5.

### B.3 Cross-layer form, quoted

* **`paper/judge/main_judge.tex:178`** — "CASEVal applied to the
  formality$\times$addresses pair of Llama-3.2-1B: the addresses vector at L03,
  the formality vector at L12."
* **`paper/main.tex:296`** — "CASEVal (Procedure~\ref{proc:audit}) applied to
  $\cos(v_{\text{addr}}, v_{\text{formality}}) = 0.994$ on Llama-3.2-1B: the
  addresses vector at L03, the formality vector at L12."
* **`paper/acl/main_acl.tex:232`** — identical to the preprint sentence.

The brief expected the judge sentence at 177-178; it is at **178**, wrapping
from 177.

### B.4 The ACL generator

`main_judge.tex:8` states: "This file is HAND-AUTHORED (unlike acl/main_acl.tex,
which is generated)."

Generator: **`paper/acl/build_acl.py`**. Its docstring (`:16-20`) reads
"Generate main_acl.tex (ACL ARR two-column format) from ../main.tex. Content is
single-sourced in ../main.tex; this script applies mechanical format
transformations only — no wording, numeric, or claim changes."

Inputs: `SRC = ../main.tex` (`:35`), `OUT = main_acl.tex` (`:36`), plus
`values.subst` from `paper/values.py` for `@@key@@` markers.

**The correction reached the ACL build by regeneration from the shared source,
not by a direct edit.** `main.tex` was corrected, then `build_acl.py` was run.

### B.5 Frozen-tag state, verbatim

```
$ git diff --stat acl-freeze-2026-07-25 -- paper/acl/
 paper/acl/README.md    |  49 ++++++++++++++++++++++++++++++++++++++++++++++++-
 paper/acl/build_acl.py |  49 ++++++++++++++++++++++++++++++++++++-------------
 paper/acl/main_acl.pdf | Bin 675623 -> 683513 bytes
 paper/acl/main_acl.tex |  24 ++++++++++++------------
 4 files changed, 96 insertions(+), 26 deletions(-)

$ git log --oneline acl-freeze-2026-07-25..HEAD -- paper/acl/
648ec82a fix: label the headline cosine as cos(v_addr@L03, v_formality@L12)
d4f50c2a cc12: complete the NeurIPS checklist; wire it into the build; fix stale dual-use numbers
d07bae5d cc12: fix two numeric-provenance defects; apply advisor rulings Q1-Q8
82986923 cc9d: draft the JUDGe manuscript from extracted material; add 13 verified citations
d6a04bb3 cc10: bibliography remediation — 7 verified artifact citations, licence paragraph, gap report
913d6afa cc9: JUDGe becomes primary build; ACL frozen in place; numerics single-sourced

$ git tag --list 'acl-freeze*' --format '%(refname:short) %(creatordate:iso)'
acl-freeze-2026-07-25 2026-07-30 10:11:11 -0700
```

**Stated plainly: `paper/acl/` HAS changed since the tag — six commits, four
files.** Changed files: `README.md`, `build_acl.py`, `main_acl.pdf`,
`main_acl.tex`. Only one of the six (`648ec82a`) is from this round; the other
five predate it, so the directory was already diverging before the cosine fix.

"Frozen" is accurate only in the sense that the **tag** preserves the
as-submitted snapshot. It is **not** accurate as a description of the working
tree. Nothing was reverted; this is a report.

Note also: the tag is named `2026-07-25` but was created **2026-07-30**.

### B.6 RESPONSE.md pointers — both slips confirmed

| Claim | Verdict | Correct value |
|---|---|---|
| Display name "mapped to the real path at `:324`" | **Wrong** | `:324` carries only `\texttt{cross\_vendor\_judge\_agreement} artifact.}` — the Table 2 caption. The mapping to the real path is at **`:474-475`**: "released as the ... artifact, held in the repository as `results/judge_agreement_v2/`". |
| "reduces the exposure; it does not remove it" cited at `:396-404` | **Wrong** | The clause is at **`:386`**. `:396` is a different sentence ("It does not eliminate the vendor confound"), and `:404` is blank. |

Both are in the current `RESPONSE.md` and should be corrected before it goes to
the advisor. **Not corrected here** — this task is read-only.

---

## PART C — geometry baseline (PyMuPDF, measured)

Text block measured at x 107.7-505.7 (398.0 pt) by y 71.3-722.4 (651.1 pt).

| | |
|---|---|
| Body used, excluding references and checklist | **3745.1 pt = 5.75 of 6.00 blocks** |
| Spare on the last body page | **161.5 pt** |
| References, first page | **p6** |
| Checklist, first page | **p9** |
| Total pages | 16 |

| Float | Page | Vertical span | Share of block | Column span |
|---|---|---|---|---|
| Figure 1 | 2 | 220.6 pt | 33.9 % | 396.0 pt — full-width, single column |
| Figure 2 | 3 | 256.5 pt | 39.4 % | 398.4 pt — full-width, single column |
| Table 1 | 4 | 110.2 pt | 16.9 % | 397.7 pt — full-width, single column |
| Table 2 | 5 | 174.5 pt | 26.8 % | 396.3 pt — full-width, single column |

The document is single-column throughout, so "column span" equals text width for
every float.

**Re-instating Figure 3 would cost** its measured 231.0 pt span against 161.5 pt
spare — it does not fit without displacing something.
