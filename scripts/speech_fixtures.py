"""Generate identical, synthetic test inputs for all speech providers on macOS."""
import json
import subprocess
import sys
from pathlib import Path

PHRASES = {
    "en": [
        "How does a Satguru guide a student?",
        "When should I practise Simran?",
        "What is the purpose of Bhajan?",
        "Can we listen to the Shabd?",
        "Why do people attend Satsang?",
        "What does Radha Soami mean?",
    ],
    "hi": [
        "सतगुरु हमें सही रास्ता कैसे दिखाते हैं?",
        "सिमरन किस समय करना चाहिए?",
        "भजन का क्या महत्व है?",
        "शब्द को कैसे सुन सकते हैं?",
        "सत्संग में जाने से क्या लाभ है?",
        "राधा स्वामी का क्या अर्थ है?",
    ],
    "mix": [
        "सतगुरु की guidance क्यों ज़रूरी है?",
        "daily सिमरन कैसे करूँ?",
        "भजन के लिए best time क्या है?",
        "शब्द पर focus कैसे करें?",
        "online सत्संग कैसे join करें?",
        "राधा स्वामी का meaning क्या है?",
    ],
}


def generate(root):
    root.mkdir(mode=0o700)
    rows = []
    for lang, phrases in PHRASES.items():
        for i, phrase in enumerate(phrases):
            path = root / f"{lang}{i}.aiff"
            voice = "Samantha" if lang == "en" else "Lekha"
            subprocess.run(["say", "-v", voice, "-o", str(path), phrase], check=True)
            wav = path.with_suffix(".wav")
            subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", "16000",
                            "-ac", "1", wav], check=True)
            if wav.stat().st_size < 16000:
                raise ValueError("Missing synthetic speech")
            rows.append(dict(lang=lang, term=i, text=phrase, file=wav.name))
    (root / "manifest.json").write_text(json.dumps(rows, ensure_ascii=False))


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
