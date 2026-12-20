# Amrit Nam Bot | Python, RAG, Telegram, ChromaDB, Whisper

## Three resume bullets

- Built a multilingual retrieval-augmented generation (RAG) assistant using Python, multilingual E5 and ChromaDB to search English, Hindi and Hinglish queries and return book and section citations.
- Integrated local Whisper transcription and FFmpeg with asynchronous Telegram handlers, bounded queues and SQLite feedback, enforcing 60-second and 4 MiB voice limits.
- Implemented source-index and evidence-span validation for structured LLM responses and verified the public build with 18 automated tests covering citation failures, indexing and bot behavior.

## Alternatives by role

- **ML evaluation** — Audited 68 machine-labelled development prompts by removing title hints, exposing a drop from 37 to 13 top-three source matches in an experimental ranking method.
- **Backend** — Added backpressure across queued and active Telegram work, isolated blocking inference in threads and tested overload handling without live API calls.
- **Applied AI** — Built a credential-free RAG walkthrough with real CPU retrieval, synthetic voice input and scripted claims, measuring 55.8 ms median warm retrieval on four synthetic passages.

Use the development result only when prepared to explain machine labels. Avoid claims about production traffic, answer accuracy or cloud deployment.
