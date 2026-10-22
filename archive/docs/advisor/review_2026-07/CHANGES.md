# CASEVal — ARR review build, changes since your 2026-07-25 letter (CC-7/CC-8)

Attached: `main_acl.pdf` — ACL ARR review mode, compressed per your amended
cut list. **Main body 10.77 pp** (was 12.21 pp before this pass; ≤ 8.0 pp
target not yet reached — see Open Items). 20 pp total with references and
appendices. All compression is build-generator-side; the preprint source is
untouched, and every relocated block appears verbatim in Appendix D.

> **Note (2026-08-02):** the attached PDF is no longer duplicated in this
> directory. It is byte-identical to the build tagged at the freeze point, and
> is recoverable with
> `git show acl-freeze-2026-07-25:paper/acl/main_acl.pdf > main_acl.pdf`
> (sha256 `da5f9dc767d74836bb62bae0b7ec75f956ddb0546c684cc14a153281d2c10ed3`).
> The live `paper/acl/main_acl.pdf` has since **diverged** — CC-10 added
> citations to `main.tex`, which the ACL build regenerates from — so the tag,
> not the working tree, is what pins the version you received.

## Cut-by-cut summary

| Cut | What moved / shrank | pp saved |
|---|---|---|
| Merged CASEVal summary table replaces Tables 3–5 in §4; full tables verbatim in appendix | condensed core evidence stays in main, per your directive | 0.48 |
| Figure 2 (threshold sensitivity) → appendix; §3.1.1 prose statement retained | | 0.21 |
| Algorithm 1 → appendix; one-sentence hook summary in §3.2 | | 0.12 |
| Discussion reduced ~45% (deployment guidance, degeneration entanglement, and dual-use paragraphs kept, shortened; restatements removed) | | 0.31 |
| §3.2/§3.3 corpus + protocol detail collapsed; corpus-statistics table added to appendix | | 0.27 |
| §4.1–4.2.1 transitional restatements; RQ bullets → prose | | 0.05 |
| **Total** | **12.21 → 10.77 pp** | **1.44** |

No numeric value, CI bracket, falsified-hypothesis framing, or retraction
sentence changed anywhere (re-verified: 14 headline numbers consistent
preprint↔ACL, 0 flags; merged-table values script-checked against their
source tables, 15/15 match).

## Selected merged-table design

**Result-centric** (one row per headline finding: cos = 0.994 corpus-driven,
8 of 9 deployed cells, 30 of 46 sweep configurations, 0 of 46 committed
depth band, 15–17% addresses band, κ ≈ 0 judge agreement; columns = value,
CI/dispersion, RQ tag). Rationale: it is the more compact option
(single-column float, ~0.16 pp vs ~0.25 pp for the RQ-centric alternative)
and each headline number a reviewer needs is scannable on its own row —
the most direct reading of "core experimental evidence visible without the
appendix."

## Abstract — before/after

**Not yet swapped.** Your lead-with-contribution recommendation is adopted
as a decision, but no approved draft text exists in the project records
(the task's referenced draft file was never created). The current abstract
still opens with the CAA-asymmetry problem and introduces CASEVal in
sentence 3. **Request: either send the abstract text you had in mind, or
approve our drafting one for your next review pass.** We did not re-draft
unilaterally.

## Toxicity vs CASEVal balance (your positioning directive)

At the section level the paper reads CASEVal-first: CASEVal content
(§3.1–3.1.1 audit protocol + §4.1 dissolution + merged summary table)
≈ 1.75 pp (16.3% of main body) vs toxicity content (§4.3 + its figure and
two tables) ≈ 1.38 pp (12.8%). One imbalance remains at the float level:
the two toxicity tables (degeneration filter + Detoxify externalities,
0.32 pp combined) occupy more area than the merged CASEVal table (0.16 pp).
**Proposal awaiting approval:** condense the two toxicity tables into one
(3 model rows; columns for full-pool ratio, threat ratio, both clean-subset
filters, regime; all values verbatim) — recovers ≈ 0.11 pp and further
reduces toxicity's visual share.

## Verification (CC-8)

- All three builds clean from scratch (preprint, ACL review, ACL final-mode
  check): 0 errors, 0 undefined references, no overfull line > 10 pt.
- Anonymization sweep re-run post-compression: 0 identity matches across all
  ACL sources, rendered PDF text, PDF metadata, and 219 figure binaries.
- Every moved block's label resolves; 0 orphaned references.
