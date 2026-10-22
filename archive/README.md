# archive/

**Tracked in git (author decision 2026-10-21, reversing a same-day decision to gitignore it); only LaTeX build artefacts under `paper/` are ignored.** Superseded material, kept so the record of what was claimed, when, and why it
was withdrawn stays inspectable. **Nothing here is of record.** The central
claim of every paper build below, that the cos = 0.994 between the 1B
addresses and formality steering vectors was "corpus-driven", was wrong: the
cosine is a BOS-token pooling artifact. See `audit/red_flags.md` (row 1) and
`audit/bos_pooling/` for the counterfactual, and CLAUDE.md "Status" for the
current state.

| path | tracked | contents |
|---|---|---|
| `paper/` | yes (sources, PDFs, style files; build artefacts ignored) | `acl/` ACL build (frozen 2026-08-28), `judge/` JUDGe/NeurIPS workshop build (rejected 2026-10), `main/` the former paper of record `main.tex` + `appendix.tex` with PDFs and build files |
| `paper_history/changelogs/` | yes | `CHANGELOG.md` and the two advisor-round changelogs |
| `paper_history/audit/` | yes | `claim_audit.md` (its line 177 is the July 2026 record of the contradiction that was explained away), `traceability.md`, `paper_fix_queue.md`, `reframe_diff_B2.md` |
| `paper_history/submission/` | yes | submission checklist, numbers-provenance note, bibkey verification list, Figure 1 spec, audit report, rater-agreement zip |
| `docs/manuscript/` | yes | 38-page companion manuscript and deck (historical by design) |
| `docs/advisor/` | yes | July and August 2026 review rounds, scoping memo, `checkpoint/` figures and open questions |
| `docs/memos/` | yes | reframe memo, revision inventory, section map, 8-week roadmap |
| `docs/env/` | yes | environment snapshot from May 2026 |
| `scripts/` | yes | one-off scripts of the archived paper, by family: `rq3/`, `render/` (figure renderers; `reproduce.py --scope figures` still points here), `safety_judge/`, `contextual/`, `caseval/` (threshold sensitivity and ablation), `misc/` |

Cosine-derived results computed from BOS-contaminated vectors are not here but
in `results/_superseded_bos/`, next to the results they will be regenerated
against. Pre-fix vectors and sweep outputs are preserved as `*__pre_bos_fix`
siblings of their replacements.
