"""
OWNED BY M5. Run once: python knowledge/ingest.py
Builds chroma_db/ from a CURATED set of pages — do not crawl the full docs,
it will eat the build window. Commit chroma_db/ after this runs so the other
four teammates skip ingestion entirely.
"""

import chromadb
import requests
from bs4 import BeautifulSoup
from chromadb.utils import embedding_functions

from config import CHROMA_DIR, EMBED_MODEL

# ~15-25 pages: tutorial fundamentals + the stdlib modules the Optimizer
# agent needs to cite (Counter, lru_cache, heapq, bisect).
SOURCES = [
    "https://docs.python.org/3/tutorial/controlflow.html",
    "https://docs.python.org/3/tutorial/datastructures.html",
    "https://docs.python.org/3/tutorial/classes.html",
    "https://docs.python.org/3/tutorial/errors.html",
    "https://docs.python.org/3/library/collections.html",
    "https://docs.python.org/3/library/itertools.html",
    "https://docs.python.org/3/library/functools.html",
    "https://docs.python.org/3/library/heapq.html",
    "https://docs.python.org/3/library/bisect.html",
]

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100


def fetch_text(url: str) -> str:
    resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    main = soup.find("div", {"class": "body"}) or soup
    for tag in main(["script", "style", "nav"]):
        tag.decompose()
    return main.get_text(separator="\n", strip=True)


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return [c for c in chunks if c.strip()]


def main():
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    collection = client.get_or_create_collection(name="python_docs", embedding_function=embed_fn)

    doc_id = 0
    for url in SOURCES:
        try:
            text = fetch_text(url)
        except Exception as e:
            print(f"  SKIP {url}: {e}")
            continue

        title = url.rstrip("/").split("/")[-1].replace(".html", "").replace("-", " ")
        chunks = chunk_text(text)
        collection.add(
            ids=[f"doc_{doc_id + i}" for i in range(len(chunks))],
            documents=chunks,
            metadatas=[{"title": title, "url": url, "origin": "docs"} for _ in chunks],
        )
        doc_id += len(chunks)
        print(f"  OK {url} -> {len(chunks)} chunks")

    print(f"Done. {collection.count()} chunks persisted to {CHROMA_DIR}/")


if __name__ == "__main__":
    main()
