"""Load local development settings once before resolving model and storage paths."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
DEFAULT_MODEL = "intfloat/multilingual-e5-large"
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", DEFAULT_MODEL)
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "spiritual_books")
DB_PATH = os.getenv("DB_PATH", "runtime/db")
STATE = Path(os.getenv("STATE_DIR", "runtime/state"))
