"""Run once per isolated environment. No microphone or external inference."""
import json
import resource
import statistics
import sys
import time
import unicodedata
import wave
from pathlib import Path

import numpy as np

from bot.speech import recognize, speech_model

TERMS = (("satguru", "सतगुरु"), ("simran", "सिमरन"), ("bhajan", "भजन"),
         ("shabd", "शब्द"), ("satsang", "सत्संग"), ("radha soami", "राधा स्वामी"))


def words(text):
    return "".join(c if unicodedata.category(c)[0] in "LMN" else " "
                   for c in unicodedata.normalize("NFC", text.lower())).split()


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(x != y)))
    return row[-1]


def peak():
    return round(resource.getrusage(0).ru_maxrss / (1048576 if sys.platform == "darwin" else 1024))


def run(root):
    cases = json.loads((root / "manifest.json").read_text())
    start = time.perf_counter()
    speech_model()
    print(json.dumps(dict(load=time.perf_counter()-start, rss=peak())), flush=True)
    times, cpu = [], []
    for lang in ("en", "hi", "mix"):
        errors = total = 0
        hits = []
        for case in cases:
            if "--probe" in sys.argv and case["term"] != 0:
                continue
            if case["lang"] != lang:
                continue
            with wave.open(str(root / case["file"])) as wav:
                assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (16000, 1, 2)
                samples = np.frombuffer(wav.readframes(wav.getnframes()), "<i2").astype("float32") / 32768
            t, c = time.perf_counter(), time.process_time()
            prediction = words(recognize(samples))
            times.append(time.perf_counter()-t)
            cpu.append(time.process_time()-c)
            truth = words(case["text"])
            errors += distance(truth, prediction)
            total += len(truth)
            hits.append(int(any(f" {term} " in " " + " ".join(prediction) + " "
                                for term in TERMS[case["term"]])))
        print(json.dumps(dict(lang=lang, errors=errors, words=total, terms=hits)), flush=True)
    print(json.dumps(dict(median=statistics.median(times), p95=float(np.percentile(times, 95)),
                          cpu=100*sum(cpu)/sum(times), peak=peak(), seconds=sum(times))), flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
