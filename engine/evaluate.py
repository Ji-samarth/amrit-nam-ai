"""Offline evaluation against private JSON labels or a recovery smoke test."""
import argparse
import json
from pathlib import Path

from engine.retrieve import collection, retrieve


def metrics(ranks, k):
    if not ranks or k < 1:
        raise ValueError("Need positive cases and k")
    hits = [r for r in ranks if 0 < r <= k]
    return {f"Hit@{k}": len(hits) / len(ranks),
            f"MRR@{k}": sum(1 / r for r in hits) / len(ranks), "n": len(ranks)}


def evaluate(cases, k, search=retrieve):
    ranks, negative = [], []
    for case in cases:
        results = search(case["query"], top_k=k)
        if not case["ids"]:
            negative.append(not results)
            continue
        ranks.append(next((i for i, row in enumerate(results, 1)
                           if row["id"] in case["ids"]), 0))
    return {**metrics(ranks, k), "negative_n": len(negative),
            "retrieval_rejection": sum(negative) / len(negative) if negative else None}


def recovery(k):
    docs = collection().get(include=["documents"])["documents"]
    ranks = []
    for doc in docs[::max(1, len(docs) // 10)]:
        ranks.append(next((i for i, row in enumerate(retrieve(doc[:120], k), 1)
                           if row["text"] == doc), 0))
    return metrics(ranks, k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", type=Path)
    parser.add_argument("-k", type=int, default=3)
    args = parser.parse_args()
    print(evaluate(json.loads(args.labels.read_text()), args.k) if args.labels else recovery(args.k))
