# Reproduce the walkthrough

This recording predates the stricter full-sentence check. Current guided replies quote complete sentences in their original language.

[Watch the 70-second GIF](../assets/walkthrough.gif). Captions accompany actual local browser states. Frame durations were edited for readability, including the transcription wait. The GIF contains no audio. Only local inference runs during this demo.

| Time | Action | What to check |
|---|---|---|
| 0–16 s | Select the blue bowl question | The scripted sentence cites Harbor Journal, Page 1. Python checks the supplied span against a retrieved passage. |
| 16–25 s | Select रविवार को लोग पौधों के लिए क्या करते हैं? | Garden Notes, Page 4 ranks first. |
| 25–34 s | Select Saturday ko crew kya karti thi? | The English passage describes reflection on the pier. |
| 34–45 s | Click Transcribe with Whisper | The synthetic clip becomes the English blue bowl query. |
| 45–55 s | Select the ferry question | Despite high similarity, no timetable is present. A scripted empty claim list exercises fallback. |
| 55–70 s | Search “Who got vegetables for fixing the entrance?” | Garden Notes, Page 3 ranks first. No answer is generated. |

## Optional voice setup

In the activated Python environment, use FFmpeg and the macOS Samantha voice. Create the clip once. Reuse it on subsequent runs. The browser expects a cached Medium model in the default Whisper cache. If absent, the optional command below downloads the model from Whisper's upstream host.

```sh
# Optional first-time model download
python -c 'import whisper; whisper.load_model("medium", device="cpu")'
mkdir -p runtime
say -v Samantha -o runtime/bowl.aiff 'Where did the keeper put the blue bowl?'
ffmpeg -n -v error -i runtime/bowl.aiff -c:a libopus runtime/bowl.ogg
python -m demo --web
```

The web server binds to loopback. Only use synthetic audio at that path. Alternatively run `python -m demo` and enter `voice runtime/bowl.ogg` or a number from 1 to 5.

## Reproduce the synthetic checks

Run from the repository root with the [quick-start environment](../README.md). Use a fresh index path for each build. The builder refuses to overwrite an existing directory.

```sh
python -m unittest discover -s tests
python -m demo --check
python -m brain.embed samples runtime/demo-index
DB_PATH=runtime/demo-index python -m engine.evaluate --labels samples/labels.json
```

The check command reports top-one matches across repeated calls, median and nearest-rank p95 (38th of 40). The evaluator measures four distinct prompts against expected IDs. Hit@3 counts a match anywhere in the top three. MRR@3 averages reciprocal first-hit rank, assigning zero to misses. There are no negative labels in this sample. The fallback example does not measure unsupported-query detection.
