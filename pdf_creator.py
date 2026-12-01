from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
from xml.sax.saxutils import escape


def create_pdf(topic, content, filename="talaba_materiali.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "MyTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        spaceAfter=20
    )

    body_style = ParagraphStyle(
        "MyBody",
        parent=styles["Normal"],
        fontSize=11,
        leading=17,
        spaceAfter=10
    )

    story = [
        Paragraph(escape(topic), title_style),
        Spacer(1, 10)
    ]

    for line in content.split("\n"):
        if line.strip():
            safe_line = escape(line).replace("  ", " &nbsp;")
            story.append(Paragraph(safe_line, body_style))
        else:
            story.append(Spacer(1, 8))

    doc.build(story)
    return filename