#!/usr/bin/env python3
"""CC-8 check: every numeric value in the merged CASEVal summary table
(tab:caseval-summary, generated into main_acl.tex by build_acl.py cut 6) must
match its source block — the verbatim appendix tables (tab:1b_matrix,
tab:rq-evidence, tab:caseval-ablation) or the committed prose the value was
lifted from. Mismatches are reported, never fixed (FLAG-for-author).

Run from paper/acl/ after `make acl`:  python3 check_caseval_summary.py
Exit code 0 = all values sourced; 1 = at least one MISMATCH.
"""

import re
import sys
from pathlib import Path

TEX = Path(__file__).resolve().parent / "main_acl.tex"


def block(tex: str, label: str, env: str) -> str:
    m = re.search(
        r"\\begin\{" + env + r"\*?\}(?:(?!\\end\{" + env + r"\*?\}).)*"
        r"\\label\{" + re.escape(label) + r"\}"
        r"(?:(?!\\end\{" + env + r"\*?\}).)*\\end\{" + env + r"\*?\}",
        tex, re.S,
    )
    if not m:
        sys.exit(f"check_caseval_summary: block {label} not found")
    return m.group(0)


def main() -> None:
    tex = TEX.read_text()
    summary = block(tex, "tab:caseval-summary", "table")
    t_matrix = block(tex, "tab:1b_matrix", "table")
    t_ablation = block(tex, "tab:caseval-ablation", "table")
    t_rq = block(tex, "tab:rq-evidence", "table")

    # each check: (summary-table token, source name, source text, source pattern)
    checks = [
        # row 1 — cos=0.994 / 3-of-5 / safety control 1-of-5
        (r"\cos = 0.994", "§4.1 prose", tex,
         r"\\cos\(v_\{\\text\{formality\}\}, v_\{\\text\{addr\}\}\) = 0\.994"),
        (r"$3/5$ dimensions fire", "tab:caseval-ablation", t_ablation,
         r"formality\$\\times\$addr \(\$3/5\$\)"),
        (r"safety control clean at $1/5$", "tab:caseval-ablation", t_ablation,
         r"Safety control \(\$1/5\$\)"),
        # row 2 — 8 of 9 deployed cells
        (r"8 of 9", "§3.2/§4.2 prose", tex,
         r"8 of 9 deployed"),
        # row 3 — 30 of 46 (65%) + per-criterion 38/42/38
        (r"30 of 46 (65\%)", "tab:1b_matrix + §4.2 prose", t_matrix,
         r"\\textbf\{30\}\s*&\s*\\textbf\{65\\%\}"),
        (r"\texttt{drop} 38", "tab:1b_matrix", t_matrix,
         r"drop\\_pass\}[^&]*&\s*38\s*&\s*83\\%"),
        (r"\texttt{agree} 42", "tab:1b_matrix", t_matrix,
         r"agree\\_pass\}[^&]*&\s*42\s*&\s*91\\%"),
        (r"\texttt{std} 38", "tab:1b_matrix", t_matrix,
         r"std\\_pass\}[^&]*&\s*38\s*&\s*83\\%"),
        # row 4 — 0 of 46 committed depth band
        (r"0 of 46", "tab:1b_matrix band_pass", t_matrix,
         r"band\\_pass\}[^&]*&\s*0\s*&\s*0\\%"),
        # row 5 — 15-17% band + per-model drops (n=124)
        (r"15--17\%", "tab:rq-evidence caveat", t_rq,
         r"15--17\\%"),
        (r"8B $0.655 \pm 0.025$", "§4.2 prose", tex,
         r"8B at L05 \(15\.6\\%\), mean drop \$0\.655 \\pm 0\.025\$"
         r"|drop \$0\.655 \\pm 0\.025\$"),
        (r"Qwen3 $0.253 \pm 0.069$", "§4.2 prose", tex,
         r"Qwen3-8B at L06 \(16\.7\\%, \$0\.253 \\pm 0\.069\$"),
        (r"$n=124$", "§4.2 prose / fig caption", tex,
         r"n=124"),
        # row 6 — kappa ~ 0, 17/50 vs 0/50
        (r"$\kappa \approx 0$", "Appendix C measurement model", tex,
         r"\\kappa \\approx 0"),
        (r"$17/50$", "Appendix C measurement model", tex,
         r"Detoxify's \$17/50\$"),
    ]

    failures = 0
    for token, src_name, src_text, pat in checks:
        in_summary = token.replace("\\%", "\\%") in summary or token in summary
        in_source = re.search(pat, src_text) is not None
        if in_summary and in_source:
            verdict = "OK      "
        else:
            verdict = "MISMATCH"
            failures += 1
        where = ("" if in_summary else " [token absent from summary!]") + \
                ("" if in_source else f" [not found in {src_name}]")
        print(f"{verdict} {token:38s} <- {src_name}{where}")

    print(f"\n{len(checks) - failures}/{len(checks)} values verified; "
          f"{failures} MISMATCH")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
