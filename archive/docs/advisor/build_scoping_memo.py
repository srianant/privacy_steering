#!/usr/bin/env python3
"""Advisor-facing decision memo (PDF, ReportLab).

House style: navy/teal headings, Times-Roman body.
Run:  .venv/bin/python docs/advisor/build_scoping_memo.py
Output: docs/advisor/second_behavior_venue_memo.pdf
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#16324F")
TEAL = colors.HexColor("#0E7C7B")
GREY = colors.HexColor("#5A6572")

OUT = Path(__file__).resolve().parent / "second_behavior_venue_memo.pdf"

S_TITLE = ParagraphStyle(
    "title", fontName="Times-Bold", fontSize=16, leading=20, textColor=NAVY
)
S_META = ParagraphStyle(
    "meta", fontName="Times-Roman", fontSize=9.5, leading=13, textColor=GREY
)
S_H2 = ParagraphStyle(
    "h2", fontName="Times-Bold", fontSize=12, leading=15, textColor=NAVY,
    spaceBefore=10, spaceAfter=3,
)
S_KICK = ParagraphStyle(
    "kick", fontName="Times-Bold", fontSize=9, leading=11, textColor=TEAL,
    spaceBefore=6,
)
S_BODY = ParagraphStyle(
    "body", fontName="Times-Roman", fontSize=10, leading=13.2,
    alignment=TA_JUSTIFY, spaceAfter=5,
)
S_OPT = ParagraphStyle(
    "opt", parent=S_BODY, leftIndent=14, spaceAfter=4,
)
S_CELL = ParagraphStyle("cell", fontName="Times-Roman", fontSize=9, leading=11.5)
S_CELLB = ParagraphStyle("cellb", fontName="Times-Bold", fontSize=9, leading=11.5,
                         textColor=colors.white)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Italic", 8)
    canvas.setFillColor(GREY)
    canvas.drawString(0.9 * inch, 0.55 * inch,
                      "Second-Behavior Scoping & Venue Sequencing — Decision Memo")
    canvas.drawRightString(letter[0] - 0.9 * inch, 0.55 * inch,
                           f"p. {doc.page}")
    canvas.restoreState()


def rule():
    return HRFlowable(width="100%", thickness=1.1, color=TEAL,
                      spaceBefore=2, spaceAfter=8)


doc = SimpleDocTemplate(
    str(OUT), pagesize=letter,
    leftMargin=0.9 * inch, rightMargin=0.9 * inch,
    topMargin=0.8 * inch, bottomMargin=0.85 * inch,
    title="Second-Behavior Scoping & Venue Sequencing — Decision Memo",
    author="CASEVal project",
)

story = [
    Paragraph("Second-Behavior Scoping &amp; Venue Sequencing — Decision Memo",
              S_TITLE),
    Spacer(1, 3),
    Paragraph("To: Advisor &nbsp;·&nbsp; From: CASEVal project &nbsp;·&nbsp; "
              "Date: 20 July 2026 &nbsp;·&nbsp; Re: your July feedback, items 2–3 "
              "(second steering behavior; ARR/EACL routing)", S_META),
    rule(),

    Paragraph("Status since your feedback", S_H2),
    Paragraph(
        "All three revision items you raised are in motion. (1)&nbsp;The toxicity/safety "
        "discussion is trimmed: the measurement-model material (n=500 power analysis, "
        "effective-sample-size diagnostics, Detoxify-calibration and judge-agreement "
        "check) moved verbatim to a dedicated appendix; the core result, degeneration "
        "caveat, and deployment guidance remain in §4.3 unchanged (changelog "
        "2026-07-19). (2)&nbsp;An ACL-format ARR build now exists as a parallel target "
        "generated from the same source — two-column, review-mode anonymized with line "
        "numbers; currently 19 pages with a ~12.7-page main body, so the compression "
        "pass to the 8-page limit is the remaining pre-submission step (2026-07-19). "
        "(3)&nbsp;The ARR anonymization and compliance sweep is done: zero identity "
        "matches across the submission tree and figure metadata, anonymized code link, "
        "and a drafted Responsible NLP checklist with seven author-decision flags, the "
        "main ones being missing formal citations for RealToxicityPrompts/Detoxify and "
        "a license/terms paragraph (2026-07-20).", S_BODY),

    Paragraph("Decision 1 — a second CASEVal behavior (scope: yours)", S_H2),
    Paragraph(
        "Proposal on the table: promote <b>sentiment steering</b> (the Yelp-polarity "
        "direction) to a second, deliberately small CASEVal case study on "
        "<b>Llama-3.2-1B only</b>, by running the existing sweep + cleanness-gate + "
        "CASEVal-audit pipeline on the sentiment direction, unchanged.", S_BODY),
    Paragraph("What already exists", S_KICK),
    Paragraph(
        "Per-layer sentiment vectors are already extracted (built for the composability "
        "experiment, same masked-mean estimator), the Yelp polarity contrastive corpora "
        "are in place, and the sentiment-side CASEVal audit values are already computed "
        "— the released threshold-sensitivity artifact audits all six privacy×tone "
        "pairs, including the borderline sentiment×names / sentiment×phones flags at "
        "2/5. No new extraction, corpora, or API-dependent generation is required.",
        S_BODY),
    Paragraph("Marginal cost (evaluation compute only)", S_KICK),
    Paragraph(
        "The reproduction harness's hybrid scope runs ~45 min per model, and its "
        "per-stage timings put the 1B path at ~30 min covering three PII directions. A "
        "single sentiment direction on the 1B backbone therefore estimates at "
        "<b>~10–15 min wall-clock</b> on the M4 Max for the sweep and cleanness gate, "
        "plus under a minute for the CASEVal firing arithmetic (stored-value "
        "computation). The write-up cost is one subsection plus one table row.", S_BODY),
    Paragraph("The scope question", S_KICK),
    Paragraph(
        "Does this fall inside or outside the standing “no new experiments” "
        "directive? It re-runs committed pipelines on existing artifacts, but it is a "
        "new evaluated behavior and would add a new claim to the paper. Two options:",
        S_BODY),
    Paragraph(
        "<b>(a) Run it for the ARR version.</b> Directly addresses the main-track "
        "generalization concern in your review (evidence CASEVal works beyond the "
        "privacy case study) at small compute cost. Risk: any surprising result costs "
        "analysis and writing time inside the ~2-week window that must also absorb the "
        "compression pass.", S_OPT),
    Paragraph(
        "<b>(b) Defer to the EACL camera-ready / NeurIPS workshop revision.</b> Keeps "
        "the ARR window focused on compression and compliance. Consistent with your own "
        "framing that a second behavior “would matter most if we target the EACL "
        "main track” — and the EACL commitment decision lands 11 October, after "
        "ARR reviews are in hand.", S_OPT),
    Paragraph(
        "Per your scope authority, this memo lays out options and costs and makes "
        "<b>no recommendation</b> on Decision 1. No experiments were run in preparing "
        "it.", S_BODY),

    Paragraph("Decision 2 — venue sequencing under ARR's dual-submission policy",
              S_H2),
    Paragraph(
        "If we submit to ARR on 3 August, the paper is under ARR review until the "
        "8 October meta-review. The NeurIPS 2026 workshop list is expected late July "
        "(organizer notifications went out 11 July), with paper deadlines expected "
        "around 29 August — i.e., squarely inside the ARR review window. ARR's "
        "no-dual-submission policy applies to work under its review. <b>Question for "
        "you:</b> is a <i>non-archival</i> NeurIPS workshop submission permissible in "
        "parallel under that policy (non-archival venues are commonly exempt, but this "
        "needs confirming against the current ARR CFP text, and the workshop's own "
        "policy must also allow it) — or should we pick a single path before 3 August?",
        S_BODY),

    Paragraph("Deadline map", S_H2),
]

rows = [
    [Paragraph("Date", S_CELLB), Paragraph("Event", S_CELLB),
     Paragraph("Note", S_CELLB)],
    [Paragraph("late July 2026", S_CELL),
     Paragraph("NeurIPS 2026 workshop list expected", S_CELL),
     Paragraph("organizers notified 11 July", S_CELL)],
    [Paragraph("<b>3 Aug 2026</b>", S_CELL),
     Paragraph("ARR submission deadline", S_CELL),
     Paragraph("compression pass must land first", S_CELL)],
    [Paragraph("<b>5 Aug 2026</b>", S_CELL),
     Paragraph("ARR reviewer registration — ALL authors", S_CELL),
     Paragraph("desk-reject risk if any author misses it", S_CELL)],
    [Paragraph("~29 Aug 2026", S_CELL),
     Paragraph("NeurIPS workshop paper deadlines (expected)", S_CELL),
     Paragraph("per prior editions; Decision 2 gates this", S_CELL)],
    [Paragraph("8 Oct 2026", S_CELL),
     Paragraph("ARR meta-review released", S_CELL),
     Paragraph("", S_CELL)],
    [Paragraph("11 Oct 2026", S_CELL),
     Paragraph("EACL 2027 commitment deadline", S_CELL),
     Paragraph("3 days after meta-review; Decision 1(b) revision window opens",
               S_CELL)],
    [Paragraph("12 Nov 2026", S_CELL),
     Paragraph("EACL notification", S_CELL),
     Paragraph("conference 9–14 Mar 2027", S_CELL)],
]

tbl = Table(rows, colWidths=[1.15 * inch, 2.9 * inch, 2.65 * inch])
tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), TEAL),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
     [colors.white, colors.HexColor("#F0F6F6")]),
    ("LINEBELOW", (0, 0), (-1, 0), 0.8, NAVY),
    ("LINEBELOW", (0, -1), (-1, -1), 0.5, GREY),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 3),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
]))
story += [tbl, Spacer(1, 8),
          Paragraph("<i>Asks: a scope ruling on Decision 1 (option a vs b), and a "
                    "policy confirmation on Decision 2 — both ideally before the "
                    "compression pass is finalized in the last week of July.</i>",
                    S_META)]

# --- Decision log: advisor rulings, appended 2026-07-22 so the memo and the
# --- response live together (CC-6 doc sync). Do not edit the memo body above.
DECISIONS = [
    ("1. Second CASEVal behavior (Decision 1)",
     "Option (b) — <b>deferred to the EACL camera-ready / workshop revision</b>. "
     "Not run for the ARR version; no page budget reserved for it."),
    ("2. Venue sequencing (Decision 2)",
     "<b>Both paths open</b> — ARR 3 Aug and NeurIPS workshop (~29 Aug) in "
     "parallel, pending the advisor's verification that ARR's no-dual-submission "
     "policy permits a non-archival workshop, and the workshop list release."),
    ("3. ARR track",
     "Interpretability and Analysis of Models for NLP (ARR → EACL 2027)."),
    ("4. Submission type",
     "Standard research paper — no negative-results/reproduction "
     "self-positioning (verified: zero such self-labels in "
     "abstract/introduction/conclusion)."),
    ("5. 1B L03-vs-L16 layer-selection justification",
     "Move to appendix <b>approved</b>; retained verbatim there, one-sentence "
     "pointer in the main body."),
    ("6. Toxicity trim boundary",
     "The appendix mapping from the July trim (core result, degeneration "
     "caveat, deployment guidance kept in the main text) <b>stands as-is</b>."),
    ("7. Author registration",
     "All four authors complete ARR reviewer registration in the "
     "<b>3–5 Aug</b> window; flagged as desk-reject risk."),
]

story += [
    Spacer(1, 14),
    Paragraph("Decision log — advisor rulings (letter of 22 July 2026)", S_H2),
    rule(),
    Paragraph(
        "Appended 22 July 2026 so the memo and its resolutions live together. "
        "All seven questions raised above (and in the accompanying revision "
        "round) are resolved as follows.", S_BODY),
]
for head, txt in DECISIONS:
    story.append(Paragraph(f"<b>{head}.</b> {txt}", S_OPT))

# --- Venue decision, letter of 26 July 2026 (appended 2026-07-30, CC-9).
# --- Supersedes Decision 2 above; do not edit the earlier log entries.
DECISIONS_0726 = [
    ("1. Venue — supersedes Decision 2",
     "<b>ARR submission is dropped.</b> ARR's multiple-submission policy does "
     "not permit a parallel refereed-workshop submission, so the two paths "
     "were mutually exclusive rather than parallel. <b>JUDGe 2026 — "
     "&ldquo;Can We Trust the Judge?&rdquo;, a NeurIPS 2026 workshop — is the "
     "sole submission target</b>: deadline <b>29 August 2026</b> (11:59 pm "
     "AoE), 6 pages excluding references, double-blind, NeurIPS 2026 "
     "template."),
    ("2. ACL/ARR build disposition",
     "<b>Retained frozen</b>, not deleted, for a possible later ARR cycle. "
     "<i>paper/acl/</i> stays in place as the copy of record; git tag "
     "<i>acl-freeze-2026-07-25</i> on commit ff02b92f marks the freeze point. "
     "<i>make acl</i> still builds and the review PDF is unchanged."),
    ("3. Decisions now moot",
     "Decision 3 (ARR track) and Decision 7 (all-author ARR reviewer "
     "registration, 3&ndash;5 Aug, desk-reject risk) no longer apply. "
     "The 8-page ARR compression residual (2.77 pp) and the ACL "
     "toxicity-table condensation proposal are likewise moot: the JUDGe "
     "target is a 6-page single-column <i>rewrite</i>, not a compression of "
     "the ACL build."),
    ("4. Carried over, still open",
     "The abstract text (Decision 9 of 25 July — lead-with-contribution "
     "approved in principle, no draft on record); the anonymous code mirror "
     "(JUDGe is double-blind too); and the three Responsible-NLP "
     "AUTHOR-DECISION items, which re-apply under the NeurIPS checklist "
     "rather than the ARR one."),
]

story += [
    Spacer(1, 14),
    Paragraph("Decision log — venue ruling (letter of 26 July 2026)", S_H2),
    rule(),
    Paragraph(
        "Appended 30 July 2026 (CC-9). This letter resolves Decision 2 above "
        "and re-targets the project; entries below take precedence where they "
        "conflict with the 22 July log.", S_BODY),
]
for head, txt in DECISIONS_0726:
    story.append(Paragraph(f"<b>{head}.</b> {txt}", S_OPT))

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"wrote {OUT}")
