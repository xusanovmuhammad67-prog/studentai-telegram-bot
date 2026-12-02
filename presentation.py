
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

NAVY = RGBColor(18, 32, 58)
BLUE = RGBColor(35, 91, 170)
LIGHT_BLUE = RGBColor(225, 237, 252)
WHITE = RGBColor(255, 255, 255)
DARK = RGBColor(35, 45, 60)
GRAY = RGBColor(110, 120, 135)


# =========================
# YORDAMCHI FUNKSIYALAR
# =========================

def add_background(slide, color=WHITE):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, 0,
        Inches(13.333),
        Inches(7.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()

    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)


def add_text(slide, text, x, y, w, h,
             size=20, color=DARK, bold=False,
             align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )

    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)

    p = tf.paragraphs[0]
    p.alignment = align

    run = p.add_run()
    run.text = str(text)
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color

    return box


def add_footer(slide, number):
    add_text(
        slide,
        "STUDENT AI",
        0.55, 7.08, 3, 0.25,
        size=10,
        color=GRAY,
        bold=True
    )

    add_text(
        slide,
        str(number),
        12.1, 7.05, 0.6, 0.3,
        size=11,
        color=GRAY,
        align=PP_ALIGN.RIGHT
    )


# =========================
# AI MAZMUN YARATISH
# =========================

def make_ai_content(topic):

    prompt = f"""
Sen professional taqdimot tayyorlovchisan.

Mavzu: {topic}

O'zbek tilida aynan 15 ta slayd uchun JSON yarat.

Faqat JSON qaytar. Markdown ishlatma.

Quyidagi tuzilishga amal qil:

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
    "Manba nomi"
  ]
}}

Talablar:
- Aynan 15 ta slayd bo'lsin.
- Birinchi slayd kirish haqida bo'lsin.
- Oxirgi slayd manbalar haqida bo'lsin.
- Har bir slaydda 3 ta qisqa fikr bo'lsin.
- Har bir fikr tushunarli va mazmunli bo'lsin.
- Ilmiy va rasmiy o'zbek tilidan foydalan.
- Takroriy fikrlar yozma.
- JSON sintaksisi to'g'ri bo'lsin.
- Javobni ixcham yoz.
"""

    for attempt in range(3):

        result = generate_text(prompt)

        if not result:
            logging.warning("AI bo'sh javob qaytardi.")
            continue

        result = str(result).strip()

        result = re.sub(
            r"^```(?:json)?\s*",
            "",
            result
        )

        result = re.sub(
            r"\s*```$",
            "",
            result
        )

        try:
            start = result.find("{")
            end = result.rfind("}") + 1

            if start == -1 or end <= start:
                raise ValueError("JSON topilmadi")

            data = json.loads(result[start:end])

            if not isinstance(data, dict):
                raise ValueError("JSON noto'g'ri")

            if not isinstance(data.get("slides"), list):
                raise ValueError("Slaydlar topilmadi")

            if len(data["slides"]) < 3:
                raise ValueError("Slaydlar soni yetarli emas")

            for slide in data["slides"]:
                if not isinstance(slide, dict):
                    raise ValueError("Slayd formati noto'g'ri")

                slide.setdefault("title", "Mavzu")
                slide.setdefault("points", [])
                slide.setdefault("conclusion", "")

            data.setdefault("title", topic)
            data.setdefault("subtitle", "")
            data.setdefault("sources", [])

            return data

        except (json.JSONDecodeError, ValueError) as error:

            logging.warning(
                "JSON xatosi. Urinish %s: %s",
                attempt + 1,
                error
            )

            prompt = f"""
Mavzu: {topic}

Oldingi JSON noto'g'ri bo'ldi.
Qaytadan aynan 15 ta slayd uchun to'g'ri JSON yarat.

Har bir slaydda:
- title
- points (3 ta fikr)
- conclusion

JSON to'liq va sintaksis jihatdan to'g'ri bo'lsin.
Faqat JSON qaytar.
"""

    raise ValueError(
        "AI to'g'ri JSON yarata olmadi. Qayta urinib ko'ring."
    )


