import asyncio
import logging
import os
import secrets
import time
from contextlib import suppress

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError
from telegram.ext import (Application, CallbackQueryHandler, CommandHandler,
                          MessageHandler, filters)

from bot.runtime import MAX_BYTES, MAX_SECONDS, STATE, Limiter, feedback, transcribe
from engine.answer import UNAVAILABLE, ask
from engine.events import event
from engine.retrieve import collection, random_passage, warmup

HELP = """🙏 Radha Soami Ji!
Ask a question about the books in Hindi, English or Hinglish.
आप लिखकर या आवाज़ में प्रश्न पूछ सकते हैं।
• गुरू का क्या महत्व है?
• What is the purpose of human birth?
Send up to 60 seconds of audio or use /random for a passage.
Voice is transcribed locally. Questions and retrieved excerpts are sent to Groq.
Please avoid personal details."""


class UpdateQueue(asyncio.Queue):
    """Limit outstanding polling updates until PTB signals task_done, even after get."""

    def __init__(self, capacity=32):
        super().__init__(maxsize=capacity)
        self.slots = asyncio.BoundedSemaphore(capacity)

    async def put(self, item):
        await self.slots.acquire()
        try:
            super().put_nowait(item)
        except BaseException:
            self.slots.release()
            raise

    def put_nowait(self, item):
        raise RuntimeError("Use await put so outstanding updates stay bounded")

    def task_done(self):
        super().task_done()
        self.slots.release()


async def send(message, text, markup=None):
    # At most two UTF-16 units per Python character, including emoji.
    for start in range(0, len(text), 2000):
        end = start + 2000
        await message.reply_text(text[start:end], disable_web_page_preview=True,
                                 reply_markup=markup if end >= len(text) else None)


def format_response(result):
    if not result["found"]:
        return result["answer"], None
    uid = secrets.token_hex(16)
    buttons = [InlineKeyboardButton(label, callback_data=f"vote:{uid}:{value}")
               for label, value in [("👍 Helpful", 1), ("👎 Not helpful", 0)]]
    return (result["answer"] + "\n\nSources\n" + result["references"],
            InlineKeyboardMarkup([buttons]))


def titles():
    rows = collection().get(include=["metadatas"])["metadatas"]
    return "\n".join(sorted({item["book"] for item in rows}))


async def handle(update, context):
    state = context.bot_data
    message = update.effective_message
    user = update.effective_user
    if not message or not user:
        return
    if not state["users"].allow(user.id) or not state["global_limit"].allow(0):
        event("limited")
        if update.callback_query:
            await update.callback_query.answer("Please wait a minute.")
        elif state["warnings"].allow(user.id):
            await message.reply_text("Please wait a minute before trying again.")
        return
    if update.callback_query:
        callback = update.callback_query
        await callback.answer()
        _, uid, value = callback.data.split(":")
        await asyncio.to_thread(feedback, uid, value == "1")
        await callback.edit_message_reply_markup(reply_markup=None)
        await message.reply_text("🙏 Thank you for your feedback!")
        return
    command = (message.text or "").partition(" ")[0].partition("@")[0].lower()
    if command in ("/start", "/help"):
        await send(message, HELP + ("\n\n📚\n" + state["titles"] if command == "/start" else ""))
        return
    if command == "/random":
        await send(message, await asyncio.to_thread(random_passage))
        return
    started = time.monotonic()
    query = message.text or ""
    if message.voice:
        voice = message.voice
        duration = voice.duration
        seconds = duration.total_seconds() if hasattr(duration, "total_seconds") else duration
        if seconds > MAX_SECONDS or not voice.file_size or voice.file_size > MAX_BYTES:
            await message.reply_text("Send up to 60 seconds and 4 MiB of voice audio.")
            return
        if state["voice"].locked():
            await message.reply_text("Voice is busy. Please type or try again shortly.")
            return
        async with state["voice"]:
            await message.reply_text("🎙️ Transcribing…")
            try:
                remote = await context.bot.get_file(voice.file_id)
                data = await remote.download_as_bytearray()
                query = await asyncio.to_thread(transcribe, data)
            except Exception as exc:
                event("voice_error", started, error=type(exc).__name__)
                await message.reply_text("Could not transcribe. Please type your question.")
                return
    query = query.strip()
    if not 1 <= len(query) <= 1000:
        await message.reply_text("Please send a question of 1–1000 characters.")
        return
    if message.voice:
        await send(message, "📝 " + query)
    with suppress(TelegramError):
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    result = await ask(query, state["client"])
    await send(message, *format_response(result))
    event("request", started, found=result["found"])


async def errors(update, context):
    event("handler_error", error=type(context.error).__name__)
    if getattr(update, "effective_message", None):
        with suppress(Exception):
            await update.effective_message.reply_text(UNAVAILABLE)


async def heartbeat(app):
    while True:
        if app.running and app.updater.running:
            try:
                await asyncio.to_thread((STATE / "heartbeat").touch)
            except OSError:
                event("heartbeat_write_error")
        await asyncio.sleep(15)


async def initialize(app):
    from groq import AsyncGroq

    started = time.monotonic()
    await asyncio.to_thread(feedback)
    await asyncio.to_thread(warmup)
    app.bot_data.update(
        titles=await asyncio.to_thread(titles), voice=asyncio.Lock(),
        users=Limiter(8), warnings=Limiter(1), global_limit=Limiter(40),
        client=AsyncGroq(api_key=os.environ["GROQ_API_KEY"], timeout=12, max_retries=1),
    )
    app.bot_data["heartbeat"] = asyncio.create_task(heartbeat(app))
    event("ready", started)


async def shutdown(app):
    task = app.bot_data.get("heartbeat")
    if task:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        await app.bot_data["client"].close()
        (STATE / "heartbeat").unlink(missing_ok=True)


def application():
    app = (Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"])
           .update_queue(UpdateQueue()).concurrent_updates(4).connect_timeout(5).read_timeout(20).write_timeout(20)
           .post_init(initialize).post_shutdown(shutdown).build())
    app.add_handler(CommandHandler(["start", "help", "random"], handle))
    app.add_handler(MessageHandler(filters.VOICE | (filters.TEXT & ~filters.COMMAND), handle))
    app.add_handler(CallbackQueryHandler(handle, pattern=r"^vote:[0-9a-f]{32}:[01]$"))
    app.add_error_handler(errors)
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.CRITICAL, format="%(message)s")
    logging.getLogger("amrit").setLevel(logging.INFO)
    application().run_polling(allowed_updates=["message", "callback_query"])
