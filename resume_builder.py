#!/usr/bin/env python3
"""
resume_builder.py — Tailored PDF resume generator for Purna Sailesh Kothapalli.

Replicates the exact visual format of existing resumes:
  - Fonts:    Helvetica-Bold (headers/names), Helvetica (body), Helvetica-Oblique (meta)
  - Colors:   DARK_BLUE #1a3a5c, ACCENT #2563EB, MID_GRAY #64748b
  - Margins:  0.55in left/right, 0.5in top/bottom
  - Page:     Letter size
  - Layout:   Name → Contact bar → HR → Summary → Skills table → Experience → Education → Certs → Note

Usage:
  python resume_builder.py \\
    --job-title "Senior SDET" \\
    --company "Acme Corp" \\
    --summary "9+ years QA/SDET..." \\
    --skills-json '[["Test Automation:", "Playwright, Selenium..."], ["CI/CD:", "Jenkins..."]]' \\
    --ss-bullets-json '["Built Playwright suites...", "Led Jenkins pipelines..."]' \\
    --cog-bullets-json '["Developed Selenium frameworks...", "Adapted to 4+ client domains..."]' \\
    --note "Why Acme: ..." \\
    --output-dir "/sessions/charming-busy-clarke/mnt/outputs/"

Prints the full output path on the last line (capture with subprocess or shell).
"""

import argparse
import json
import os
import re
import sys

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER

# ── Brand colors (matches all existing Purna resumes) ──────────────────────
DARK_BLUE = colors.HexColor('#1a3a5c')
ACCENT    = colors.HexColor('#2563EB')
MID_GRAY  = colors.HexColor('#64748b')
BLACK     = colors.black


def make_styles():
    """Return the exact style dictionary used across all existing resumes."""
    s = getSampleStyleSheet()
    return {
        "name":    ParagraphStyle('N',   fontName='Helvetica-Bold',    fontSize=22,  textColor=DARK_BLUE, spaceAfter=2,  alignment=TA_CENTER),
        "contact": ParagraphStyle('C',   fontName='Helvetica',          fontSize=9,   textColor=MID_GRAY,  spaceAfter=4,  alignment=TA_CENTER),
        "sec":     ParagraphStyle('S',   fontName='Helvetica-Bold',    fontSize=10,  textColor=DARK_BLUE, spaceBefore=8, spaceAfter=3),
        "sum":     ParagraphStyle('Su',  fontName='Helvetica',          fontSize=9.5, textColor=BLACK,     spaceAfter=4,  leading=14),
        "jt":      ParagraphStyle('JT',  fontName='Helvetica-Bold',    fontSize=9.5, textColor=DARK_BLUE, spaceAfter=1),
        "jm":      ParagraphStyle('JM',  fontName='Helvetica-Oblique', fontSize=8.5, textColor=MID_GRAY,  spaceAfter=3),
        "bul":     ParagraphStyle('B',   fontName='Helvetica',          fontSize=9,   textColor=BLACK,     leftIndent=12, spaceAfter=2, leading=13),
        "slbl":    ParagraphStyle('SL',  fontName='Helvetica-Bold',    fontSize=9,   textColor=DARK_BLUE, spaceAfter=1),
        "sval":    ParagraphStyle('SV',  fontName='Helvetica',          fontSize=9,   textColor=BLACK,     spaceAfter=2,  leading=12),
        "note":    ParagraphStyle('NT',  fontName='Helvetica-Oblique', fontSize=8.5, textColor=MID_GRAY,  leading=12),
    }


def hr_accent(thick=0.5):
    return HRFlowable(width="100%", thickness=thick, color=ACCENT, spaceAfter=4)


def skill_row(st, label, value):
    """Two-column table row: bold label (1.7in) + value (5.7in)."""
    t = Table(
        [[Paragraph(label, st["slbl"]), Paragraph(value, st["sval"])]],
        colWidths=[1.7 * inch, 5.7 * inch]
    )
    t.setStyle(TableStyle([
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING',   (0, 0), (-1, -1), 0),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
    ]))
    return t


def sanitize_filename(text):
    """Convert text to filename-safe string."""
    return re.sub(r'[^A-Za-z0-9_\-]', '', text.replace(' ', ''))


