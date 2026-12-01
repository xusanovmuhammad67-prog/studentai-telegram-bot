
import json
import re
import logging

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from gemini_ai import generate_text


# =========================
# DIZAYN SOZLAMALARI
# =========================

NAVY = RGBColor(17, 30, 55)
BLUE = RGBColor(35, 105, 190)
CYAN = RGBColor(50, 190, 205)
WHITE = RGBColor(255, 255, 255)
LIGHT = RGBColor(240, 245, 252)
DARK = RGBColor(35, 45, 60)
GREY = RGBColor(110, 125, 145)


def add_text(slide, text, x, y, w, h, size=20,
             color=DARK, bold=False, font="Arial"):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )

    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.08)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.05)

    paragraph = frame.paragraphs[0]
    paragraph.text = str(text)
    paragraph.font.name = font
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color

    return box


def add_background(slide, color=LIGHT):
    background = slide.background
    background.fill.solid()
    background.fill.fore_color.rgb = color


def add_decoration(slide, number):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(0.18), Inches(7.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = BLUE
    shape.line.fill.background()

    add_text(
        slide,
        f"{number:02d}",
        12.0, 7.0, 0.6, 0.3,
        12, GREY, True
    )


def make_ai_content(topic):
    prompt = f"""
Sen professional taqdimot muallifisan.

Mavzu: {topic}

Shu mavzu bo'yicha o'zbek tilida aynan 15 ta slayd
uchun mazmun tayyorla.

Faqat JSON formatida javob ber. Markdown ishlatma.

Quyidagi tuzilishga qat'iy rioya qil:

{{
  "title": "Taqdimotning umumiy sarlavhasi",
  "subtitle": "Qisqa izoh",
  "slides": [
    {{
      "title": "Slayd sarlavhasi",
      "points": [
        "Birinchi muhim fikr",
        "Ikkinchi muhim fikr",
        "Uchinchi muhim fikr",
        "To'rtinchi muhim fikr"
      ],
      "conclusion": "Slaydning qisqa xulosasi"
    }}
  ],
  "sources": [
    "Ishonchli manba nomi va havolasi"
  ]
}}

Talablar:
- 15 ta mazmunli slayd tayyorla.
- Birinchi slayd mavzu va sarlavha uchun.
- Oxirgi slayd foydalanilgan manbalar uchun.
- Qolgan slaydlarda mavzuni mantiqiy ketma-ketlikda yorit.
- Takroriy fikrlar bo'lmasin.
- Har bir slaydda 3-5 ta aniq fikr bo'lsin.
- Faktlarni o'ylab topma.
- Formulalar kerak bo'lsa, ularni to'g'ri yoz.
- Matnlar qisqa, tushunarli va ilmiy uslubda bo'lsin.
"""

    result = generate_text(prompt)

    if not result:
        raise ValueError("AI bo'sh javob qaytardi.")

    result = result.strip()
    result = re.sub(r"^```(?:json)?\s*", "", result)
    result = re.sub(r"\s*```$", "", result)

    data = json.loads(result)

    if not isinstance(data.get("slides"), list):
        raise ValueError("Slaydlar ro'yxati topilmadi.")

    if len(data["slides"]) < 3:
        raise ValueError("AI yetarli slayd yaratmadi.")

    return data


# =========================
# SARLAVHA SLAYDI
# =========================

def create_cover(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, NAVY)

    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.8), Inches(1.3),
        Inches(0.12), Inches(4.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = CYAN
    shape.line.fill.background()

    add_text(
        slide, "TAQDIMOT",
        1.3, 1.45, 5, 0.5,
        16, CYAN, True
    )

    add_text(
        slide, title,
        1.3, 2.1, 10.8, 2.0,
        34, WHITE, True
    )

    add_text(
        slide, subtitle,
        1.35, 4.4, 9.5, 1.0,
        19, LIGHT
    )

    add_text(
        slide, "AI Presentation | Talabalar",
        1.35, 6.65, 8, 0.4,
        13, CYAN
    )

    return slide


# =========================
# ODDIY MAZMUN SLAYDI
# =========================

def create_content_slide(prs, item, number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_decoration(slide, number)

    title = item.get("title", "Mavzu")
    points = item.get("points", [])
    conclusion = item.get("conclusion", "")

    add_text(
        slide, title,
        0.75, 0.45, 11.3, 0.85,
        27, NAVY, True
    )

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.8), Inches(1.42),
        Inches(1.2), Inches(0.06)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = CYAN
    line.line.fill.background()

    y = 1.8

    for point in points[:5]:
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.85), Inches(y),
            Inches(11.1), Inches(0.72)
        )

        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = RGBColor(220, 230, 242)

        add_text(
            slide, "●",
            1.05, y + 0.12, 0.35, 0.35,
            15, BLUE, True
        )

        add_text(
            slide, point,
            1.5, y + 0.09, 10.0, 0.5,
            16, DARK
        )

        y += 0.88

    if conclusion:
        conclusion_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.85), Inches(6.25),
            Inches(11.1), Inches(0.65)
        )

        conclusion_box.fill.solid()
        conclusion_box.fill.fore_color.rgb = NAVY
        conclusion_box.line.fill.background()

        add_text(
            slide, "XULOSA: " + conclusion,
            1.05, 6.34, 10.7, 0.45,
            13, WHITE, True
        )

    return slide


# =========================
# MANBALAR SLAYDI
# =========================

def create_sources_slide(prs, sources):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, NAVY)

    add_text(
        slide, "FOYDALANILGAN MANBALAR",
        0.8, 0.65, 11, 0.8,
        27, WHITE, True
    )

    y = 1.8

    for index, source in enumerate(sources[:8], 1):
        add_text(
            slide,
            f"{index}. {source}",
            1.0, y, 10.7, 0.65,
            16, LIGHT
        )
        y += 0.7

    add_text(
        slide, "E'tiboringiz uchun rahmat!",
        1.0, 6.5, 10.5, 0.5,
        20, CYAN, True
    )

    return slide


# =========================
# ASOSIY FUNKSIYA
# =========================

def create_presentation(topic, filename="taqdimot.pptx"):
    logging.info("Taqdimot tayyorlanmoqda: %s", topic)

    data = make_ai_content(topic)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    title = data.get("title", topic)
    subtitle = data.get("subtitle", "Mavzu bo'yicha taqdimot")

    create_cover(prs, title, subtitle)

    slides = data["slides"]

    for number, item in enumerate(slides[1:-1], start=2):
        create_content_slide(prs, item, number)

    create_sources_slide(prs, data.get("sources", []))

    prs.save(filename)

    logging.info("Taqdimot saqlandi: %s", filename)

    return filename
