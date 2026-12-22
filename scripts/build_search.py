"""Compress E5 into term-to-passage scores for the four fictional excerpts."""
import json
import time
from pathlib import Path

from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]
TOPICS = """
bowl dish blue vessel कटोरा कटोरी नीला katora neela katori
keeper caretaker guard रखवाला चौकीदार rakhwala
window dawn sunrise सुबह खिड़की khidki subah
visitors visitor kindness kind good deed दया आगंतुक मेहमान daya
wrote journal writing लिखा
saturday saturdays weekend शनिवार shanivar shanivaar
crew team sailors नाविक दल
pier dock waterfront sea घाट किनारा
reflection meditate meditation silence quiet शांत ध्यान dhyan
garden gardening bagicha बगीचे बगीचा
sunday sundays रविवार ravivar ravivaar itvaar
plants plant पौधों पौधे paudhe paudhon podhe
water watering पानी pani paani
tomatoes tomato vegetables produce harvest टमाटर सब्जियां tamatar sabzi
gate entrance door दरवाजा darwaza
repair fixing fix mend मरम्मत sudhara
neighbours neighbors पड़ोसी पड़ोसियों padosi
shared received gave share बांटे मिले diya diye
""".strip().splitlines()


def build():
    docs = json.loads((ROOT / "samples/demo_chunks.json").read_text())
    cases = json.loads((ROOT / "samples/labels.json").read_text())
    for size in ["large", "small"]:
        start = time.perf_counter()
        model = SentenceTransformer("intfloat/multilingual-e5-" + size, device="cpu")
        passages = model.encode(["passage: " + d["text"] for d in docs], normalize_embeddings=True)
        ready = time.perf_counter()
        ranks = []
        for case in cases:
            scores = model.encode("query: " + case["query"], normalize_embeddings=True) @ passages.T
            ranks.append(docs[scores.argmax()]["chunk_id"] in case["ids"])
        print(size, "init+index", ready-start, "4 queries", time.perf_counter()-ready, ranks)
        if size == "large":
            terms = [line.split() for line in TOPICS]
            scores = model.encode(["query: " + row[0] for row in terms], normalize_embeddings=True) @ passages.T
            matrix = {term: [round(float(s), 6) for s in row]
                      for group, row in zip(terms, scores) for term in group}
            print([(g[0], int(row.argmax())) for g, row in zip(terms, scores)])
            (ROOT / "site/index.json").write_text(json.dumps({"docs": docs, "terms": matrix}, ensure_ascii=False))
        del model


if __name__ == "__main__":
    build()