def build_resume(
    job_title: str,
    company: str,
    summary: str,
    skills_rows: list,   # list of [label, value] pairs
    ss_bullets: list,    # State Street bullets
    cog_bullets: list,   # Cognizant bullets
    note_text: str,
    output_dir: str,
    filename: str = None,
) -> str:
    """
    Build the PDF and return the full output path.

    Args:
        job_title:    e.g. "Senior SDET"
        company:      e.g. "BetMGM"
        summary:      Professional summary paragraph (plain text or inline HTML)
        skills_rows:  list of [label, value] e.g. [["Test Automation:", "Playwright, Selenium..."]]
        ss_bullets:   list of strings for State Street; wrap key phrase in <b>...</b>
        cog_bullets:  list of strings for Cognizant; wrap key phrase in <b>...</b>
        note_text:    Closing italic note paragraph
        output_dir:   Directory to save PDF (must exist)
        filename:     Override filename; auto-generated if None
    Returns:
        Full path to the generated PDF
    """
    st = make_styles()

    if filename is None:
        filename = f"{sanitize_filename(company)}_{sanitize_filename(job_title)}_Resume.pdf"

    output_path = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )

    story = []

    # ── Header ──────────────────────────────────────────────────────────────
    story.append(Paragraph("PURNA SAILESH KOTHAPALLI", st["name"]))
    story.append(Paragraph(
        "&#128205; Canada (Remote) &nbsp;|&nbsp; kpsailesh05@gmail.com &nbsp;|&nbsp; "
        "linkedin.com/in/purnasailesh &nbsp;|&nbsp; Senior QA/SDET Engineer",
        st["contact"]
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=DARK_BLUE, spaceAfter=6))

    # ── Professional Summary ────────────────────────────────────────────────
    story.append(Paragraph("PROFESSIONAL SUMMARY", st["sec"]))
    story.append(hr_accent())
    story.append(Paragraph(summary, st["sum"]))

    # ── Core Technical Skills ───────────────────────────────────────────────
    story.append(Paragraph("CORE TECHNICAL SKILLS", st["sec"]))
    story.append(hr_accent())
    for label, value in skills_rows:
        story.append(skill_row(st, label, value))

    # ── Professional Experience ─────────────────────────────────────────────
    story.append(Paragraph("PROFESSIONAL EXPERIENCE", st["sec"]))
    story.append(hr_accent())

    # State Street
    story.append(Paragraph("Senior QA Automation Engineer", st["jt"]))
    story.append(Paragraph(
        "State Street Corporation &nbsp;|&nbsp; Remote, Canada &nbsp;|&nbsp; Jan 2021 – Present",
        st["jm"]
    ))
    for b in ss_bullets:
        story.append(Paragraph(f"• {b}", st["bul"]))
    story.append(Spacer(1, 6))

    # Cognizant
    story.append(Paragraph("QA Automation Engineer", st["jt"]))
    story.append(Paragraph(
        "Cognizant Technology Solutions &nbsp;|&nbsp; Toronto, ON &nbsp;|&nbsp; Jun 2017 – Dec 2020",
        st["jm"]
    ))
    for b in cog_bullets:
        story.append(Paragraph(f"• {b}", st["bul"]))
    story.append(Spacer(1, 6))

    # Infosys — fixed, never changes
    story.append(Paragraph("Software QA Engineer", st["jt"]))
    story.append(Paragraph(
        "Infosys Limited &nbsp;|&nbsp; Hyderabad, India &nbsp;|&nbsp; Aug 2015 – May 2017",
        st["jm"]
    ))
    for b in [
        "Built Selenium WebDriver frameworks using Java and JUnit for cross-browser web application testing",
        "Created test plans, test cases, and execution reports for functional, integration, and UAT testing phases in Agile sprints",
        "Performed SQL-based database testing and data validation for backend integrity verification",
    ]:
        story.append(Paragraph(f"• {b}", st["bul"]))

    # ── Education ───────────────────────────────────────────────────────────
    story.append(Paragraph("EDUCATION", st["sec"]))
    story.append(hr_accent())
    story.append(Paragraph("Bachelor of Technology – Computer Science &amp; Engineering", st["jt"]))
    story.append(Paragraph(
        "Jawaharlal Nehru Technological University, India &nbsp;|&nbsp; 2015",
        st["jm"]
    ))

    # ── Certifications ──────────────────────────────────────────────────────
    story.append(Paragraph("CERTIFICATIONS", st["sec"]))
    story.append(hr_accent())
    for c in [
        "ISTQB Certified Tester – Foundation Level (CTFL)",
        "Apache JMeter Performance Testing – Advanced",
        "Selenium WebDriver with Java – Advanced Automation",
        "AWS Cloud Practitioner (in progress)",
    ]:
        story.append(Paragraph(f"• {c}", st["bul"]))

    # ── Closing Note ────────────────────────────────────────────────────────
    story.append(Spacer(1, 6))
    story.append(hr_accent())
    story.append(Paragraph(note_text, st["note"]))

    doc.build(story)
    return output_path


# ── CLI entry point ─────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Generate a tailored PDF resume for Purna Sailesh.")
    parser.add_argument("--job-title",       required=True, help="Job title, e.g. 'Senior SDET'")
    parser.add_argument("--company",         required=True, help="Company name, e.g. 'BetMGM'")
    parser.add_argument("--summary",         required=True, help="Professional summary paragraph")
    parser.add_argument("--skills-json",     required=True, help='JSON array of [label, value] pairs')
    parser.add_argument("--ss-bullets-json", required=True, help='JSON array of State Street bullet strings')
    parser.add_argument("--cog-bullets-json",required=True, help='JSON array of Cognizant bullet strings')
    parser.add_argument("--note",            required=True, help="Closing note paragraph")
    parser.add_argument("--output-dir",      default=".", help="Output directory for the PDF")
    parser.add_argument("--filename",        default=None, help="Override output filename")
    args = parser.parse_args()

    skills_rows  = json.loads(args.skills_json)
    ss_bullets   = json.loads(args.ss_bullets_json)
    cog_bullets  = json.loads(args.cog_bullets_json)

    output_path = build_resume(
        job_title   = args.job_title,
        company     = args.company,
        summary     = args.summary,
        skills_rows = skills_rows,
        ss_bullets  = ss_bullets,
        cog_bullets = cog_bullets,
        note_text   = args.note,
        output_dir  = args.output_dir,
        filename    = args.filename,
    )

    print(f"Generated: {output_path}")


if __name__ == "__main__":
    main()
