# Version 1 publication checklist

## Local release checks

- [x] Independent local Git repository with a fresh history and no configured remote.
- [x] Review the file inventory, scan for credentials and personal paths, and restrict demonstration data to synthetic JSON.
- [x] Install the pinned macOS ARM64 environment with Python 3.11 using cached packages. Check dependencies and run 18 tests.
- [x] Run Ruff 0.11.12, check Markdown file links and verify the five guided examples.
- [x] Exercise synthetic English speech through FFmpeg, Whisper and E5. Human voice quality remains unmeasured here.
- [x] Review Docker inputs, non-root user, health command and module paths. The worker expects a populated runtime index. The image excludes the samples, builder and demo.

## Before publishing

- [x] Apply MIT to original code and review [direct dependency terms](THIRD_PARTY.md).
- [x] Review and embed the [captioned walkthrough](../assets/walkthrough.gif).
- [ ] Review the final Git tree and author metadata again after any edits. Confirm publication approval before creating a remote or pushing.
- [ ] Before advertising container support, build and test the image on the target architecture. Docker was unavailable locally. Confirm cache and state ownership for UID 10001 and supply the index via a writable runtime copy.
- [ ] Before claiming connected operation, separately authorize and verify Telegram and Groq with synthetic content. Avoid overlapping pollers.

## Proposed topics

python, rag, retrieval-augmented-generation, semantic-search, multilingual-nlp, information-retrieval, chromadb, whisper, telegram-bot, speech-recognition, hindi, hinglish
