import io
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def generate_cv_pdf(cv_text: str, user=None) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=15*mm, bottomMargin=15*mm,
    )

    styles = getSampleStyleSheet()

    name_style = ParagraphStyle(
        'CVName', parent=styles['Title'],
        fontSize=22, leading=26, alignment=TA_CENTER,
        textColor=HexColor('#1e293b'), spaceAfter=4,
    )
    contact_style = ParagraphStyle(
        'CVContact', parent=styles['Normal'],
        fontSize=10, leading=14, alignment=TA_CENTER,
        textColor=HexColor('#64748b'), spaceAfter=12,
    )
    section_style = ParagraphStyle(
        'CVSection', parent=styles['Heading2'],
        fontSize=13, leading=16, spaceBefore=14, spaceAfter=6,
        textColor=HexColor('#1d4ed8'), borderWidth=0,
    )
    body_style = ParagraphStyle(
        'CVBody', parent=styles['Normal'],
        fontSize=10, leading=15, spaceAfter=4,
        textColor=HexColor('#334155'),
    )
    bullet_style = ParagraphStyle(
        'CVBullet', parent=body_style,
        leftIndent=12, bulletIndent=0,
        bulletFontSize=10, spaceAfter=3,
    )

    elements = []

    if user:
        elements.append(Paragraph(user.full_name or "Your Name", name_style))
        contact_parts = []
        if user.email:
            contact_parts.append(user.email)
        if user.phone:
            contact_parts.append(user.phone)
        if user.city and user.country:
            contact_parts.append(f"{user.city}, {user.country}")
        elif user.country:
            contact_parts.append(user.country)
        if user.linkedin_url:
            contact_parts.append(user.linkedin_url)
        if contact_parts:
            elements.append(Paragraph(" | ".join(contact_parts), contact_style))

        elements.append(HRFlowable(width="100%", thickness=1, color=HexColor('#e2e8f0'), spaceAfter=10))

    lines = cv_text.split('\n')
    section_keywords = [
        'summary', 'objective', 'profile', 'skills', 'experience',
        'education', 'certifications', 'languages', 'contact',
        'projects', 'achievements', 'awards', 'references', 'interests',
        'technical', 'professional', 'work history', 'qualifications',
    ]

    for line in lines:
        stripped = line.strip()
        if not stripped:
            elements.append(Spacer(1, 4))
            continue

        clean = re.sub(r'[#*_=\-]{2,}', '', stripped).strip()
        if not clean:
            continue

        is_section = False
        clean_lower = clean.lower().replace(':', '').strip()
        if (any(kw in clean_lower for kw in section_keywords) and len(clean) < 60) or \
           stripped.startswith('#') or stripped.startswith('**') or stripped.isupper():
            is_section = True

        if is_section:
            section_title = re.sub(r'^[#*\s]+', '', clean).strip().rstrip(':')
            elements.append(Spacer(1, 6))
            elements.append(Paragraph(section_title.upper(), section_style))
            elements.append(HRFlowable(width="100%", thickness=0.5, color=HexColor('#dbeafe'), spaceAfter=6))
        elif stripped.startswith(('-', '*', '•', '·')) or re.match(r'^\d+[\.\)]\s', stripped):
            bullet_text = re.sub(r'^[-*•·\d\.\)\s]+', '', stripped).strip()
            elements.append(Paragraph(f"• {_escape(bullet_text)}", bullet_style))
        else:
            elements.append(Paragraph(_escape(clean), body_style))

    doc.build(elements)
    return buffer.getvalue()


def _escape(text: str) -> str:
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
