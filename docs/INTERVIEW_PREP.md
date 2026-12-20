# Interview prep

**Give me the short version.** I built a Telegram reading assistant for people who remember a concept but need the source. I used multilingual embeddings for search, local transcription for voice and a structured evidence check for generated answers. The hardest part was recognizing when my evaluation rewarded shortcuts.

**Why use RAG?** Readers need a page they can inspect. A vector index lets me update the collection independently of the generator. Retrieval mistakes can still deprive the generator of the right passage.

**Walk through a request.** Start in [the handler](../bot/telegram_bot.py). Follow [ask](../engine/answer.py) into [retrieve](../engine/retrieve.py). The query prefix differs from the passage prefix used by [the builder](../brain/embed.py). Cosine search returns text and metadata. The response contains one-based source positions. The validator resolves them against this request's hits and numbers references locally.

**Can an answer pass validation and still be wrong?** Yes. A claim saying “every Sunday” could quote a real sentence saying “every Saturday.” Span membership catches fabricated evidence. Entailment requires separate review.

**Why serialize inference?** Concurrent coroutines can share a heavy model without blocking the event loop. The lock limits competing CPU work, including a worker thread that continues after coroutine cancellation. Waiting requests may experience higher latency.

**What does 55.8 ms mean?** Median warm retrieval for 40 serial calls across four synthetic questions on four fictional passages. It excludes model loading, transcription, network and generation. The first query and larger indexes need separate measurements.

**How would you evaluate changes?** Collect naturally phrased questions, hide method names, deduplicate pooled passages, grade partial support and reserve a blind split. Compare Hit@K and MRR by language, graded relevance and unsupported-query rejection. See [the failed experiments](ENGINEERING_STORIES.md).

**What would you check before deployment?** Verify model and index compatibility, memory under simultaneous voice and text work, writable state, secret injection, provider privacy and a rollback to a known index. The heartbeat detects a stalled loop but cannot prove a provider is reachable.

**Show me a search that goes beyond keyword matching.** Ask “Who got vegetables for fixing the entrance?” In the [recorded run](../assets/walkthrough.gif), the first result mentions tomatoes and gate repair. The cosine score describes embedding similarity, not the probability of a correct answer.

**What would you do after an interrupted build?** Keep the last complete index in service, build in another fresh directory and verify the completion marker, count and embedding configuration before switching. The builder protects existing paths. Switching and rollback remain operator tasks.
