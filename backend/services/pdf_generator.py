import io
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch


def generate_security_pdf_report(
    scan_id: str,
    scan_type: str,
    submitted_content: str,
    analysis_data: Dict[str, Any]
) -> bytes:
    """
    Generates an official TrustShield AI cybersecurity analysis report in PDF format using ReportLab.
    Includes visual risk level badge, metrics breakdown, warning flags, and actionable guidance.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        textColor=colors.HexColor("#0a0e1a"),
        alignment=0,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#64748b"),
    )
    section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=10,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#334155"),
    )
    bullet_style = ParagraphStyle(
        "BulletDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1e293b"),
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3,
    )

    story = []

    # 1. Header Banner
    header_data = [
        [
            Paragraph("<b>TRUSTSHIELD AI</b><br/><font size='9' color='#3b82f6'>Next-Generation Cyber Threat & Anti-Fraud Engine</font>", title_style),
            Paragraph(f"<b>REPORT REF:</b> {scan_id}<br/><b>DATE:</b> {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}<br/><b>STATUS:</b> OFFICIAL AUDIT", subtitle_style)
        ]
    ]
    header_table = Table(header_data, colWidths=[3.8 * inch, 3.4 * inch])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(header_table)
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#3b82f6"), spaceBefore=0, spaceAfter=15))

    # 2. Risk Meter Box
    risk_score = analysis_data.get("risk_score", 0)
    risk_level = str(analysis_data.get("risk_level", "low")).upper()

    if risk_level == "HIGH":
        badge_bg = colors.HexColor("#fee2e2")
        badge_border = colors.HexColor("#ef4444")
        badge_text_color = "#b91c1c"
        verdict_text = "HIGH RISK DETECTED"
    elif risk_level == "MEDIUM":
        badge_bg = colors.HexColor("#fef3c7")
        badge_border = colors.HexColor("#f59e0b")
        badge_text_color = "#b45309"
        verdict_text = "SUSPICIOUS / ELEVATED CAUTION"
    else:
        badge_bg = colors.HexColor("#dcfce7")
        badge_border = colors.HexColor("#10b981")
        badge_text_color = "#15803d"
        verdict_text = "LOW RISK / NO AGGRESSIVE THREAT"

    risk_box_data = [
        [
            Paragraph(f"<font size='11' color='#64748b'><b>SCAN TYPE</b></font><br/><font size='13' color='#0f172a'><b>{scan_type.upper()}</b></font>", body_style),
            Paragraph(f"<font size='11' color='#64748b'><b>RISK EVALUATION</b></font><br/><font size='13' color='{badge_text_color}'><b>{verdict_text}</b></font>", body_style),
            Paragraph(f"<font size='11' color='#64748b'><b>THREAT SCORE</b></font><br/><font size='16' color='{badge_text_color}'><b>{risk_score} / 100</b></font>", body_style),
        ]
    ]
    risk_table = Table(risk_box_data, colWidths=[2.3 * inch, 3.2 * inch, 1.7 * inch])
    risk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), badge_bg),
        ('BOX', (0, 0), (-1, -1), 1.5, badge_border),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
    ]))
    story.append(risk_table)
    story.append(Spacer(1, 15))

    # 3. Submitted Content Summary
    story.append(Paragraph("1. Submitted Content for Examination", section_heading))
    clean_preview = submitted_content.strip()
    if len(clean_preview) > 400:
        clean_preview = clean_preview[:400] + " ... [TRUNCATED FOR REPORT]"
    # Escape xml entities for ReportLab Paragraph
    escaped_preview = clean_preview.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    content_data = [[Paragraph(f"<i>\"{escaped_preview}\"</i>", body_style)]]
    content_table = Table(content_data, colWidths=[7.2 * inch])
    content_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(content_table)
    story.append(Spacer(1, 12))

    # 4. Threat Indicators / Warning Signs
    story.append(Paragraph("2. Identified Threat Indicators & Red Flags", section_heading))
    threat_list: List[str] = (
        analysis_data.get("detected_threats")
        or analysis_data.get("flags")
        or [analysis_data.get("verdict", "Evaluated based on standard heuristics.")]
    )
    if isinstance(threat_list, list):
        for item in threat_list:
            escaped_item = str(item).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(f"• <b>{escaped_item}</b>", bullet_style))
    else:
        story.append(Paragraph(f"• {str(threat_list)}", bullet_style))

    story.append(Spacer(1, 12))

    # 5. Technical Explanation
    story.append(Paragraph("3. Technical Analysis & Narrative", section_heading))
    explanation = analysis_data.get("explanation", "Threat score generated based on multi-vector heuristic indicators.")
    escaped_explanation = explanation.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    story.append(Paragraph(escaped_explanation, body_style))
    story.append(Spacer(1, 12))

    # 6. Safety Recommendations
    story.append(Paragraph("4. Recommended Remediation & Action Steps", section_heading))
    recs: List[str] = analysis_data.get("recommendations", [
        "Never share OTPs, PINs, or confidential banking credentials with anyone.",
        "Contact the Cyber Helpline at 1930 immediately in case of financial debit."
    ])
    for rec in recs:
        escaped_rec = str(rec).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        story.append(Paragraph(f"✓ {escaped_rec}", bullet_style))

    story.append(Spacer(1, 20))

    # 7. Official Helpline & Cybercrime Notice Box
    helpline_data = [
        [
            Paragraph(
                "<b>NATIONAL CYBER CRIME HELPLINE: 1930</b><br/>"
                "If you have lost funds or experienced financial cyber fraud, dial <b>1930</b> immediately "
                "within the golden hour to freeze fraudulent bank transfers, and file an official FIR at "
                "<b>https://cybercrime.gov.in</b>.",
                ParagraphStyle("HelplineNotice", parent=styles["Normal"], fontSize=9.5, leading=13, textColor=colors.HexColor("#065f46"))
            )
        ]
    ]
    helpline_table = Table(helpline_data, colWidths=[7.2 * inch])
    helpline_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#ecfdf5")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#10b981")),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(helpline_table)
    story.append(Spacer(1, 12))

    # 8. Disclaimer Footer
    disclaimer_text = (
        "CONFIDENTIAL & PROBABILISTIC ADVISORY: TrustShield AI provides algorithmic security insights. "
        "Threat assessments are indicative. For legal proceedings, consult cyber law enforcement authorities."
    )
    story.append(Paragraph(disclaimer_text, ParagraphStyle("Disclaimer", parent=styles["Normal"], fontSize=8, leading=10, textColor=colors.HexColor("#94a3b8"), alignment=1)))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

