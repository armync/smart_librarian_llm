# rag/retriever.py
import os
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")
CHROMA_DIR = os.getenv("CHROMA_DIR", ".chroma")

client = OpenAI()
chroma = chromadb.PersistentClient(path=CHROMA_DIR, settings=Settings(anonymized_telemetry=False))
col = chroma.get_or_create_collection(name="book_summaries")

def _embed(text: str):
    return client.embeddings.create(model=EMBED_MODEL, input=text).data[0].embedding

def search(query: str, k=3):
    e = _embed(query)
    res = col.query(query_embeddings=[e], n_results=k, include=["metadatas","documents","distances"])
    hits = []
    for i in range(len(res["ids"][0])):
        md = res["metadatas"][0][i]
        hits.append({
            "metadata": md,
            "distance": res["distances"][0][i]
        })
    return hits
