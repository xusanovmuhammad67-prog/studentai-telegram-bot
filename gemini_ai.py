
import os
import logging
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

client = None

if GEMINI_API_KEY:
    try:
        client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(
                timeout=120000
            )
        )
        logger.info("Gemini AI mijoziga ulanish tayyor.")
    except Exception as error:
        logger.error("Gemini sozlashda xato: %s", error)


def generate_text(prompt: str) -> str:
    if not client:
        return "Gemini API kaliti topilmadi. .env faylini tekshiring."

    if not prompt or not prompt.strip():
        return "Iltimos, mavzu yoki savol kiriting."

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=2048
            )
        )

        if not response.text:
            return "AI javob yaratolmadi. Qayta urinib ko'ring."

        return response.text.strip()

    except Exception as error:
        logger.exception("Gemini so'rovida xatolik")

        return (
            "Kechirasiz, AI serverida vaqtinchalik muammo yuz berdi. "
            "Iltimos, birozdan keyin qayta urinib ko'ring."
        )
