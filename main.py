
import os
import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile
from dotenv import load_dotenv

from gemini_ai import generate_text
from pdf_creator import create_pdf
from presentation import create_presentation

load_dotenv()
logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    raise ValueError("Telegram bot token topilmadi!")

bot = Bot(token=TOKEN)
dp = Dispatcher()


def detect_intent(text):
    t = text.lower().replace("’", "'").replace("‘", "'")

    ppt_words = [
        "taqdimot", "prezentatsiya", "slayd",
        "powerpoint", "ppt", "slaydli"
    ]

    pdf_words = [
        "pdf qilib", "pdf tayyorla", "pdf yarat",
        "pdf format", "pdf fayl", "pdf kerak"
    ]

    if any(word in t for word in pdf_words):
        return "pdf"

    if any(word in t for word in ppt_words):
        return "ppt"

    return "chat"


async def remove_waiting(waiting):
    try:
        await waiting.delete()
    except Exception:
        logging.exception("Kutish xabarini o'chirishda xatolik")


async def send_presentation(message, topic):
    filename = f"taqdimot_{message.from_user.id}.pptx"

    waiting = await message.answer(
        "⏳ Mavzu tahlil qilinmoqda. PowerPoint tayyorlanmoqda..."
    )

    try:
        await asyncio.to_thread(
            create_presentation, topic, filename
        )

        await message.answer_document(
            FSInputFile(filename),
            caption=f"📊 {topic} mavzusidagi taqdimot tayyor!"
        )

        await remove_waiting(waiting)

    except Exception:
        logging.exception("PowerPoint yaratishda xatolik")
        await waiting.edit_text(
            "❌ Taqdimot yaratishda xatolik yuz berdi."
        )

    finally:
        if os.path.exists(filename):
            os.remove(filename)


async def send_pdf(message, topic):
    filename = f"material_{message.from_user.id}.pdf"

    waiting = await message.answer(
        "⏳ PDF hujjat tayyorlanmoqda..."
    )

    try:
        content = await asyncio.to_thread(
            generate_text,
            f"{topic} mavzusida o'zbek tilida batafsil va tartibli material yoz."
        )

        if not content or content.startswith("Kechirasiz"):
            await waiting.edit_text(
                content or "AI javob yaratolmadi."
            )
            return

        await asyncio.to_thread(
            create_pdf, topic, content, filename
        )

        await message.answer_document(
            FSInputFile(filename),
            caption=f"📄 {topic} mavzusidagi PDF tayyor!"
        )

        await remove_waiting(waiting)

    except Exception:
        logging.exception("PDF yaratishda xatolik")
        await waiting.edit_text(
            "❌ PDF yaratishda xatolik yuz berdi."
        )

    finally:
        if os.path.exists(filename):
            os.remove(filename)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Assalomu alaykum! 👋\n\n"
        "Men talabalar uchun AI yordamchiman.\n\n"
        "Menga oddiy savol bering — javob beraman.\n"
        "Taqdimot kerak bo'lsa, taqdimot deb yozing.\n"
        "PDF kerak bo'lsa, PDF deb yozing.\n\n"
        "Misollar:\n"
        "• Sun'iy intellekt nima?\n"
        "• Shu mavzuda 15 slaydli taqdimot kerak.\n"
        "• O'zbekiston tarixi haqida PDF tayyorla."
    )


@dp.message(Command("ppt"))
async def ppt_command(message: Message):
    parts = message.text.split(maxsplit=1)

    if len(parts) < 2:
        await message.answer(
            "Mavzuni yozing: /ppt Sun'iy intellekt"
        )
        return

    await send_presentation(message, parts[1].strip())


@dp.message(Command("pdf"))
async def pdf_command(message: Message):
    parts = message.text.split(maxsplit=1)

    if len(parts) < 2:
        await message.answer(
            "Mavzuni yozing: /pdf O'zbekiston tarixi"
        )
        return

    await send_pdf(message, parts[1].strip())


@dp.message(F.text)
async def handle_message(message: Message):
    text = message.text.strip()
    intent = detect_intent(text)

    if intent == "ppt":
        topic = text

        for word in [
            "taqdimot", "prezentatsiya",
            "slaydli", "powerpoint", "ppt"
        ]:
            topic = topic.replace(word, "")
            topic = topic.replace(word.capitalize(), "")

        topic = topic.strip(" ,.!?")

        if not topic:
            await message.answer(
                "Qaysi mavzuda taqdimot kerak?"
            )
            return

        await send_presentation(message, topic)

    elif intent == "pdf":
        topic = text
        topic = topic.replace("PDF", "")
        topic = topic.replace("pdf", "")
        topic = topic.replace("qilib ber", "")
        topic = topic.strip(" ,.!?")

        if not topic:
            await message.answer(
                "Qaysi mavzuda PDF kerak?"
            )
            return

        await send_pdf(message, topic)

    else:
        waiting = await message.answer(
            "⏳ Javob tayyorlanmoqda..."
        )

        try:
            result = await asyncio.to_thread(
                generate_text, text
            )

            # Avval AI javobi yuboriladi
            await message.answer(result)

            # Keyin kutish xabari avtomatik o'chiriladi
            await remove_waiting(waiting)

        except Exception:
            logging.exception("AI javobida xatolik")
            await waiting.edit_text(
                "❌ Javob tayyorlashda xatolik yuz berdi."
            )


async def main():
    print("Telegram bot ishga tushmoqda...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
