
def make_ai_content(topic):
    prompt = f"""
Sen professional taqdimot muallifisan.

Mavzu: {topic}

O'zbek tilida aynan 15 ta slayd uchun JSON tayyorla.

Faqat to'g'ri JSON qaytar. Markdown va ``` ishlatma.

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
- Aynan 15 ta slayd.
- Birinchi slayd kirish, oxirgi slayd manbalar haqida.
- Har bir slaydda 3 ta qisqa fikr.
- Ilmiy, tushunarli o'zbek tili.
- Takroriy fikrlar bo'lmasin.
- JSON ichida ortiqcha qo'shtirnoq ishlatma.
- JSON to'liq yopilgan bo'lsin.
- Javobni qisqa va ixcham yoz.
"""

    for attempt in range(2):
        result = generate_text(prompt)

        if not result:
            continue

        result = result.strip()
        result = re.sub(r"^```(?:json)?\s*", "", result)
        result = re.sub(r"\s*```$", "", result)

        try:
            start = result.find("{")
            end = result.rfind("}") + 1

            if start == -1 or end <= start:
                raise ValueError("JSON topilmadi")

            data = json.loads(result[start:end])

            if not isinstance(data.get("slides"), list):
                raise ValueError("Slaydlar ro'yxati topilmadi")

            if len(data["slides"]) < 3:
                raise ValueError("Slaydlar yetarli emas")

            return data

        except (json.JSONDecodeError, ValueError) as error:
            logging.warning(
                "JSON xatosi, urinish %s: %s",
                attempt + 1, error
            )

            prompt = f"""
Oldingi javob JSON formatida xato bo'ldi.
Mavzu: {topic}

Qaytadan aynan 15 ta slayd uchun to'g'ri JSON yarat.
Har bir slaydda 3 ta qisqa fikr bo'lsin.
JSON sintaksisini tekshir.
Faqat JSON qaytar, boshqa matn yozma.
Tuzilma:
{{
"title": "Sarlavha",
"subtitle": "Izoh",
"slides": [
{{
"title": "Slayd",
"points": ["Fikr 1", "Fikr 2", "Fikr 3"],
"conclusion": "Xulosa"
}}
],
"sources": ["Manba"]
}}
"""

    raise ValueError(
        "AI ikki urinishda ham to'g'ri JSON yarata olmadi."
    )
