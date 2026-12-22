# Amrit Nam AI

[![Public demo checks](https://github.com/Ji-samarth/amrit-nam-ai/actions/workflows/public.yml/badge.svg)](https://github.com/Ji-samarth/amrit-nam-ai/actions/workflows/public.yml)

Find a passage when you remember the idea but forget the page. Search in English, Hindi or Hinglish and follow the result to a book and page. Multilingual E5 ranked the expected passage first on **4 of 4 synthetic questions**. This is a small integration check.

**[Search the fictional library](https://ji-samarth.github.io/amrit-nam-ai/)** · [Run the local voice demo](docs/DEMO.md)

![Browser results showing page references and similarity scores](assets/search.png)

## Browser search

The public app contains two fictional books, four passages and no connected services for answers. Questions stay in your browser. Search history lasts until you reload the page.

- **Instant** averages cosine similarities from E5-large for recognized terms. A small hand-written dictionary maps Hindi and Roman Hindi variants to English terms. Missing terms are ignored. An unknown query prompts you to try another phrase.
- **Full query** downloads a quantized multilingual E5-small encoder on demand through Transformers.js 3.8.1. It embeds passages and questions with their respective prefixes, mean pools and normalizes vectors, then ranks by dot product. Expect a large initial download. If unavailable, instant search remains usable.
- **Interpretation** Higher scores indicate closer vectors. They cannot establish whether a question has an answer. For example, an irrelevant question with a familiar word can still return results.

Serve locally with `python3 -m http.server 8000 --directory site` and open http://localhost:8000. The site has no build dependency. To regenerate the term matrix after installing the Python environment below, run `python scripts/build_search.py`. This also measures both unquantized encoders on the four labelled questions in samples/labels.json.

On an M3 Pro with cached weights, loading and encoding the four passages took 3.55 s for large and 1.10 s for small. Four sequential queries took 249 ms and 24 ms respectively. Both ranked all four expected passages first. The instant vocabulary was designed around this corpus, so these checks cannot estimate performance on new books.

### Publish the browser app

Run `python3 -m unittest discover -s tests -p test_public.py` and `node --check site/app.js`. Review all three files under site before publishing. Use `git subtree push --prefix site origin gh-pages` and point GitHub Pages at the root of that branch. Only the static app is deployed.

## Local voice and citation demo

The full Telegram application supports text and voice with Python 3.11, multilingual E5-large, ChromaDB, Whisper Medium, FFmpeg, python-telegram-bot, Groq and SQLite. The local walkthrough isolates retrieval and evidence checks without connecting to Telegram or Groq.

Try **“Who got vegetables for fixing the entrance?”** The first result describes neighbours receiving tomatoes for repairing a gate. E5 connects the paraphrase to the passage even though the words *vegetables*, *fixing* and *entrance* never appear in it.

**Live in the demo** — local semantic search, Whisper transcription and citation checks.

**Scripted** — guided answers and the empty claim that triggers fallback. Free search returns passages only. The four passages and English voice clip are synthetic.

![70-second captioned demo of English, Hindi, Hinglish, voice, citations, fallback and free search](assets/walkthrough.gif)

[Walkthrough and voice setup](docs/DEMO.md) · [Engineering decisions](docs/ENGINEERING_STORIES.md)

## Run locally

Tested on macOS ARM64 with Python 3.11 and uv. From the repository root, allow several GB for packages and model weights. No API keys required.

```sh
uv venv --python 3.11 .venv
source .venv/bin/activate
uv pip install -r requirements-macos-arm64.txt
uv pip check
python -m demo --web
```

Open http://127.0.0.1:8765 and select a question. Each run builds a temporary sample index. E5 downloads on first use unless cached. Voice requires FFmpeg, cached Whisper weights and the [local clip](docs/DEMO.md). Other platforms can try requirements.txt. Stop with Ctrl+C.

## Connected bot architecture

```mermaid
flowchart TD
    I[Authorised passages] --> P[E5 passage encoder] --> C[(ChromaDB)]
    T[Telegram] --> H[Async handlers]
    H -->|Voice| W[FFmpeg · Whisper] --> Q[E5 query encoder]
    H -->|Text| Q
    Q --> R[Cosine search · top 3]
    C --> R
    R -->|Question and passages| G[Groq · structured claims]
    G --> V[Check source indices and evidence spans]
    V --> A[Cited reply or fallback]
    A --> T
    H -->|Feedback| F[(SQLite)]
```

- **Grounding** — Python builds references from index metadata. An exact normalized quote can establish provenance but cannot prove that a paraphrase is true.
- **Resource limits** — lazy speech loading defers memory use. Worker threads keep blocking inference off the event loop. Serialized model access trades parallelism for bounded work.
- **Privacy** — the local demo bypasses Telegram and Groq. The connected bot sends questions or transcripts and retrieved text to Groq. Keep secrets, recordings, votes and indexes outside Git.

## Synthetic checks

| Test on four fictional passages | Observed result |
|---|---|
| Four hand-labelled positive questions | Hit@3 4/4 · MRR@3 1.00 |
| Warm CPU retrieval, 40 sequential calls | Median 55.8 ms · p95 59.7 ms |
| Guided walkthrough | Four cited examples, one scripted fallback |
| Speech | One synthetic English clip matched the blue bowl question |

M3 Pro, 18 GB, Python 3.11.15. After one warm-up per question, ten rounds timed embedding through passage selection. Two repeats measured median/p95 pairs of 55.4/56.1 and 71.6/112.7 ms. Timing excludes startup, speech, generation and network calls.

[Reproduce the checks](docs/DEMO.md). These small tests establish integration only. Real-world accuracy, human speech quality, concurrent throughput, live Telegram/Groq operation and Docker execution remain unverified here.

## What remains

Roman Hindi spelling and cross-book questions remain challenging. Next steps include blind human labels, Hinglish error analysis and multilingual reranking. Consider supervised fine-tuning only with sufficient labels. Monitoring and cloud validation are future work.

[MIT license](LICENSE) for original code · [Third-party terms](docs/THIRD_PARTY.md) · [Project brief](docs/PROJECT_SUMMARY.md)

## Acknowledgements

The optional browser encoder uses [Xenova’s ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small) of multilingual E5-small and [Transformers.js](https://github.com/huggingface/transformers.js). OpenAI Codex assisted with the public browser implementation, documentation and checks.
