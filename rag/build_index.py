# rag/build_index.py
import json, os
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")
CHROMA_DIR = os.getenv("CHROMA_DIR", ".chroma")

client = OpenAI()

chroma = chromadb.PersistentClient(
    path=CHROMA_DIR,
    settings=Settings(anonymized_telemetry=False)
)
col = chroma.get_or_create_collection(name="book_summaries")

with open("data/book_summaries.json", "r", encoding="utf-8") as f:
    books = json.load(f)

def sanitize_metadata(item: dict) -> dict:
    md = {}
    for k, v in item.items():
        if isinstance(v, (str, int, float, bool)) or v is None:
            md[k] = v
        elif isinstance(v, list):
            md[k] = ", ".join(str(x) for x in v)
        elif isinstance(v, dict):
            md[k] = json.dumps(v, ensure_ascii=False)
        else:
            md[k] = str(v)
    return md

existing = set(col.get(ids=None)["ids"])
to_add = [b for b in books if b["title"] not in existing]

if to_add:
    docs = [
        f"{b['title']}\n{b['short_summary']}\nThemes: {', '.join(b['themes'])}"
        for b in to_add
    ]
    embs = [
        client.embeddings.create(model=EMBED_MODEL, input=t).data[0].embedding
        for t in docs
    ]
    col.add(
        ids=[b["title"] for b in to_add],
        documents=docs,
        metadatas=[sanitize_metadata(b) for b in to_add],
        embeddings=embs
    )
    print(f"Loaded {len(to_add)} items.")
else:
    print("Collection already up to date.")
