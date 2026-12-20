import asyncio
import json
import unittest
from unittest.mock import AsyncMock, Mock, patch

from engine.answer import ask, validate, UNAVAILABLE

CHUNKS = [dict(text="First source text.", book="A", section="1"),
          dict(text="A second source passage.", book="B", section="2")]
CLAIM = dict(sentence="हाँ।", source=2, evidence="second source passage")


class AnswerTests(unittest.IsolatedAsyncioTestCase):
    def test_only_supported_sources(self):
        result = validate(json.dumps(dict(claims=[CLAIM, CLAIM])), CHUNKS)
        self.assertEqual(result["answer"], "हाँ। [1]")
        self.assertEqual(result["references"], "[1] 📖 B — 2")

    def test_invalid_evidence_rejected(self):
        for change in [dict(source=0), dict(source=True), dict(source=3),
                       dict(evidence="made up passage"), dict(sentence="claim [9]")]:
            self.assertFalse(validate(json.dumps(dict(claims=[CLAIM | change])), CHUNKS)["found"])
        self.assertFalse(validate('{"claims":[]}', CHUNKS)["found"])

    @patch("engine.answer.retrieve", return_value=[])
    async def test_empty(self, search):
        client = Mock()
        self.assertFalse((await ask("nothing", client))["found"])
        client.chat.completions.create.assert_not_called()

    @patch("engine.answer.retrieve", return_value=CHUNKS)
    async def test_provider(self, search):
        client = Mock()
        response = Mock()
        response.choices = [Mock()]
        response.choices[0].message.content = json.dumps({"claims": [CLAIM]})
        client.chat.completions.create = AsyncMock(return_value=response)
        self.assertTrue((await ask("simran kya hai", client))["found"])
        response.choices[0].message.content = "invalid"
        self.assertEqual((await ask("hi", client))["answer"], UNAVAILABLE)
        client.chat.completions.create.side_effect = asyncio.TimeoutError("sensitive")
        with self.assertLogs("amrit") as logs:
            self.assertEqual((await ask("secret", client))["answer"], UNAVAILABLE)
        self.assertNotRegex(str(logs.output), "sensitive|secret")
