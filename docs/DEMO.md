# Record the local walkthrough

For browser recording, use the commands below and open http://127.0.0.1:8765. The browser voice button requires cached Whisper Medium weights in the default cache. Play the synthetic clip, then click **Transcribe with Whisper**. Choose the remaining questions by their text. Keep the scripted disclosure visible throughout. For a terminal recording instead, replace the last command with `python -m demo`.

Use a clean terminal with a short prompt and a font that renders Devanagari. From the activated environment on macOS, create synthetic speech in a fresh ignored directory. Reuse the existing clip for a second take.

```sh
mkdir -p runtime
say -v Samantha -o runtime/bowl.aiff 'Where did the keeper put the blue bowl?'
ffmpeg -v error -i runtime/bowl.aiff -c:a libopus runtime/bowl.ogg
python -m demo --web
```

Terminal only — wait for the menu. Enter **voice runtime/bowl.ogg** without quotes. Whisper loads on first use. Rehearse once before recording. If a transcript differs from the guided prompt, the demo shows free search results. Use **1** to display the exact fixture separately.

## 80-second script

| Time | Action and narration |
|---|---|
| 0–10s | Show the menu. “This assistant helps readers find a passage when they remember the idea but don't know the page. These two books are fictional.” |
| 10–27s | Play the synthetic clip and enter the voice command. “Whisper transcribes this audio locally. E5 retrieves the passage about the blue bowl. The scripted answer points back to Harbor Journal, page one.” Trim waiting time visibly if needed. |
| 27–39s | **2** Who received the first tomatoes? “The neighbours repaired the gate. The reference comes from the retrieved record.” |
| 39–51s | **3** रविवार को लोग पौधों के लिए क्या करते हैं? “Here the question and supporting text are both in Hindi.” |
| 51–64s | **4** Saturday ko crew kya karti thi? “A Roman Hindi question finds the English passage about Saturday reflection.” |
| 64–80s | **5** When does the ferry depart? “The closest passage still has no timetable. This case supplies zero supported claims. The validator returns a fallback. In the Telegram version a hosted model proposes those claims.” |

Capture five stills — menu, voice transcript with citation, Hindi answer, Hinglish query with English evidence, and ferry scores with fallback. Crop shell prompts and notifications. Label the video “Synthetic data · scripted claims · live local retrieval”.
