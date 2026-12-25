
import asyncio
import logging
import time

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, BufferedInputFile

from config import BOT_TOKEN, ADMIN_ID
from services.chat import generate_chat
from services.image import generate_image
from services.video import generate_video

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("creator_bot")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Temporary memory and generation cooldowns
history = {}
last_job = {}

COOLDOWN = 45
MAX_PROMPT = 1000


def allowed(user_id):
    now = time.monotonic()
    previous = last_job.get(user_id, 0)

    if now - previous < COOLDOWN:
        return False

    last_job[user_id] = now
    return True


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Welcome to AI Creator Bot!\n\n"
        "Commands:\n"
        "/chat - AI chat\n"
        "/image - Generate photo\n"
        "/video - Generate video\n"
        "/reset - Clear chat memory\n"
        "/myid - Your Telegram ID\n"
        "/admin - Admin panel\n\n"
        "Send a normal message to chat with AI."
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await start(message)


@dp.message(Command("myid"))
async def myid(message: Message):
    await message.answer(
        f"Your Telegram ID: {message.from_user.id}"
    )


@dp.message(Command("reset"))
async def reset(message: Message):
    history.pop(message.from_user.id, None)
    await message.answer("Chat memory cleared.")


@dp.message(Command("chat"))
async def chat_command(message: Message):
    prompt = message.text.partition(" ")[2].strip()
    await chat_handler(message, prompt)


async def chat_handler(message, prompt):
    if not prompt:
        await message.answer("Please enter a message.")
        return

    if len(prompt) > MAX_PROMPT:
        await message.answer("Your message is too long.")
        return

    uid = message.from_user.id
    messages = history.setdefault(uid, [])

    messages.append({
        "role": "user",
        "content": prompt
    })

    status = await message.answer("AI is thinking...")

    try:
        answer = await asyncio.to_thread(
            generate_chat, messages[-10:]
        )

        messages.append({
            "role": "assistant",
            "content": answer
        })

        history[uid] = messages[-10:]

        await status.edit_text(answer[:4000])

    except Exception:
        logger.exception("Chat generation failed")
        await status.edit_text(
            "Chat is temporarily unavailable. "
            "Please check your AI model configuration."
        )


@dp.message(Command("image"))
async def image_command(message: Message):
    prompt = message.text.partition(" ")[2].strip()

    if not prompt or len(prompt) > MAX_PROMPT:
        await message.answer(
            "Usage: /image A beautiful mountain landscape"
        )
        return

    uid = message.from_user.id

    if not allowed(uid):
        await message.answer("Please wait before generating again.")
        return

    status = await message.answer("Creating your AI photo...")

    try:
        data = await asyncio.to_thread(
            generate_image, prompt
        )

        photo = BufferedInputFile(
            data,
            filename="ai-photo.png"
        )

        await message.answer_photo(
            photo,
            caption="Your AI photo is ready!"
        )

        await status.delete()

    except Exception:
        logger.exception("Image generation failed")
        await status.edit_text(
            "Image generation failed. Check model availability "
            "and your inference credits."
        )


@dp.message(Command("video"))
async def video_command(message: Message):
    prompt = message.text.partition(" ")[2].strip()

    if not prompt or len(prompt) > MAX_PROMPT:
        await message.answer(
            "Usage: /video A cinematic ocean sunset"
        )
        return

    uid = message.from_user.id

    if not allowed(uid):
        await message.answer("Please wait before generating again.")
        return

    status = await message.answer(
        "Generating video. This may take several minutes..."
    )

    try:
        data = await asyncio.to_thread(
            generate_video, prompt
        )

        if len(data) > 49 * 1024 * 1024:
            raise ValueError("Video is too large for this upload.")

        video = BufferedInputFile(
            data,
            filename="ai-video.mp4"
        )

        await message.answer_video(
            video,
            caption="Your AI video is ready!"
        )

        await status.delete()

    except Exception:
        logger.exception("Video generation failed")
        await status.edit_text(
            "Video generation failed. Check your model, "
            "provider access and available credits."
        )


@dp.message(Command("admin"))
async def admin_command(message: Message):
    if not ADMIN_ID or message.from_user.id != ADMIN_ID:
        await message.answer("Access denied.")
        return

    await message.answer(
        "AI CREATOR ADMIN\n\n"
        f"Users in current session: {len(history)}\n"
        "Bot status: Running"
    )


@dp.message(F.text & ~F.text.startswith("/"))
async def normal_chat(message: Message):
    await chat_handler(message, message.text)


async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    logger.info("AI Creator Bot starting")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
