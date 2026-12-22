import json
import re
import unittest
from pathlib import Path


class PublicSearch(unittest.TestCase):
    def setUp(self):
        self.index = json.loads(Path("site/index.json").read_text())

    def test_only_synthetic_sources(self):
        self.assertEqual(self.index["docs"], json.loads(Path("samples/demo_chunks.json").read_text()))
        self.assertEqual(len(self.index["docs"]), 4)
        self.assertEqual(set(p.name for p in Path("site").iterdir()),
                         {"index.html", "app.js", "index.json"})

    def test_scores(self):
        for word, scores in self.index["terms"].items():
            self.assertTrue(word.strip())
            self.assertEqual(len(scores), 4)
            self.assertTrue(all(-1 <= score <= 1 for score in scores))

    def test_links(self):
        for page in [Path("README.md"), *Path("docs").glob("*.md")]:
            for url in re.findall(r'\]\(([^)]+)\)', page.read_text()):
                if not url.startswith(("https:", "http:", "#")):
                    self.assertTrue((page.parent / url.split("#")[0]).exists(), url)
