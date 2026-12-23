"""Build public assets from allowlisted fictional documents only."""
import json
import re
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]


def corpus():
    docs = json.loads((ROOT / "samples/demo_chunks.json").read_text())
    for row in (ROOT / "benchmark/passages.tsv").read_text().splitlines():
        ident, book, text = row.split("\t")
        docs.append(dict(chunk_id="demo-" + ident, book=book, section="Page " + ident,
                         language="hi" if re.search("[ऀ-ॿ]", text) else "en", text=text))
    return docs


def main():
    docs = corpus()
    tags = [row.split() for row in (ROOT / "benchmark/topics.txt").read_text().splitlines()]
    assert len(docs) == len(tags) == 36
    terms = sorted({t for group in tags for t in group})
    model = SentenceTransformer("intfloat/multilingual-e5-large", device="cpu")
    passages = model.encode(["passage: " + d["text"] for d in docs], normalize_embeddings=True)
    q = model.encode(["query: " + t for t in terms], normalize_embeddings=True)
    values = np.round((q @ passages.T).astype(float), 6)
    data = dict(docs=docs, tags=tags, terms=dict(zip(terms, values.tolist())))
    (ROOT / "site/index.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
