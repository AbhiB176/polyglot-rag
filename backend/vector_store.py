"""
ChromaDB multi-collection vector store for Polyglot-RAG.

Collections:
  - python_docs   → Python documentation chunks
  - java_docs     → Java documentation chunks
  - js_docs       → JavaScript documentation chunks
"""

from __future__ import annotations

import os
from typing import Optional

import chromadb
from chromadb.config import Settings

# ── Persistence path (override via CHROMADB_DIR env var) ──────────────────────
PERSIST_DIR = os.getenv("CHROMADB_DIR", os.path.join(os.path.dirname(__file__), "..", "data", "chromadb"))

# ── Collection names ──────────────────────────────────────────────────────────
COLLECTIONS = ("python_docs", "java_docs", "js_docs")

# ── Singleton client ──────────────────────────────────────────────────────────
_client: Optional[chromadb.ClientAPI] = None


def _get_client() -> chromadb.ClientAPI:
    """Return (or create) a persistent ChromaDB client."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=PERSIST_DIR,
            settings=Settings(anonymized_telemetry=False),
        )
    return _client


def get_collection(name: str) -> chromadb.Collection:
    """Get or create a named collection."""
    if name not in COLLECTIONS:
        raise ValueError(f"Unknown collection '{name}'. Choose from: {COLLECTIONS}")
    return _get_client().get_or_create_collection(name=name)


def search(collection_name: str, query: str, k: int = 5) -> list[dict]:
    """
    Semantic search against a ChromaDB collection.

    Returns a list of dicts, each with keys: id, document, metadata, distance.
    """
    col = get_collection(collection_name)

    # Guard against empty collections
    if col.count() == 0:
        return []

    results = col.query(query_texts=[query], n_results=min(k, col.count()))

    docs: list[dict] = []
    for i in range(len(results["ids"][0])):
        docs.append(
            {
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": (results["metadatas"][0][i] or {}) if results["metadatas"] else {},
                "distance": results["distances"][0][i] if results["distances"] else None,
            }
        )
    return docs


def add_documents(
    collection_name: str,
    documents: list[str],
    metadatas: list[dict] | None = None,
    ids: list[str] | None = None,
) -> None:
    """Add documents to a collection (for initial data loading)."""
    col = get_collection(collection_name)

    import uuid
    if ids is None:
        ids = [str(uuid.uuid4()) for _ in range(len(documents))]

    BATCH_SIZE = 1000
    for i in range(0, len(documents), BATCH_SIZE):
        end = i + BATCH_SIZE
        batch_docs = documents[i:end]
        batch_metas = metadatas[i:end] if metadatas else None
        batch_ids = ids[i:end]
        
        col.add(documents=batch_docs, metadatas=batch_metas, ids=batch_ids)
