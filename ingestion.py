"""Document ingestion and chunking module for the RAG pipeline.

Loads .txt and .pdf documents from the documents/ directory, cleans text,
and splits into overlapping chunks according to the chunking strategy in
planning.md.
"""

from __future__ import annotations

from pathlib import Path

import pdfplumber


_TEXT_EXTENSIONS = {".txt", ".pdf"}


def load_text(path: Path) -> str:
    """Load plain text from a .txt file."""
    return path.read_text(encoding="utf-8")


def load_pdf(path: Path) -> str:
    """Extract text from a .pdf file using pdfplumber."""
    with pdfplumber.open(path) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n".join(pages)


def load_document(path: Path) -> str:
    """Load text from a .txt or .pdf file based on extension.

    Args:
        path: Path to the document file.

    Returns:
        The full text content of the document.

    Raises:
        ValueError: If the file extension is not .txt or .pdf.
    """
    ext = path.suffix.lower()
    if ext == ".txt":
        return load_text(path)
    if ext == ".pdf":
        return load_pdf(path)
    raise ValueError(f"Unsupported file type: {ext}")


def clean_text(text: str) -> str:
    """Normalize whitespace in raw document text.

    Replaces Windows-style line endings, strips trailing whitespace from
    each line, and collapses runs of 3+ consecutive blank lines down to 2
    to preserve paragraph breaks without excessive gaps.

    Args:
        text: Raw document text.

    Returns:
        Cleaned text with normalized whitespace.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\xa0", " ")
    lines = [line.strip() for line in text.split("\n")]
    cleaned: list[str] = []
    blank_count = 0
    for line in lines:
        if line == "":
            blank_count += 1
            if blank_count <= 2:
                cleaned.append(line)
        else:
            blank_count = 0
            cleaned.append(line)
    return "\n".join(cleaned).strip()


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> list[str]:
    """Split text into overlapping chunks of approximately chunk_size characters.

    Args:
        text: The full document text to chunk.
        chunk_size: Target size of each chunk in characters.
        overlap: Number of characters to overlap between consecutive chunks.

    Returns:
        A list of text chunks.

    Raises:
        ValueError: If chunk_size <= overlap.
    """
    if chunk_size <= overlap:
        raise ValueError(
            f"chunk_size ({chunk_size}) must be greater than overlap ({overlap})",
        )

    text = text.strip()
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    step = chunk_size - overlap
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        chunks.append(chunk)
        start += step

    return chunks


def load_all_documents(
    directory: Path,
    glob_pattern: str = "**/*",
) -> list[dict[str, str]]:
    """Load all supported documents from a directory.

    Args:
        directory: Path to the documents directory.
        glob_pattern: Glob pattern for filtering files.

    Returns:
        List of dicts with 'filename' and 'content' keys.
    """
    documents: list[dict[str, str]] = []
    for path in sorted(directory.glob(glob_pattern)):
        if not path.is_file() or path.suffix.lower() not in _TEXT_EXTENSIONS:
            continue
        try:
            content = load_document(path)
            documents.append({"filename": path.name, "content": content})
        except Exception as e:
            print(f"Warning: Failed to load {path.name}: {e}")
    return documents


def ingest_and_chunk(
    directory: Path,
    chunk_size: int = 1000,
    overlap: int = 100,
) -> list[dict[str, str | int]]:
    """Full ingestion pipeline: load, clean, and chunk all documents.

    Args:
        directory: Path to the documents directory.
        chunk_size: Target size of each chunk in characters.
        overlap: Number of characters to overlap between consecutive chunks.

    Returns:
        List of dicts with 'filename', 'chunk_id', and 'content' keys.
    """
    raw_docs = load_all_documents(directory)
    all_chunks: list[dict[str, str | int]] = []
    for doc in raw_docs:
        cleaned = clean_text(doc["content"])
        chunks = chunk_text(cleaned, chunk_size=chunk_size, overlap=overlap)
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "filename": doc["filename"],
                "chunk_id": i,
                "content": chunk,
            })
    return all_chunks
