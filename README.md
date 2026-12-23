# Amrit Nam AI

[![Public demo checks](https://github.com/Ji-samarth/amrit-nam-ai/actions/workflows/public.yml/badge.svg)](https://github.com/Ji-samarth/amrit-nam-ai/actions/workflows/public.yml)

[Search the fictional library](https://ji-samarth.github.io/amrit-nam-ai/) · [Mobile view](assets/mobile.png) · [Evaluation data](benchmark/results.json) · [Local voice demo](docs/DEMO.md)

Find a passage in English, Hindi or Hinglish and follow its citation to a book and page. The browser searches 36 fictional passages with BM25 and multilingual E5. **Instant hybrid search ranked the expected passage first on 77 of 84 positive questions before filtering.** After filtering, 72 returned the right passage first. A simpler keyword baseline with multilingual subject tags ranked 79 first.

Try “Why grow orange flowers by the wall?” and then “What is the price of tomatoes in Mumbai?”. The first points to the gardener’s explanation. The second shares a topic with the library but asks for a fact the library lacks.

![Browser search with source pages](assets/search.png)

## How it works

1. Split the query into Unicode terms. BM25 scores the passage text and [multilingual subject tags](benchmark/topics.txt).
2. Instant mode averages precomputed E5-large term similarities. Full-query mode downloads a quantized multilingual E5-small encoder on demand and computes cosine similarities in the browser. It uses query and passage prefixes, mean pooling and unit normalization.
3. Scale each ranking signal between its minimum and maximum for this query. Instant mode weights semantics at 40% and keywords at 60%. Full mode uses 70% and 30%. Scores compare passages within a query only.
4. A logistic classifier estimates whether to show results from score maxima, overlap, query coverage and the gap between the first two passages. A separate rule checks whether the best excerpt appears to address specific requests such as prices. Either check can suppress all results.
5. Display the top three excerpts with original book and page references. No answers are generated. Only the first result is checked by the fact filter. Related excerpts below it can be irrelevant.

Queries and recent searches stay in the tab. Optional model assets come from Hugging Face and jsDelivr. If the download fails, instant search remains available. No personal accounts, books or private embeddings are required.

## Retrieval experiment

[150 queries](benchmark/questions.tsv) were committed at `3499df0` before fitting. Development uses 24 positive queries over eight pages and 12 negatives. Test uses 84 positive queries over 28 other pages and 30 negatives. Each page has one question per language group. Queries across languages are related, so 84 questions do not represent 84 independent topics. Each positive has a single relevant page.

| Ranker before filtering | Top 1 | Recall@3 | MRR@3 | nDCG@3 | English top 1 | Hindi top 1 | Hinglish top 1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| BM25 on raw text | .440 | .488 | .462 | .469 | .429 | .179 | .714 |
| BM25 with tags | .940 | .976 | .956 | .962 | .857 | .964 | 1.000 |
| E5-large term averages | .440 | .607 | .518 | .541 | .464 | .143 | .714 |
| Instant hybrid | .917 | .964 | .940 | .947 | .857 | .893 | 1.000 |
| E5-small ONNX q8 | .619 | .833 | .710 | .742 | .679 | .429 | .750 |
| Full-query hybrid | .905 | .976 | .939 | .948 | .893 | .857 | .964 |

Recall counts a match in the first three results. MRR and nDCG give less credit to lower ranks. All-equal score vectors count as misses. Other ties use document order. The curated tags were authored with knowledge of the fictional collection and queries. They explain most of the gain, especially for Hindi and Hinglish. Neither hybrid beat tagged BM25 at rank one on this set. A blind study with independently written queries and new books is needed to assess generalization.

### When should search decline?

Each mode has a separate L2-regularized classifier fitted on the 36 development examples. The acceptance threshold is 0.5. A high-scoring noun alone can still produce a false match.

| Mode | Accepted positives | Correct first after acceptance | Negatives rejected by classifier | Rejected with extra rules |
|---|---:|---:|---:|---:|
| Instant | 77/84 | 72/84 | 13/30 | 26/30 |
| Full query | 74/84 | 68/84 | 20/30 | 28/30 |

Rules for missing facts were added **after examining false accepts**. The last column is a regression result on known examples. The rules did not change positive counts on this sample. They can reject valid questions or miss indirect phrasing. See [per-method results and pre-rule false accepts](benchmark/results.json).

The evidence checks distinguish requested attributes such as counts, duration, dates, origin and measurements. For instance, “five minutes” cannot establish the number of people present. The [14 paired examples](tests/evidence.mjs) test present and missing evidence for each question. These checks look for cues in the top passage and cannot prove that a number belongs to the requested entity. They do not change the underlying ranking.

### Reproduce the public app

Serve the committed assets from the repository root with `python3 -m http.server 8327 --bind 127.0.0.1 --directory site`. Open http://127.0.0.1:8327. No installation is required for instant search.

In a second terminal, use Node 22+, Python 3.11+, installed Google Chrome and internet access for the full experiment. The evaluation rewrites benchmark/results.json and site/gates.json. Use a clean checkout. The shipped index can also be regenerated with `python scripts/build_search.py` in the Python environment below.

```sh
python3 -m unittest discover -s tests -p test_public.py
node tests/search.mjs
node tests/evidence.mjs
npm install --prefix /tmp/amrit-eval playwright@1.66.1
NODE_PATH=/tmp/amrit-eval/node_modules node scripts/evaluate.mjs
```

To publish, inspect the five files in site, then use `git subtree push --prefix site origin gh-pages` with GitHub Pages pointed at the root of that branch.


## Local voice and citation demo

The full Telegram application supports text and voice with Python 3.11, multilingual E5-large, ChromaDB, Whisper Medium, FFmpeg, python-telegram-bot, Groq and SQLite. The local walkthrough isolates retrieval and evidence checks without connecting to Telegram or Groq.

Try **“Who got vegetables for fixing the entrance?”** The first result describes neighbours receiving tomatoes for repairing a gate. E5 connects the paraphrase to the passage even though the words *vegetables*, *fixing* and *entrance* never appear in it.

**Live in the demo** — local semantic search, Whisper transcription and citation checks.

**Scripted** — guided extractive selections and the empty claim that triggers fallback. Free search returns passages only. The four passages and English voice clip are synthetic.

The earlier recording shows the original guided wording. Current checks require complete source sentences.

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

- **Grounding** — Python builds references from index metadata. The validator accepts only complete source sentences whose normalized text exactly matches both supplied fields. A fabricated assertion paired with a real quote is rejected. Extractive replies preserve the original language and can still be irrelevant or misleading out of context.
- **Resource limits** — lazy speech loading defers memory use. Worker threads keep blocking inference off the event loop. Serialized model access trades parallelism for bounded work.
- **Privacy** — the local demo bypasses Telegram and Groq. The connected bot sends questions or transcripts and retrieved text to Groq. Keep secrets, recordings, votes and indexes outside Git.

## Original four-passage local walkthrough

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

The optional browser encoder uses [Xenova’s ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small) of multilingual E5-small and [Transformers.js](https://github.com/huggingface/transformers.js).
