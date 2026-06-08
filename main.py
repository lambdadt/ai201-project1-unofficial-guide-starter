import os
from pathlib import Path

from dotenv import load_dotenv

from ingestion import ingest_and_chunk


def main() -> None:
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        print("Warning: GROQ_API_KEY not set. Set it in .env (see .env.example).")

    documents_dir = Path("documents")
    chunks = ingest_and_chunk(documents_dir, chunk_size=1000, overlap=100)

    filenames = sorted({c["filename"] for c in chunks})
    print(f"Documents loaded: {len(filenames)}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Chunk size: 1000 chars, Overlap: 100 chars")
    print()
    for fname in filenames:
        count = sum(1 for c in chunks if c["filename"] == fname)
        print(f"  {fname}: {count} chunks")


if __name__ == "__main__":
    main()
