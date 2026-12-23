import asyncio
import json
import unittest
from unittest.mock import AsyncMock, Mock, patch

from engine.answer import ask, validate, UNAVAILABLE

CHUNKS = [dict(text="First source text.", book="A", section="1"),
          dict(text="A second source passage.", book="B", section="2")]
CLAIM = dict(sentence=CHUNKS[1]["text"], source=2, evidence=CHUNKS[1]["text"])


class AnswerTests(unittest.IsolatedAsyncioTestCase):
    def test_only_supported_sources(self):
        result = validate(json.dumps(dict(claims=[CLAIM, CLAIM])), CHUNKS)
        self.assertEqual(result["answer"], "A second source passage. [1]")
        self.assertEqual(result["references"], "[1] 📖 B — 2")

    def test_no_claim_laundering_or_cherry_picking(self):
        chunk = dict(text="It did not happen. The keeper left a bowl by the window.",
                     book="Harbor", section="1")
        evidence = "The keeper left a bowl by the window."
        for sentence, quote in [("The keeper bought a bowl yesterday.", evidence),
                                ("keeper left a bowl", "keeper left a bowl"),
                                ("It did happen.", "It did not happen.")]:
            raw = json.dumps(dict(claims=[dict(sentence=sentence, evidence=quote, source=1)]))
            self.assertFalse(validate(raw, [chunk])["found"])
        raw = json.dumps(dict(claims=[dict(sentence=evidence, evidence=evidence, source=1)]))
        self.assertTrue(validate(raw, [chunk])["found"])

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
