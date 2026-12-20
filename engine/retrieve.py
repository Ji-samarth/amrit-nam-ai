"""Read a provisioned runtime copy. Never initialize an empty serving database."""
import os
import random
import threading
from functools import lru_cache
from pathlib import Path

from engine.config import COLLECTION_NAME, DB_PATH, DEFAULT_MODEL, EMBEDDING_MODEL, ROOT

_lock = threading.RLock()


def client(path):
    import chromadb
    from chromadb.config import Settings

    return chromadb.PersistentClient(
        path=str(path), settings=Settings(anonymized_telemetry=False)
    )


@lru_cache(maxsize=1)
def collection():
    path = Path(DB_PATH).resolve()
    if path == ROOT / "db" or not (path / "chroma.sqlite3").is_file():
        raise ValueError("Provision a separate DB_PATH copy first")
    result = client(path).get_collection(COLLECTION_NAME, embedding_function=None)
    metadata = result.metadata or {}
    if "embedding_model" in metadata:
        marker = path / "READY"
        if not marker.is_file() or marker.read_text().strip() != str(result.count()):
            raise ValueError("Incomplete index")
    if metadata.get("embedding_model", DEFAULT_MODEL) != EMBEDDING_MODEL:
        raise ValueError("Index and query models differ")
    if metadata.get("hnsw:space") != "cosine" or not result.count():
        raise ValueError("Expected a populated cosine collection")
    return result


@lru_cache(maxsize=1)
def model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL, device=os.getenv("MODEL_DEVICE", "cpu"))


def warmup():
    with _lock:
        db = collection()
        if len(db.get(limit=1, include=["embeddings"])["embeddings"][0]) != model().get_sentence_embedding_dimension():
            raise ValueError("Index dimension mismatch")


def select(results, limit, threshold):
    seen = set()
    chunks = []
    for doc, meta, distance, uid in zip(
        *(results[key][0] for key in ("documents", "metadatas", "distances", "ids")),
        strict=True,
    ):
        score = 1 - distance
        if not doc or doc in seen or not threshold <= score <= 1.00001:
            continue
        section = meta.get("section") or meta.get("chapter")
        if not section or not meta.get("book"):
            continue
        seen.add(doc)
        chunks.append(dict(id=uid, text=doc, book=meta["book"], section=section,
                           language=meta.get("language", "en"), score=score))
        if len(chunks) == limit:
            break
    return chunks


def retrieve(query, top_k=3, min_score=None):
    if not query.strip():
        return []
    threshold = float(os.getenv("MIN_SCORE", "0.45")) if min_score is None else min_score
    if not 1 <= top_k <= 20 or not -1 <= threshold <= 1:
        raise ValueError("Invalid retrieval settings")
    with _lock:
        db = collection()
        vector = model().encode("query: " + query.strip()).tolist()
        result = db.query(query_embeddings=[vector], n_results=min(db.count(), top_k + 1),
                          include=["documents", "metadatas", "distances"])
    return select(result, top_k, threshold)


def random_passage():
    with _lock:
        db = collection()
        row = db.get(limit=1, offset=random.randrange(db.count()),
                     include=["documents", "metadatas"])
    meta = row["metadatas"][0]
    return f"📖 {meta['book']} — {meta.get('section') or meta.get('chapter')}\n\n{row['documents'][0][:400]}…"
