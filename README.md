# Amrit Nam Bot · Multilingual retrieval with citations

A multilingual Telegram assistant for finding and citing passages in a spiritual reading collection. Readers can describe an idea in English, Hindi or Roman Hindi, or ask by voice, even when they don't know the book or page.

**Python 3.11 · multilingual E5 · ChromaDB · Whisper · Telegram · SQLite**

**Try it without credentials.** This edition ships four fictional passages from *Harbor Journal* and *Garden Notes*. The browser and terminal demos run local vector search and citation validation. **All guided answers and the fallback are scripted. There is no live generation in either demo.** Free searches show retrieved passages only.

**Demo video** — recording pending · [Walkthrough and shot list](docs/DEMO.md)

## Quick start

Tested on Apple Silicon with Python 3.11 and uv. Run from the repository root. Allow several GB for dependencies and model weights. The first run may download multilingual E5-large from Hugging Face. Voice additionally requires FFmpeg on PATH and Whisper Medium weights, fetched on first voice use if absent.

```sh
uv venv --python 3.11 .venv
source .venv/bin/activate
uv pip install -r requirements-macos-arm64.txt
uv pip check
python -m unittest discover -s tests
python -m demo --web
```

Open http://127.0.0.1:8765 in your browser. Select a guided question or search the fictional library. Stop the server with Ctrl+C.

For the terminal version, run `python -m demo`. Enter **1–5**, type a free search to see ranked passages, or enter **q** to exit. Each run builds a temporary index from the bundled sample. No .env file required. See [voice setup](docs/DEMO.md) for a synthetic clip. With cached weights, set HF_HUB_OFFLINE=1 to skip Hub requests. Other platforms can try requirements.txt with the same Python version. Only the macOS ARM64 dependency snapshot was exercised.

| Guided prompt | Scripted output (English excerpt for fallback) |
|---|---|
| Where did the keeper put the blue bowl? | The keeper put it by the window. [1] · Harbor Journal, Page 1 |
| रविवार को लोग पौधों के लिए क्या करते हैं? | वे मिलकर पौधों को पानी देते हैं। [1] · Garden Notes, Page 4 |
| Saturday ko crew kya karti thi? | Crew pier par paanch minute shaanti se reflection karti thi. [1] · Harbor Journal, Page 2 |
| When does the ferry depart? | I couldn't find enough evidence in the books. |

## Connected bot architecture (separate from the demo)

```mermaid
flowchart LR
  S[Authorised chunks] --> E[E5 passage encoder] --> C[(Chroma)]
  T[Telegram] --> B[Async handlers]
  B -->|voice| W[FFmpeg and Whisper] --> Q[E5 query encoder]
  B -->|text| Q
  Q --> R[Cosine search]
  C --> R
  R --> G[Groq claims JSON]
  G --> V[Check spans and source indices]
  V --> A[Cited answer or fallback]
  A --> T
  T -->|votes| F[(SQLite)]
```

- **Indexing** — Python and Sentence Transformers encode passages with the E5 passage prefix. The builder requires a fresh directory and writes a completion marker after counting indexed records.
- **Retrieval** — local E5 query encoding and Chroma cosine search return up to three distinct passages with source metadata. A lock serializes access to the shared model.
- **Answers** — the hosted model proposes sentences and evidence. Python checks each source index and normalized quote, then formats references from local metadata. An invalid span can invalidate the whole response. A matching quote alone cannot prove the paraphrase is correct.
- **Runtime** — python-telegram-bot handles asynchronous updates. Blocking inference runs in worker threads. Bounded intake, rate limits, a heartbeat and SQLite votes support single-instance operation. Voice decoding caps input at 4 MiB and 60 seconds.

Both walkthroughs replace Groq with fixed test cases. It only offers a scripted claim if its designated passage was retrieved. The ferry case supplies an empty claim list to demonstrate fallback. Live Telegram and Groq integration was excluded from public verification.

## Synthetic integration checks

These are local smoke tests on four fictional passages. Real-world retrieval quality, end-to-end response time and live generation remain unverified in this release.

```sh
python -m demo --check
python -m brain.embed samples runtime/demo-index
DB_PATH=runtime/demo-index python -m engine.evaluate --labels samples/labels.json
```

Use a fresh index path on repeat builds. The evaluator compares returned IDs with four hand-written positive labels. Hit@3 counts questions with a match in the first three results. MRR@3 averages reciprocal first-match rank, with zero for a miss.

| Synthetic check | Local result |
|---|---|
| Four distinct labeled questions, four passages | Hit@3 4/4 · MRR@3 1.00 |
| Warm retrieval, 10 sequential rounds of four queries | Median 55.8 ms · p95 59.7 ms |
| Guided cases | Four cited examples and one scripted fallback passed |
| Synthetic English voice | One Ogg clip transcribed and matched the blue bowl case |

Two repeat runs measured median/p95 pairs of 55.4/56.1 ms and 71.6/112.7 ms. The last run used a clean copy of the staged files. Timing varies even on this small sample.

M3 Pro, 18 GB, CPU, Python 3.11.15. After one warm-up per question, timing covers query embedding through passage selection. The p95 is the 38th sorted observation out of 40. Startup, speech, generation and network time are excluded. These small checks demonstrate integration. They cannot estimate real-world accuracy, unsupported-query rejection or concurrent throughput.

## Privacy and limits

The demo processes queries locally. Keep terminal recordings free of personal paths and use only synthetic audio. The bot path involves Telegram and sends the question or transcript plus retrieved text to Groq. Review permissions and provider terms before using real material. Keep secrets in local environment variables, indexes and votes outside Git, and check logs before sharing. The sample environment file contains blank credential fields. No books, weights, credentials or live databases are distributed.

Roman Hindi spelling variations and questions requiring evidence across multiple passages remain difficult. Experimental ranking and speech comparisons are separate from the default E5 and Whisper pipeline. The Dockerfile targets the bot worker and expects a provisioned index, writable state, model cache and runtime credentials. It excludes the demo. Container execution remains unverified.

## Next steps

Build human-labelled development and held-out sets, investigate Hinglish misses, evaluate multilingual reranking and consider supervised retrieval fine-tuning only if labels and error analysis justify it. Add production monitoring and validate cloud deployment separately.

[Project brief](docs/PROJECT_SUMMARY.md) · [Engineering stories](docs/ENGINEERING_STORIES.md) · [Interview questions](docs/INTERVIEW_PREP.md) · [Resume](docs/RESUME.md) · [Publication checklist](docs/PUBLICATION.md)
