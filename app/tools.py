# app/tools.py
import json, os
from functools import lru_cache

DATA_PATH = os.getenv("BOOKS_JSON", "data/book_summaries.json")

@lru_cache(maxsize=1)
def _load_books():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

@lru_cache(maxsize=1)
def _title_to_full_summary():
    books = _load_books()
    return {
        b["title"]: (b.get("full_summary") or b.get("short_summary") or "").strip()
        for b in books
    }

def get_summary_by_title(title: str) -> str:
    return _title_to_full_summary().get(
        title,
        "Unavailable summary for this title."
    )
