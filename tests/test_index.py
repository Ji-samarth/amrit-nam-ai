import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

from brain.embed import build
from engine.evaluate import evaluate
from engine.retrieve import client, select, collection, retrieve


class IndexTests(unittest.TestCase):
    def test_new_index_real_chroma(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "new"
            source = Path(root) / "input.json"
            row = dict(chunk_id="a", text="sample", book="A", section="Page 1")
            source.write_text(json.dumps([row]))
            model = Mock()
            model.encode.return_value = np.array([[1., 0.]])
            args = ([source], path, model, "books", "test")
            self.assertEqual(build(*args), 1)
            with self.assertRaises(FileExistsError):
                build(*args)
            db = client(path).get_collection("books", embedding_function=None)
            result = db.query(query_embeddings=[[1., 0.]], n_results=1)
            self.assertEqual(select(result, 1, .9)[0]["section"], "Page 1")
            with self.assertRaises(ValueError):
                build([source, source], Path(root) / "bad", model, "books", "test")
            self.assertFalse((Path(root) / "bad/READY").exists())
            self.addCleanup(collection.cache_clear)
            with patch.multiple("engine.retrieve", COLLECTION_NAME="books",
                                EMBEDDING_MODEL="test", DB_PATH=Path(root) / "bad"):
                with self.assertRaisesRegex(ValueError, "Incomplete"):
                    collection()
            with patch.multiple("engine.retrieve", COLLECTION_NAME="books",
                                EMBEDDING_MODEL="test", DB_PATH=path), patch(
                                    "engine.retrieve.model", return_value=model):
                model.encode.return_value = np.array([1., 0.])
                self.assertEqual(retrieve("sample")[0]["id"], "a")

    def test_metrics(self):
        cases = [{"query": q, "ids": ids} for q, ids in
                 [("hi", ["2"]), ("en", ["3"]), ("other", [])]]
        result = evaluate(cases, 2, lambda q, top_k: [] if q == "other" else
                          [{"id": "1"}, {"id": "2"}])
        self.assertEqual(result["MRR@2"], .25)
        self.assertEqual(result["Hit@2"], .5)
        self.assertEqual(result["retrieval_rejection"], 1)
