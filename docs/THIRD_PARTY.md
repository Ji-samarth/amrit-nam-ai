# Distribution scope

The [MIT license](../LICENSE) covers original project code. This source release references dependencies by name and version. It ships no third-party packages, model weights, FFmpeg builds, voice recordings or private reading material.

| Direct dependencies | License reported by installed metadata or notices |
|---|---|
| ChromaDB, Groq Python SDK, Sentence Transformers, Transformers | Apache-2.0 |
| NumPy, python-dotenv, PyTorch | BSD-3-Clause for core code. Wheels may include separately licensed components. |
| openai-whisper | MIT |
| python-telegram-bot | LGPL-3.0-only |

The [multilingual E5-large model card](https://huggingface.co/intfloat/multilingual-e5-large) identifies MIT terms. See the [Whisper repository](https://github.com/openai/whisper) for code and model terms. The speech example uses locally generated test input. The GIF contains only the browser view and captions.

The application imports the unmodified Telegram library separately and invokes FFmpeg as a subprocess. Retain applicable notices and review the LGPL obligations for replacement, modifications and corresponding source before distributing a bundled application or image. [FFmpeg licensing](https://ffmpeg.org/legal.html) depends on build options. The Dockerfile installs third-party components at build time.

This review covers the source release and direct default dependencies. Recheck transitive packages, optional providers, model terms, service terms and media rights before distributing binaries or operating a hosted service.
