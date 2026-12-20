"""Lazy optional CPU recognizers. All accept mono float32 PCM at 16 kHz."""
import os
from functools import lru_cache
from threading import Lock

_lock = Lock()


@lru_cache(maxsize=1)
def speech_model():
    provider = os.getenv("ASR_PROVIDER", "whisper")
    name = os.getenv("WHISPER_MODEL", "medium")
    if provider == "whisper":
        import whisper

        model = whisper.load_model(name, device="cpu")

        def decode(samples):
            return model.transcribe(samples, language=None, fp16=False, verbose=None)["text"]

    elif provider == "faster-whisper":
        from faster_whisper import WhisperModel

        model = WhisperModel(name, device="cpu", compute_type="int8",
                             cpu_threads=int(os.getenv("ASR_THREADS", "4")))

        def decode(samples):
            segments, _ = model.transcribe(samples, beam_size=1, vad_filter=False)
            return "".join(segment.text for segment in segments)

    elif provider == "qwen":
        import torch
        from qwen_asr import Qwen3ASRModel

        model = Qwen3ASRModel.from_pretrained(
            os.environ["QWEN_ASR_PATH"], dtype=torch.float32, device_map="cpu",
            max_new_tokens=128, max_inference_batch_size=1,
        )

        def decode(samples):
            return model.transcribe(audio=(samples, 16000), language=None)[0].text

    else:
        raise ValueError("Unsupported ASR_PROVIDER")
    return decode


def recognize(samples):
    # A cancelled to_thread call can keep running after its asyncio lock releases.
    with _lock:
        return speech_model()(samples).strip()
