"""Interactive, synthetic-only walkthrough. No Telegram or generation client."""

import argparse
import json
import os
import re
import statistics
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = [
    (
        "Where did the keeper put the blue bowl?",
        "demo-1",
        "The keeper put it by the window.",
    ),
    (
        "Who received the first tomatoes?",
        "demo-3",
        "The neighbours who helped fix the gate.",
    ),
    ("रविवार को लोग पौधों के लिए क्या करते हैं?", "demo-4", "वे मिलकर पौधों को पानी देते हैं।"),
    (
        "Saturday ko crew kya karti thi?",
        "demo-2",
        "Crew pier par paanch minute shaanti se reflection karti thi.",
    ),
    ("When does the ferry depart?", None, None),
]


def key(text):
    return re.sub(r"[?.।]+$", "", text.strip().casefold())


def search(query):
    from engine.answer import validate
    from engine.retrieve import retrieve

    start = time.perf_counter()
    hits = retrieve(query)
    out = dict(query=query, hits=hits, ms=round((time.perf_counter() - start) * 1000))
    for question, uid, sentence in CASES:
        if key(query) == key(question):
            claims = [
                dict(source=i, sentence=sentence, evidence=h["text"])
                for i, h in enumerate(hits, 1)
                if h["id"] == uid
            ]
            result = validate(json.dumps(dict(claims=claims)), hits)
            out.update(result=result, passed=result["found"] == bool(uid))
            break
    return out


def show(query):
    out = search(query)
    print(f"\n{query}   ·   {out['ms']} ms retrieval")
    for hit in out["hits"]:
        print(
            f"  {hit['score']:.3f}   {hit['book']} / {hit['section']}\n          {hit['text']}"
        )
    if "result" in out:
        result = out["result"]
        print(
            "Scripted example · live citation check",
            result["answer"],
            result["references"],
            sep="\n",
        )
        return out["passed"]
    print("Free search · passages only")


def benchmark():
    from engine.retrieve import retrieve

    labels = json.loads((ROOT / "samples/labels.json").read_text())
    for row in labels:
        retrieve(row["query"])
    times = []
    first = 0
    for _ in range(10):
        for row in labels:
            start = time.perf_counter()
            hits = retrieve(row["query"])
            times.append((time.perf_counter() - start) * 1000)
            first += int(bool(hits) and hits[0]["id"] in row["ids"])
    print(
        f"Top-1 {first}/40 · median {statistics.median(times):.1f} ms · p95 {sorted(times)[37]:.1f} ms"
    )


def interactive():
    from bot.runtime import MAX_BYTES, transcribe

    print(
        "\nAMRIT NAM BOT   /   Synthetic library   ·   Live retrieval   ·   Scripted answers"
    )
    for i, (q, _, _) in enumerate(CASES, 1):
        print(f"  {i}   {q}")
    while True:
        try:
            line = input(
                "\n1–5  /  type a search  /  voice FILE.ogg  /  q to quit\n› "
            ).strip()
        except EOFError:
            return
        if line == "q":
            return
        if line.startswith("voice "):
            try:
                with Path(line[6:].strip()).expanduser().open("rb") as audio:
                    line = transcribe(audio.read(MAX_BYTES + 1))
            except Exception as error:
                print(
                    "Voice unavailable. Check Ogg file, FFmpeg and cached Whisper weights.",
                    type(error).__name__,
                )
                continue
        if line:
            show(CASES[int(line) - 1][0] if line in {"1", "2", "3", "4", "5"} else line)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--web", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as path:
        db = Path(path) / "index"
        os.environ.update(
            DB_PATH=str(db),
            PYTHON_DOTENV_DISABLED="1",
            MODEL_DEVICE="cpu",
            ASR_PROVIDER="whisper",
            WHISPER_MODEL="medium",
            EMBEDDING_MODEL="intfloat/multilingual-e5-large",
            MIN_SCORE="0.45",
            ANONYMIZED_TELEMETRY="False",
        )
        from brain.embed import build
        from engine.config import COLLECTION_NAME, EMBEDDING_MODEL
        from engine.retrieve import model

        build(
            [ROOT / "samples/demo_chunks.json"],
            db,
            model(),
            COLLECTION_NAME,
            EMBEDDING_MODEL,
        )
        if args.check:
            results = [show(q) for q, _, _ in CASES]
            benchmark()
            if not all(results):
                raise SystemExit("Guided check failed")
        elif args.web:
            from demo_server import serve

            serve([row[0] for row in CASES], search)
        else:
            interactive()


if __name__ == "__main__":
    main()
