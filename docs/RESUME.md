# Amrit Nam Bot · Python, RAG, Telegram, ChromaDB, Whisper

- Built a Python retrieval-augmented generation (RAG) assistant using multilingual E5 and ChromaDB to search English, Hindi and Hinglish queries and cite book sections.
- Integrated FFmpeg and Whisper with asynchronous Telegram handlers, bounded queues and SQLite feedback, limiting voice input to 60 seconds and 4 MiB.
- Implemented source-index and evidence-span validation for LLM responses and verified the public build with 18 automated tests across retrieval, citations and bot behavior.

## Interview context

The [demo](DEMO.md) runs local transcription and retrieval on synthetic inputs. Claims are scripted. Discuss the [evaluation pitfalls](ENGINEERING_STORIES.md) when asked about accuracy. Avoid presenting repeated sample queries as distinct users.
