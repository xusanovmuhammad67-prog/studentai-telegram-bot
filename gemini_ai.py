
import os
import logging

from dotenv import load_dotenv
from google import genai

load_dotenv()

logger = logging.getLogger(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY topilmadi!")

client = genai.Client(api_key=API_KEY)


def generate_text(prompt):

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        result = response.text

        if not result:
            raise ValueError("Gemini bo'sh javob qaytardi!")

        return result.strip()

    except Exception:
        logger.exception("Gemini AI xatosi")
        raise
