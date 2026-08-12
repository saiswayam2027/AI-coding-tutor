"""
OWNED BY M5. Similarity search over the committed chroma_db/, k=4.

Optimization: the embedding model + Chroma collection are loaded once at
module import (a few hundred ms) and cached in module-level globals, not
reloaded on every retrieve() call — matters because concept/error/optimizer
may all call get_context() within one demo session.
"""

import chromadb
from chromadb.utils import embedding_functions

from config import CHROMA_DIR, EMBED_MODEL

_collection = None


def _get_collection():
    global _collection
    if _collection is None:
        embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = client.get_collection(name="python_docs", embedding_function=embed_fn)
    return _collection


def retrieve(query: str, k: int = 4) -> list[dict]:
    """Returns [{"text": str, "title": str, "url": str, "origin": "docs"}, ...]"""
    collection = _get_collection()
    results = collection.query(query_texts=[query], n_results=k)

    docs = []
    for text, meta in zip(results["documents"][0], results["metadatas"][0]):
        docs.append({
            "text": text,
            "title": meta.get("title", "Python Docs"),
            "url": meta.get("url", ""),
            "origin": "docs",
        })
    return docs
