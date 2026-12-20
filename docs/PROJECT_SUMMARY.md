# Amrit Nam Bot · Version 1

A reader remembers a teaching but cannot recall its page. They might ask in Roman Hindi while the source uses a different script. I built a Telegram assistant that retrieves passages, checks proposed evidence and shows where the reader can verify each answer.

## What I built

I separated indexing, retrieval, generation and delivery so each failure can be inspected independently. E5 and Chroma run locally. Whisper handles short voice messages. Groq proposes structured claims in the connected bot. Source names come from the index. Invalid evidence triggers a fallback. SQLite records votes without requiring a separate database server.

## What I can demonstrate

Run the [synthetic walkthrough](DEMO.md) to follow a query from local search through citation formatting. The public example includes two invented works and a deliberately unanswerable question. The connected bot requires separate provisioning. No public service is running as part of this release.

## What I learned

A retrieval benchmark can reward clues accidentally inserted into questions. I isolated a book-title effect and kept the baseline unchanged. A separate evaluator experiment produced repeatable errors on partial answers. I declined to use its predictions as ground truth.

**Experimental** — title-aware ranking, automated judging and alternative speech providers. Only the optional speech adapters are included here. **Future** — human relevance labels, Hinglish error analysis, multilingual reranking, conditional fine-tuning, production monitoring and cloud validation.

## Evidence for a portfolio review

The [captioned recording](../assets/walkthrough.gif) shows a paraphrase finding the right passage even when key words differ. The public test suite passed 18 checks on macOS ARM64. The browser uses live local retrieval and Whisper with scripted claims. Provider behavior and real-world accuracy remain unverified.
