
import os
import re
import asyncio
import logging
import secrets
from pathlib import Path

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile, Update
from dotenv import load_dotenv

from gemini_ai import generate_text
from pdf_creator import create_pdf, create_presentation


load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
BASE_DIR = Path(__file__).resolve().parent

if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN topilmadi!")

if not WEBHOOK_SECRET:
    raise ValueError("WEBHOOK_SECRET topilmadi!")

bot = Bot(token=TOKEN)
dp = Dispatcher()

WEBHOOK_PATH = "/telegram-webhook"


def detect_intent(text):
    t = text.lower().strip()

    if re.search(r"\b(pdf|пдф)\b", t):
        return "pdf"

    if re.search(
        r"\b(slayd|slaydlar|taqdimot|prezentatsiya|powerpoint|ppt|pptx)\b",
        t
    ):
        return "ppt"

    return "chat"


def extract_topic(text):
    topic = text.strip()

    patterns = [
        r"\b(pdf|пдф|powerpoint|pptx|ppt)\b",
        r"\b(slaydlar|slayd|taqdimot|prezentatsiya)\b",
        r"\b(qilib ber|qilib|tayyorlab ber|tayyorla|tayyorlab|yaratib ber|yarat|yasab ber)\b",
        r"\b(menga|iltimos|kerak)\b"
    ]

    for pattern in patterns:
        topic = re.sub(pattern, " ", topic, flags=re.IGNORECASE)

    return re.sub(r"\s+", " ", topic).strip(" .,!?-")


async def remove_waiting(message):
    try:
        await message.delete()
    except Exception:
        pass


async def send_long_message(message, text):
    text = str(text)

    for start in range(0, len(text), 4000):
        await message.answer(text[start:start + 4000])


async def send_presentation(message, topic, waiting):

    filename = BASE_DIR / (
        f"presentation_{message.from_user.id}_"
        f"{secrets.token_hex(5)}.pptx"
    )

    try:
        await asyncio.to_thread(
            create_presentation,
            topic,
            str(filename)
        )

        if not filename.exists():
            raise FileNotFoundError("PPTX fayli yaratilmadi!")

        await message.answer_document(
            FSInputFile(str(filename)),
            caption=f"✅ {topic} mavzusidagi taqdimot tayyor!"
        )

    except Exception:
        logger.exception("PowerPoint yaratish xatosi")
        await message.answer(
            "❌ Taqdimot yaratishda xatolik yuz berdi."
        )

    finally:
        await remove_waiting(waiting)

        try:
            if filename.exists():
                filename.unlink()
        except Exception:
            logger.exception("PPTX faylini o'chirish xatosi")


async def send_pdf(message, topic, waiting):

    filename = BASE_DIR / (
        f"document_{message.from_user.id}_"
        f"{secrets.token_hex(5)}.pdf"
    )

    try:
        prompt = f"""
Sen professional ilmiy matn muallifisan.

Mavzu: {topic}

O'zbek tilida batafsil va mazmunli material yoz.

Talablar:
- Kirish qismini yoz.
- Mavzuni bo'limlarga ajrat.
- Asosiy ma'lumotlarni tushuntir.
- Muhim faktlarni keltir.
- Xulosa yoz.
- Ilmiy va rasmiy o'zbek tilidan foydalan.
- Faktlarni o'ylab topma.
"""

        text = await asyncio.to_thread(
            generate_text,
            prompt
        )

        if not text:
            raise ValueError("AI matn yaratmadi!")

        await asyncio.to_thread(
            create_pdf,
            text,
            str(filename)
        )

        if not filename.exists():
            raise FileNotFoundError("PDF fayli yaratilmadi!")

        await message.answer_document(
            FSInputFile(str(filename)),
            caption=f"✅ {topic} mavzusidagi PDF tayyor!"
        )

    except Exception:
        logger.exception("PDF yaratish xatosi")
        await message.answer(
            "❌ PDF yaratishda xatolik yuz berdi."
        )

    finally:
        await remove_waiting(waiting)

        try:
            if filename.exists():
                filename.unlink()
        except Exception:
            logger.exception("PDF faylini o'chirish xatosi")


@dp.message(CommandStart())
async def start_handler(message: Message):

    await message.answer(
        "👋 Assalomu alaykum!\n\n"
        "Men Student AI botman.\n\n"
        "📄 PDF yaratish:\n"
        "O'zbekiston tarixi haqida PDF qilib ber.\n\n"
        "📊 Slayd yaratish:\n"
        "Amir Temur haqida slayd tayyorla.\n\n"
        "🤖 Oddiy savol:\n"
        "Istalgan savolingizni yozing.\n\n"
        "Sizga yordam berishga tayyorman!"
    )


@dp.message(F.text)
async def message_handler(message: Message):

    user_text = message.text.strip()

    if not user_text:
        return

    intent = detect_intent(user_text)

    if intent in ("pdf", "ppt"):

        topic = extract_topic(user_text)

        if len(topic) < 2:
            await message.answer(
                "Qaysi mavzuda tayyorlay? Mavzuni yozing."
            )
            return

        waiting = await message.answer(
            "⏳ Faylingiz tayyorlanmoqda. Iltimos, kuting..."
        )

        if intent == "pdf":
            await send_pdf(message, topic, waiting)
        else:
            await send_presentation(message, topic, waiting)

        return

    waiting = await message.answer(
        "⏳ Javob tayyorlanmoqda..."
    )

    try:
        answer = await asyncio.to_thread(
            generate_text,
            user_text
        )

        await remove_waiting(waiting)

        if answer:
            await send_long_message(message, answer)
        else:
            await message.answer("Javob topilmadi.")

    except Exception:
        logger.exception("AI javob xatosi")
        await remove_waiting(waiting)
        await message.answer(
            "❌ Javob tayyorlashda xatolik yuz berdi."
        )


async def health_check(request):
    return web.Response(text="Student AI Bot ishlayapti!")


async def telegram_webhook(request):

    secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token"
    )

    if secret != WEBHOOK_SECRET:
        return web.Response(status=403, text="Forbidden")

    try:
        data = await request.json()

        update = Update.model_validate(
            data,
            context={"bot": bot}
        )

        await dp.feed_update(bot, update)

        return web.Response(text="OK")

    except Exception:
        logger.exception("Webhook xatosi")
        return web.Response(status=500, text="Error")


async def on_startup(app):

    hostname = os.getenv("RENDER_EXTERNAL_HOSTNAME")

    if not hostname:
        raise RuntimeError(
            "RENDER_EXTERNAL_HOSTNAME topilmadi!"
        )

    webhook_url = f"https://{hostname}{WEBHOOK_PATH}"

    await bot.set_webhook(
        url=webhook_url,
        secret_token=WEBHOOK_SECRET,
        allowed_updates=dp.resolve_used_update_types()
    )

    logger.info("Webhook muvaffaqiyatli ulandi!")


async def on_shutdown(app):

    try:
        await bot.delete_webhook()
    except Exception:
        logger.exception("Webhookni o'chirish xatosi")

    await bot.session.close()


def main():

    app = web.Application()

    app.router.add_get("/", health_check)
    app.router.add_post(WEBHOOK_PATH, telegram_webhook)

    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)

    port = int(os.getenv("PORT", "10000"))

    web.run_app(
        app,
        host="0.0.0.0",
        port=port
    )


if __name__ == "__main__":
    main()
