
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
from pdf_creator import create_pdf
from presentation import create_presentation


# =========================
# SOZLAMALAR
# =========================

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN topilmadi!")

bot = Bot(token=TOKEN)
dp = Dispatcher()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

WEBHOOK_PATH = "/telegram-webhook"
WEBHOOK_SECRET = secrets.token_urlsafe(32)

BASE_DIR = Path(__file__).resolve().parent


# =========================
# MATN TURINI ANIQLASH
# =========================

def detect_intent(text):
    t = text.lower().replace("’", "'").replace("‘", "'").strip()

    # Oddiy savollarni fayl yaratish deb qabul qilmaslik
    question_words = ["nima", "degani", "qanday", "farqi", "tushuntir"]
    if any(word in t.split() for word in question_words):
        return "chat"

    pdf_words = ["pdf", "пдф"]
    ppt_words = [
        "slayd", "slaydlar", "taqdimot",
        "prezentatsiya", "powerpoint", "ppt", "pptx"
    ]

    action_words = [
        "qilib ber", "tayyorla", "tayyorlab ber",
        "yarat", "yasab ber", "kerak", "qil"
    ]

    has_action = any(word in t for word in action_words)

    if any(word in t for word in pdf_words):
        if has_action or t in pdf_words:
            return "pdf"

    if any(word in t for word in ppt_words):
        if has_action or t in ppt_words:
            return "ppt"

    return "chat"


# =========================
# MAVZUNI AJRATISH
# =========================

def extract_topic(text):
    topic = text.strip()

    patterns = [
        r"pdf qilib ber",
        r"pdf tayyorla",
        r"pdf tayyorlab ber",
        r"pdf yarat",
        r"pdf qilib",
        r"slayd qilib ber",
        r"slayd tayyorla",
        r"slayd tayyorlab ber",
        r"taqdimot qilib ber",
        r"taqdimot tayyorla",
        r"taqdimot tayyorlab ber",
        r"prezentatsiya qilib ber",
        r"prezentatsiya tayyorla",
        r"powerpoint",
        r"slaydlar",
        r"slayd",
        r"taqdimot",
        r"prezentatsiya",
        r"\bpptx?\b",
        r"\bpdf\b",
        r"menga",
        r"kerak",
        r"iltimos",
        r"haqida",
        r"bo'yicha",
        r"bo‘yicha"
    ]

    for pattern in patterns:
        topic = re.sub(pattern, " ", topic, flags=re.IGNORECASE)

    topic = re.sub(r"\s+", " ", topic).strip(" .,!?-")

    return topic


# =========================
# KUTISH XABARI
# =========================

async def remove_waiting(message):
    try:
        await message.delete()
    except Exception:
        pass


# =========================
# SLAYD YARATISH
# =========================

async def send_presentation(message, topic, waiting):
    filename = BASE_DIR / f"presentation_{message.from_user.id}.pptx"

    try:
        await asyncio.to_thread(
            create_presentation,
            topic,
            str(filename)
        )

        if not filename.exists():
            raise FileNotFoundError("Slayd fayli yaratilmadi.")

        await message.answer_document(
            FSInputFile(str(filename)),
            caption=f"✅ «{topic}» mavzusida taqdimot tayyor!"
        )

    except Exception:
        logger.exception("Slayd yaratishda xatolik")
        await message.answer(
            "❌ Slayd yaratishda xatolik yuz berdi. "
            "Iltimos, qayta urinib ko‘ring."
        )

    finally:
        await remove_waiting(waiting)
        if filename.exists():
            filename.unlink()


# =========================
# PDF YARATISH
# =========================

async def send_pdf(message, topic, waiting):
    filename = BASE_DIR / f"document_{message.from_user.id}.pdf"

    try:
        text = await asyncio.to_thread(generate_text, topic)

        if not text:
            raise ValueError("Matn yaratilmadi.")

        await asyncio.to_thread(
            create_pdf,
            text,
            str(filename)
        )

        if not filename.exists():
            raise FileNotFoundError("PDF fayli yaratilmadi.")

        await message.answer_document(
            FSInputFile(str(filename)),
            caption=f"✅ «{topic}» mavzusida PDF tayyor!"
        )

    except Exception:
        logger.exception("PDF yaratishda xatolik")
        await message.answer(
            "❌ PDF yaratishda xatolik yuz berdi. "
            "Iltimos, qayta urinib ko‘ring."
        )

    finally:
        await remove_waiting(waiting)
        if filename.exists():
            filename.unlink()


# =========================
# START
# =========================

@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "👋 Assalomu alaykum!\n\n"
        "Men Student AI botman.\n\n"
        "📄 PDF yaratish uchun:\n"
        "Masalan: O‘zbekiston tarixi haqida PDF qilib ber.\n\n"
        "📊 Slayd yaratish uchun:\n"
        "Masalan: Amir Temur haqida slayd tayyorla.\n\n"
        "🤖 Oddiy savollaringizga ham javob beraman.\n\n"
        "Buyruq yozishingiz shart emas!"
    )


# =========================
# BARCHA XABARLARNI QABUL QILISH
# =========================

@dp.message(F.text)
async def message_handler(message: Message):
    user_text = message.text.strip()

    if not user_text:
        return

    intent = detect_intent(user_text)

    if intent in ["pdf", "ppt"]:
        topic = extract_topic(user_text)

        if not topic:
            await message.answer(
                "Qaysi mavzuda tayyorlay? Mavzuni yozib yuboring."
            )
            return

        waiting = await message.answer(
            "⏳ Faylingiz tayyorlanmoqda..."
        )

        if intent == "pdf":
            await send_pdf(message, topic, waiting)

        elif intent == "ppt":
            await send_presentation(message, topic, waiting)

        return

    # Oddiy savollarga Gemini javobi
    waiting = await message.answer("⏳ Javob tayyorlanmoqda...")

    try:
        answer = await asyncio.to_thread(generate_text, user_text)

        await remove_waiting(waiting)

        if answer:
            await message.answer(answer)
        else:
            await message.answer("Javob tayyorlashning imkoni bo‘lmadi.")

    except Exception:
        logger.exception("Gemini javobida xatolik")
        await remove_waiting(waiting)
        await message.answer(
            "❌ Javob tayyorlashda xatolik yuz berdi."
        )


# =========================
# WEBHOOK VA SERVER
# =========================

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
        logger.exception("Webhook xatoligi")
        return web.Response(status=500, text="Error")


async def on_startup(app):
    hostname = os.getenv("RENDER_EXTERNAL_HOSTNAME")

    if not hostname:
        raise RuntimeError(
            "RENDER_EXTERNAL_HOSTNAME topilmadi. "
            "Bot Render serverida ishga tushirilishi kerak."
        )

    webhook_url = f"https://{hostname}{WEBHOOK_PATH}"

    await bot.set_webhook(
        url=webhook_url,
        secret_token=WEBHOOK_SECRET,
        allowed_updates=dp.resolve_used_update_types()
    )

    logger.info("Telegram webhook muvaffaqiyatli ulandi.")


async def on_shutdown(app):
    await bot.delete_webhook()
    await bot.session.close()


def main():
    app = web.Application()

    app.router.add_get("/", health_check)
    app.router.add_post(WEBHOOK_PATH, telegram_webhook)

    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)

    port = int(os.getenv("PORT", 10000))

    web.run_app(
        app,
        host="0.0.0.0",
        port=port
    )


if __name__ == "__main__":
    main()
