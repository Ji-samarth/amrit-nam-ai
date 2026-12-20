"""Check event-loop heartbeat without contacting Telegram."""
import time
from bot.runtime import STATE


def healthy():
    try:
        return 0 <= time.time() - (STATE / "heartbeat").stat().st_mtime < 60
    except OSError:
        return False


if __name__ == "__main__":
    raise SystemExit(0 if healthy() else 1)
