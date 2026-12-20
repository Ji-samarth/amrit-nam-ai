import sqlite3
import subprocess
import tempfile
import time
from collections import OrderedDict, deque
from contextlib import closing
from pathlib import Path

from bot.speech import recognize
from engine.config import STATE
from engine.events import event


MAX_SECONDS = 60
MAX_BYTES = 4 * 1024 * 1024


class Limiter:
    """Sliding one-minute window. Active keys expire without storing names."""
    def __init__(self, maximum, capacity=5000):
        self.maximum = maximum
        self.capacity = capacity
        self.users = OrderedDict()

    def allow(self, key):
        now = time.monotonic()
        while self.users and next(iter(self.users.values()))[-1] <= now - 60:
            self.users.popitem(last=False)
        if key not in self.users and len(self.users) >= self.capacity:
            return False
        times = self.users.setdefault(key, deque())
        while times and times[0] <= now - 60:
            times.popleft()
        if len(times) >= self.maximum:
            return False
        times.append(now)
        self.users.move_to_end(key)
        return True


def feedback(answer_id=None, helpful=False):
    STATE.mkdir(mode=0o700, exist_ok=True, parents=True)
    with closing(sqlite3.connect(STATE / "feedback.sqlite3", timeout=3)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS votes (
            answer_id TEXT PRIMARY KEY, helpful INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
        if answer_id:
            db.execute("INSERT OR IGNORE INTO votes(answer_id, helpful) VALUES (?, ?)",
                       (answer_id, int(helpful)))


def transcribe(data):
    import numpy as np

    started = time.monotonic()
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Invalid audio size")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "voice.ogg"
        path.write_bytes(data)
        audio = subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file",
            "-f", "ogg", "-i", str(path), "-t", str(MAX_SECONDS + 1),
            "-ar", "16000", "-ac", "1", "-f", "s16le", "pipe:1",
        ], capture_output=True, timeout=15, check=True).stdout
    if not 0 < len(audio) <= MAX_SECONDS * 32000:
        raise ValueError("Invalid audio duration")
    samples = np.frombuffer(audio, dtype=np.int16).astype(np.float32) / 32768
    result = recognize(samples)
    event("voice", started)
    return result
