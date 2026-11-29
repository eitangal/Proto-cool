from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent.parent
STORAGE_DIR = Path(os.getenv("PROTOCOOL_STORAGE_DIR", str(BASE_DIR / "storage")))
ORIGINALS_DIR = STORAGE_DIR / "originals"
MARKDOWN_DIR = STORAGE_DIR / "markdown"
OUTPUTS_DIR = STORAGE_DIR / "outputs"
CHROMA_DIR = STORAGE_DIR / "chroma_db"
DB_PATH = STORAGE_DIR / "app.db"

for _d in (STORAGE_DIR, ORIGINALS_DIR, MARKDOWN_DIR, OUTPUTS_DIR, CHROMA_DIR):
    _d.mkdir(parents=True, exist_ok=True)
