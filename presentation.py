
import json
import re
import logging

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from gemini_ai import generate_text


# =========================
# DIZAYN
# =========================

NAVY = RGBColor(17, 30, 55)
BLUE = RGBColor(35, 105, 190)
CYAN = RGBColor(50, 190, 205)
WHITE = RGBColor(255, 255, 255)
LIGHT = RGBColor(240, 245, 252)
DARK = RGBColor(35, 45, 60)
GREY = RGBColor(110, 125, 145)


# =========================
# MATN JOYLASHTIRISH
# =========================

def add_text(slide, text, x, y, w, h,
             size=20, color=DARK, bold=False,
             align=PP_ALIGN.LEFT):

    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )

    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.08)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.05)
    frame.margin_bottom = Inches(0.05)

    paragraph = frame.paragraphs[0]
    paragraph.alignment = align

    run = paragraph.add_run()
    run.text = str(text)
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color

    return box


# =========================
# FON
# =========================

def add_background(slide, color=LIGHT):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


# =========================
# DEKORATSIYA
# =========================

def add_decoration(slide, number):

    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(0.16), Inches(7.5)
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


# =========================
# AI JSON YARATISH
# =========================

def make_ai_content(topic):

    prompt = f"""
Sen professional taqdimot muallifisan.

Mavzu: {topic}

O'zbek tilida 13 ta mazmunli slayd uchun JSON yarat.

Faqat JSON qaytar. Markdown ishlatma.

Tuzilma:

{{
  "title": "Taqdimot sarlavhasi",
  "subtitle": "Qisqa izoh",
  "slides": [
    {{
      "title": "Slayd sarlavhasi",
      "points": [
        "Birinchi fikr",
        "Ikkinchi fikr",
        "Uchinchi fikr"
      ],
      "conclusion": "Qisqa xulosa"
    }}
  ],
  "sources": [
    "Manba nomi va havolasi"
  ]
}}

Talablar:
- Aynan 13 ta slayd yarat.
- Mavzuni mantiqiy ketma-ketlikda yorit.
- Har bir slaydda 3 ta aniq fikr bo'lsin.
- Har bir fikr qisqa va tushunarli bo'lsin.
- Ilmiy va rasmiy o'zbek tilidan foydalan.
- Takroriy ma'lumot yozma.
- Faktlarni o'ylab topma.
- JSON sintaksisini to'g'ri yoz.
- Javob ixcham bo'lsin.
"""

    for attempt in range(3):

        result = generate_text(prompt)

        if not result:
            logging.warning("AI bo'sh javob qaytardi.")
            continue

        result = str(result).strip()

        result = re.sub(
            r"^```(?:json)?\s*", "", result
        )

        result = re.sub(
            r"\s*```$", "", result
        )

        try:
            start = result.find("{")
            end = result.rfind("}") + 1

            if start == -1 or end <= start:
                raise ValueError("JSON topilmadi")

            data = json.loads(result[start:end])

            if not isinstance(data, dict):
                raise ValueError("JSON noto'g'ri")

            slides = data.get("slides")

            if not isinstance(slides, list):
                raise ValueError("Slaydlar ro'yxati topilmadi")

            if len(slides) < 13:
                raise ValueError("13 ta slayd yaratilmagan")

            for item in slides[:13]:

                if not isinstance(item, dict):
                    raise ValueError("Slayd formati noto'g'ri")

                if not isinstance(item.get("points"), list):
                    raise ValueError("Slayd fikrlari noto'g'ri")

                item.setdefault("title", "Mavzu")
                item.setdefault("conclusion", "")

            data.setdefault("title", topic)
            data.setdefault("subtitle", "")
            data.setdefault("sources", [])

            return data

        except (json.JSONDecodeError, ValueError) as error:

            logging.warning(
                "JSON xatosi, urinish %s: %s",
                attempt + 1,
                error
            )

            prompt = f"""
Mavzu: {topic}

Oldingi JSON noto'g'ri bo'ldi.
Qaytadan 13 ta slayd uchun to'g'ri JSON yarat.

Har bir slaydda title, points va conclusion bo'lsin.
Faqat JSON qaytar.
JSON to'liq yopilgan bo'lsin.
"""

    raise ValueError(
        "AI 3 urinishda ham to'g'ri JSON yarata olmadi."
    )


# =========================
# MUQOVA
# =========================

def create_cover(prs, title, subtitle):

    slide = prs.slides.add_slide(
        prs.slide_layouts[6]
    )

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
        slide,
        "AI Presentation | Talabalar",
        1.35, 6.65, 8, 0.4,
        13, CYAN
    )

    return slide


# =========================
# ASOSIY SLAYD
# =========================

def create_content_slide(prs, item, number):

    slide = prs.slides.add_slide(
        prs.slide_layouts[6]
    )

    add_background(slide)
    add_decoration(slide, number)

    title = item.get("title", "Mavzu")
    points = item.get("points", [])
    conclusion = item.get("conclusion", "")

    add_text(
        slide,
        title,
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
            Inches(11.6), Inches(0.85)
        )

        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = LIGHT

        add_text(
            slide,
            "• " + str(point),
            1.1, y + 0.12, 11.0, 0.6,
            18, DARK
        )

        y += 1.0

    if conclusion:

        add_text(
            slide,
            "XULOSA:",
            0.9, 6.65, 1.5, 0.3,
            12, BLUE, True
        )

        add_text(
            slide,
            conclusion,
            2.3, 6.55, 9.5, 0.45,
            12, DARK
        )

    return slide


# =========================
# MANBALAR
# =========================

def create_sources_slide(prs, sources):

    slide = prs.slides.add_slide(
        prs.slide_layouts[6]
    )

    add_background(slide, NAVY)

    add_text(
        slide,
        "FOYDALANILGAN MANBALAR",
        0.8, 0.7, 11.8, 0.8,
        27, WHITE, True
    )

    if not isinstance(sources, list) or not sources:
        sources = [
            "Mavzuga oid ilmiy adabiyotlar",
            "Rasmiy internet manbalari",
            "O'quv qo'llanmalar"
        ]

    y = 1.9

    for index, source in enumerate(sources[:10], 1):

        add_text(
            slide,
            f"{index}. {source}",
            1.0, y, 11.2, 0.65,
            17, LIGHT
        )

        y += 0.8

    add_text(
        slide,
        "E'TIBORINGIZ UCHUN RAHMAT!",
        0.8, 6.4, 11.8, 0.55,
        22, WHITE, True,
        PP_ALIGN.CENTER
    )

    return slide


# =========================
# POWERPOINT YARATISH
# =========================

def create_presentation(topic, filename="taqdimot.pptx"):

    logging.info(
        "Taqdimot tayyorlanmoqda: %s",
        topic
    )

    data = make_ai_content(topic)

    prs = Presentation()

    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1-slayd: Muqova
    create_cover(
        prs,
        data.get("title", topic),
        data.get("subtitle", "")
    )

    # 2-14-slaydlar: Asosiy ma'lumotlar
    for index, item in enumerate(data["slides"][:13], 2):

        create_content_slide(
            prs,
            item,
            index
        )

    # 15-slayd: Manbalar
    create_sources_slide(
        prs,
        data.get("sources", [])
    )

    prs.save(filename)

    logging.info(
        "PowerPoint muvaffaqiyatli saqlandi: %s",
        filename
    )

    return filename
