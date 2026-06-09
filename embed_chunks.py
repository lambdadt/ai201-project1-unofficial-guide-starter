"""Embedding and retrieval module for the RAG pipeline.

Embeds text chunks using sentence-transformers (all-MiniLM-L6-v2),
stores vectors in ChromaDB with source metadata, and retrieves the
top-k most relevant chunks for a given query.
"""

from __future__ import annotations

from pathlib import Path

import chromadb
from chromadb.api.models.Collection import Collection
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "mscs_docs"
DEFAULT_TOP_K = 5

_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    """Load and cache the sentence-transformers embedding model."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def _get_stored_filenames(collection: Collection) -> set[str]:
    """Return the set of filenames already stored in a ChromaDB collection.

    Args:
        collection: A ChromaDB collection.

    Returns:
        Set of filename strings already present as metadata in the collection.
    """
    if collection.count() == 0:
        return set()
    results = collection.get(include=["metadatas"])
    metadatas: list[dict[str, str | int]] = results.get("metadatas", [])
    return {m["filename"] for m in metadatas if "filename" in m}


def embed_and_store(
    chunks: list[dict[str, str | int]],
    persist_dir: str | Path = "./chroma_db",
    collection_name: str = COLLECTION_NAME,
) -> int:
    """Embed text chunks and store vectors in ChromaDB with source metadata.

    Skips files whose filename already exists in the collection so that
    re-running the pipeline only indexes new or changed documents.

    Args:
        chunks: List of dicts with 'filename', 'chunk_id', and 'content' keys
            (as produced by ingestion.ingest_and_chunk).
        persist_dir: Directory for ChromaDB persistent storage.
        collection_name: Name of the ChromaDB collection.

    Returns:
        The number of newly stored chunks (0 if every file was already indexed).

    Raises:
        ValueError: If chunks list is empty.
    """
    if not chunks:
        raise ValueError("No chunks to embed.")

    client = chromadb.PersistentClient(path=str(persist_dir))

    try:
        collection: Collection = client.get_collection(name=collection_name)
    except Exception:
        collection = client.create_collection(name=collection_name)

    existing_filenames: set[str] = _get_stored_filenames(collection)

    new_chunks: list[dict[str, str | int]] = [
        c for c in chunks if c["filename"] not in existing_filenames
    ]

    if not new_chunks:
        return 0

    model: SentenceTransformer = _get_model()
    texts: list[str] = [chunk["content"] for chunk in new_chunks]
    embeddings: list[list[float]] = model.encode(texts).tolist()

    ids: list[str] = [
        f"{chunk['filename']}_{chunk['chunk_id']}" for chunk in new_chunks
    ]
    metadatas: list[dict[str, str | int]] = [
        {"filename": chunk["filename"], "chunk_id": chunk["chunk_id"]}
        for chunk in new_chunks
    ]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    return len(new_chunks)


def retrieve(
    query: str,
    persist_dir: str | Path = "./chroma_db",
    collection_name: str = COLLECTION_NAME,
    top_k: int = DEFAULT_TOP_K,
) -> list[dict[str, str | float]]:
    """Retrieve top-k most relevant chunks for a query.

    Args:
        query: The search query string.
        persist_dir: Directory where ChromaDB data is persisted.
        collection_name: Name of the ChromaDB collection.
        top_k: Number of chunks to retrieve.

    Returns:
        List of dicts with 'content', 'filename', 'chunk_id', and 'distance'
        keys, ordered by relevance (closest match first).

    Raises:
        ValueError: If the collection does not exist (embed_and_store must be
            run first).
    """
    client: chromadb.PersistentClient = chromadb.PersistentClient(path=str(persist_dir))

    try:
        collection: Collection = client.get_collection(name=collection_name)
    except Exception:
        raise ValueError(
            f"Collection '{collection_name}' not found in {persist_dir}. "
            "Run embed_and_store() first.",
        )

    model: SentenceTransformer = _get_model()
    query_embedding: list[list[float]] = model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k,
    )

    ids: list[str] = results.get("ids", [[]])[0]
    distances: list[float] = results.get("distances", [[]])[0]
    metadatas: list[dict[str, str | int]] = results.get("metadatas", [[]])[0]
    documents: list[str] = results.get("documents", [[]])[0]

    retrieved: list[dict[str, str | float]] = []
    for i in range(len(ids)):
        retrieved.append({
            "content": documents[i] if i < len(documents) else "",
            "filename": metadatas[i].get("filename", "") if i < len(metadatas) else "",
            "chunk_id": metadatas[i].get("chunk_id", -1) if i < len(metadatas) else -1,
            "distance": distances[i] if i < len(distances) else 0.0,
        })

    return retrieved