# =========================
# MUQOVA SLAYDI
# =========================

def add_cover(prs, title, subtitle):

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, NAVY)

    # Dekorativ shakl
    circle = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(9.7), Inches(-1.0),
        Inches(4.5), Inches(4.5)
    )
    circle.fill.solid()
    circle.fill.fore_color.rgb = BLUE
    circle.line.fill.background()

    add_text(
        slide,
        "TAQDIMOT",
        0.9, 1.5, 5, 0.5,
        size=20,
        color=LIGHT_BLUE,
        bold=True
    )

    add_text(
        slide,
        title,
        0.9, 2.3, 11.2, 2.0,
        size=32,
        color=WHITE,
        bold=True
    )

    add_text(
        slide,
        subtitle,
        0.95, 4.5, 10.5, 1.0,
        size=18,
        color=LIGHT_BLUE
    )

    add_text(
        slide,
        "STUDENT AI",
        0.95, 6.6, 4, 0.4,
        size=14,
        color=WHITE,
        bold=True
    )


# =========================
# ASOSIY SLAYDLAR
# =========================

def add_content_slide(prs, item, number):

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)

    # Yuqori rangli chiziq
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, 0,
        Inches(13.333), Inches(0.18)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BLUE
    line.line.fill.background()

    title = item.get("title", "Mavzu")
    points = item.get("points", [])
    conclusion = item.get("conclusion", "")

    add_text(
        slide,
        title,
        0.65, 0.55, 12, 0.85,
        size=27,
        color=NAVY,
        bold=True
    )

    y = 1.8

    for point in points[:5]:

        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.75), Inches(y),
            Inches(11.8), Inches(0.85)
        )

        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BLUE
        box.line.fill.background()

        add_text(
            slide,
            "• " + str(point),
            1.0, y + 0.12, 11.2, 0.6,
            size=18,
            color=DARK
        )

        y += 1.05

    if conclusion:

        add_text(
            slide,
            "XULOSA",
            0.8, 6.2, 2, 0.35,
            size=13,
            color=BLUE,
            bold=True
        )

        add_text(
            slide,
            conclusion,
            2.0, 6.12, 10.2, 0.55,
            size=14,
            color=DARK
        )

    add_footer(slide, number)


# =========================
# MANBALAR SLAYDI
# =========================

def add_sources_slide(prs, sources):

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, NAVY)

    add_text(
        slide,
        "FOYDALANILGAN MANBALAR",
        0.8, 0.7, 11.8, 0.8,
        size=27,
        color=WHITE,
        bold=True
    )

    if not sources:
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
            size=17,
            color=LIGHT_BLUE
        )

        y += 0.8

    add_text(
        slide,
        "E'TIBORINGIZ UCHUN RAHMAT!",
        0.8, 6.4, 11.8, 0.55,
        size=22,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER
    )


# =========================
# POWERPOINT YARATISH
# =========================

def create_presentation(topic, filename="taqdimot.pptx"):

    logging.info("Taqdimot tayyorlanmoqda: %s", topic)

    data = make_ai_content(topic)

    prs = Presentation()

    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    title = data.get("title", topic)
    subtitle = data.get("subtitle", "")

    # 1-slayd: Muqova
    add_cover(prs, title, subtitle)

    slides = data.get("slides", [])

    # 2-14-slaydlar: Asosiy ma'lumotlar
    content_slides = slides[1:-1]

    for index, item in enumerate(content_slides, 2):
        add_content_slide(prs, item, index)

    # Oxirgi slayd: Manbalar
    add_sources_slide(
        prs,
        data.get("sources", [])
    )

    prs.save(filename)

    logging.info("Taqdimot saqlandi: %s", filename)

    return filename
