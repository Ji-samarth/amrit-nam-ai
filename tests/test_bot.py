import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from bot import runtime, telegram_bot as bot, health


class BotTests(unittest.IsolatedAsyncioTestCase):
    @patch.dict(os.environ, TELEGRAM_BOT_TOKEN="123:test")
    def test_build_offline(self):
        self.assertEqual(len(bot.application().handlers[0]), 3)

    def test_feedback(self):
        with tempfile.TemporaryDirectory() as root, patch.object(runtime, "STATE", Path(root)):
            runtime.feedback("a", True)
            runtime.feedback("a", False)
            db = sqlite3.connect(Path(root) / "feedback.sqlite3")
            self.assertEqual(db.execute("select helpful from votes").fetchall(), [(1,)])
            db.close()

    def test_health(self):
        with tempfile.TemporaryDirectory() as root, patch.object(health, "STATE", Path(root)):
            self.assertFalse(health.healthy())
            path = Path(root) / "heartbeat"
            path.touch()
            self.assertTrue(health.healthy())
            os.utime(path, (1, 1))
            self.assertFalse(health.healthy())

    @patch("bot.runtime.time.monotonic", side_effect=[0, 1, 65])
    def test_limit(self, clock):
        limit = runtime.Limiter(1)
        self.assertTrue(limit.allow(1))
        self.assertFalse(limit.allow(1))
        self.assertTrue(limit.allow(1))

    async def test_send(self):
        msg = AsyncMock()
        text = "🙏_*" * 1400
        await bot.send(msg, text, "keys")
        calls = msg.reply_text.await_args_list
        self.assertEqual("".join(c.args[0] for c in calls), text)
        self.assertTrue(all(len(c.args[0].encode("utf-16-le")) <= 8192 for c in calls))
        self.assertIsNone(calls[0].kwargs["reply_markup"])
        self.assertEqual(calls[-1].kwargs["reply_markup"], "keys")

    async def test_voice_size(self):
        update, ctx = Mock(callback_query=None), Mock()
        msg = update.effective_message
        msg.text = None
        msg.voice.duration = 61
        msg.reply_text = AsyncMock()
        ctx.bot_data = dict(users=runtime.Limiter(2), global_limit=runtime.Limiter(2))
        await bot.handle(update, ctx)
        ctx.bot.get_file.assert_not_called()
        msg.reply_text.assert_awaited_once()

    @patch("bot.runtime.subprocess.run")
    def test_temp_cleanup(self, run):
        run.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            runtime.transcribe(b"ogg")
        args = run.call_args.args[0]
        self.assertFalse(Path(args[args.index("-i") + 1]).exists())
