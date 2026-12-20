import asyncio
import json
import os
import unittest
from unittest.mock import patch

from bot import speech
from bot.telegram_bot import UpdateQueue
from engine.answer import validate
from scripts.compare_speech import distance, words


class Review(unittest.IsolatedAsyncioTestCase):
    async def test_outstanding_queue(self):
        queue = UpdateQueue(1)
        await queue.put(1)
        self.assertEqual(await queue.get(), 1)
        waiting = asyncio.create_task(queue.put(2))
        await asyncio.sleep(0)
        self.assertFalse(waiting.done())
        queue.task_done()
        await asyncio.wait_for(waiting, 1)
        self.assertEqual(await queue.get(), 2)
        queue.task_done()
        await queue.join()

    def test_multi_source_forgery(self):
        chunks = [{"book": "A", "section": "1", "text": "A longer sentence."}]
        for forged in ["A claim [1, 2]", "A claim 【2】", "Sources : invented"]:
            raw = json.dumps(dict(claims=[dict(source=1, evidence=chunks[0]["text"],
                                                 sentence=forged)]))
            self.assertFalse(validate(raw, chunks)["found"])

    def test_word_edits(self):
        self.assertEqual(distance(words("भजन में"), words("भजन।")), 1)
        self.assertEqual(distance(words("Satguru."), words("satguru")), 0)

    @patch.dict(os.environ, ASR_PROVIDER="invalid")
    def test_unknown_provider(self):
        speech.speech_model.cache_clear()
        with self.assertRaises(ValueError):
            speech.speech_model()

    @patch.dict(os.environ, TELEGRAM_BOT_TOKEN="123:offline")
    async def test_dispatch_queue_without_polling(self):
        from telegram import User
        from telegram.ext import ExtBot
        from bot.telegram_bot import application

        async def init_offline(bot):
            bot._bot_user = User(123, "Offline", True, username="offline_bot")

        with patch.object(ExtBot, "initialize", init_offline):
            app = application()
            seen = []
            gate = asyncio.Event()

            async def process(_, update):
                seen.append(update)
                await gate.wait()

            with patch.object(type(app), "process_update", process):
                async with app:
                    await app.start()
                    try:
                        for n in range(32):
                            await app.update_queue.put(n)
                        waiting = asyncio.create_task(app.update_queue.put(32))
                        await asyncio.sleep(.03)
                        self.assertEqual(len(seen), 4)
                        self.assertFalse(waiting.done())
                        gate.set()
                        await asyncio.wait_for(waiting, 2)
                        await asyncio.wait_for(app.update_queue.join(), 2)
                        self.assertEqual(sorted(seen), list(range(33)))
                    finally:
                        gate.set()
                        await app.stop()
