import io
from datetime import datetime
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], textColor=colors.HexColor("#4f46e5")))
    return styles


def _paragraphs_from_list(items: list[Any], styles) -> list:
    elements = []
    for item in items:
        if isinstance(item, dict):
            text = " | ".join(f"{key}: {value}" for key, value in item.items())
        else:
            text = str(item)
        elements.append(Paragraph(f"• {text}", styles["Normal"]))
    return elements


def generate_analysis_report(analysis: dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=48, leftMargin=48, topMargin=48, bottomMargin=48)
    styles = _build_styles()
    story = [
        Paragraph("PlacementAI - Resume Analysis Report", styles["Title"]),
        Spacer(1, 0.2 * inch),
        Paragraph(f"Company: {analysis.get('company', 'N/A')}", styles["Normal"]),
        Paragraph(f"Role: {analysis.get('role', 'N/A')}", styles["Normal"]),
        Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles["Normal"]),
        Spacer(1, 0.2 * inch),
        Paragraph("Scores", styles["Section"]),
        Paragraph(f"Resume Match Score: {analysis.get('resume_match_score', 0)}%", styles["Normal"]),
        Paragraph(f"ATS Compatibility: {analysis.get('ats_score', 0)}%", styles["Normal"]),
        Paragraph(f"Resume Strength: {analysis.get('resume_strength', 'N/A')}", styles["Normal"]),
        Spacer(1, 0.15 * inch),
        Paragraph("Skills Present", styles["Section"]),
    ]
    story.extend(_paragraphs_from_list(analysis.get("skills_present", []), styles))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("Skills Missing", styles["Section"]))
    story.extend(_paragraphs_from_list(analysis.get("skills_missing", []), styles))
    doc.build(story)
    buffer.seek(0)
    return buffer.read()


def generate_roadmap_report(roadmap: list[dict[str, Any]]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = _build_styles()
    story = [Paragraph("PlacementAI - Learning Roadmap", styles["Title"]), Spacer(1, 0.2 * inch)]
    for item in roadmap:
        story.append(Paragraph(item.get("skill", "Skill"), styles["Section"]))
        story.append(Paragraph(f"Difficulty: {item.get('difficulty', 'N/A')}", styles["Normal"]))
        story.append(Paragraph(f"Estimated Time: {item.get('estimated_time', 'N/A')}", styles["Normal"]))
        story.append(Paragraph("Resources:", styles["Normal"]))
        story.extend(_paragraphs_from_list(item.get("resources", []), styles))
        story.append(Spacer(1, 0.15 * inch))
    doc.build(story)
    buffer.seek(0)
    return buffer.read()


def generate_improvements_report(improvements: dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = _build_styles()
    story = [Paragraph("PlacementAI - Resume Improvement Suggestions", styles["Title"]), Spacer(1, 0.2 * inch)]

    sections = [
        ("Weak Summary", [improvements.get("weak_summary", "")]),
        ("Better Summary", [improvements.get("better_summary", "")]),
        ("Project Rewrites", improvements.get("project_rewrites", [])),
        ("Experience Rewrites", improvements.get("experience_rewrites", [])),
        ("Bullet Improvements", improvements.get("bullet_improvements", [])),
        ("Suggested Action Verbs", improvements.get("action_verbs", [])),
        ("Missing Achievements", improvements.get("missing_achievements", [])),
    ]
    for title, items in sections:
        story.append(Paragraph(title, styles["Section"]))
        story.extend(_paragraphs_from_list(items, styles))
        story.append(Spacer(1, 0.1 * inch))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
