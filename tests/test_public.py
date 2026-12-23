import json
import re
import hashlib
import unittest
from pathlib import Path


class PublicSearch(unittest.TestCase):
    def setUp(self):
        self.index = json.loads(Path("site/index.json").read_text())

    def test_only_synthetic_sources(self):
        self.assertEqual(self.index["docs"][:4], json.loads(Path("samples/demo_chunks.json").read_text()))
        self.assertEqual(len(self.index["docs"]), 36)
        self.assertEqual(set(p.name for p in Path("site").iterdir()),
                         {"index.html", "app.js", "index.json", "search.mjs", "gates.json"})

    def test_scores(self):
        for word, scores in self.index["terms"].items():
            self.assertTrue(word.strip())
            self.assertEqual(len(scores), 36)
            self.assertTrue(all(-1 <= score <= 1 for score in scores))

    def test_frozen_split(self):
        raw = Path("benchmark/questions.tsv").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), "0735398dbc18658ea15bd13e1d4e964b2f9b188dd8c6a907b8199a8bb64c052e")
        groups = {"dev": set(), "test": set()}
        seen = set()
        for row in raw.decode().splitlines():
            split, ident, *queries = row.split("\t")
            self.assertEqual(len(queries), 3)
            for q in queries:
                self.assertNotIn(q.casefold(), seen)
                seen.add(q.casefold())
            if ident != "-":
                groups[split].add(int(ident))
        self.assertEqual(len(seen), 150)
        self.assertFalse(groups["dev"] & groups["test"])
        self.assertEqual(groups["dev"] | groups["test"], set(range(1,37)))

    def test_extended_sources(self):
        expected = Path("benchmark/passages.tsv").read_text().splitlines()
        for line, doc in zip(expected, self.index["docs"][4:], strict=True):
            number, book, text = line.split("\t")
            self.assertEqual((doc["section"],doc["book"],doc["text"]), ("Page " + number, book, text))

    def test_links(self):
        for page in [Path("README.md"), *Path("docs").glob("*.md")]:
            for url in re.findall(r'\]\(([^)]+)\)', page.read_text()):
                if not url.startswith(("https:", "http:", "#")):
                    self.assertTrue((page.parent / url.split("#")[0]).exists(), url)
