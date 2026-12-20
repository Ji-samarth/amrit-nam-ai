"""Build a new index in an unused directory. Failed builds are never promoted."""
import argparse
import json
from pathlib import Path

from engine.config import COLLECTION_NAME, EMBEDDING_MODEL


def build(files, destination, encoder, name, model_name, batch_size=32):
    from engine.retrieve import client

    if not files or batch_size < 1:
        raise ValueError("Supply chunk files and a positive batch size")
    destination = Path(destination)
    destination.mkdir(mode=0o700, parents=True, exist_ok=False)
    db = client(destination).create_collection(
        name, embedding_function=None,
        metadata={"hnsw:space": "cosine", "embedding_model": model_name},
    )
    seen = set()
    for file in files:
        rows = json.loads(Path(file).read_text(encoding="utf8"))
        for start in range(0, len(rows), batch_size):
            batch = rows[start:start + batch_size]
            ids, documents, metadata = [], [], []
            for row in batch:
                uid = row["chunk_id"]
                section = row.get("section") or row.get("chapter")
                if uid in seen or not all(isinstance(v, str) and v.strip() for v in
                                         (uid, section, row["book"], row["text"])):
                    raise ValueError("Duplicate ID or incomplete source")
                seen.add(uid)
                ids.append(uid)
                documents.append(row["text"])
                metadata.append(dict(book=row["book"], section=section,
                                     language=row.get("language", "en")))
            vectors = encoder.encode(["passage: " + doc for doc in documents],
                                     batch_size=batch_size, show_progress_bar=False)
            db.add(ids=ids, documents=documents, metadatas=metadata, embeddings=vectors)
    if not seen or db.count() != len(seen):
        raise RuntimeError("Incomplete index")
    (destination / "READY").write_text(str(len(seen)))
    return len(seen)


if __name__ == "__main__":
    from engine.retrieve import model

    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    files = sorted(args.source.glob("*_chunks.json"))
    print("Indexed", build(files, args.destination, model(), COLLECTION_NAME, EMBEDDING_MODEL))
