import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

from embed_chunks import embed_and_store, retrieve
from ingestion import ingest_and_chunk

SAMPLE_QUERIES = [
    "What is OPT?",
    "How do I apply for CPT?",
    "What are the admission requirements for MSCS?",
    "What specializations are available in MSCS?",
    "What tax resources are available for international students?",
]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="RAG pipeline for MSCS international student questions",
    )
    parser.add_argument(
        "--skip-embed",
        action="store_true",
        help="Skip the embedding step (use ChromaDB as-is).",
    )
    args = parser.parse_args()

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

    if not args.skip_embed:
        print()
        stored = embed_and_store(chunks)
        skipped = len(chunks) - stored
        print(f"New chunks stored: {stored}")
        if skipped:
            print(f"Already indexed (skipped): {skipped} chunks")
    else:
        print("\nSkipping embedding (--skip-embed).")

    print()
    print("=" * 60)
    print("Sample queries (top 3 retrieved chunks per query)")
    print("=" * 60)

    for query in SAMPLE_QUERIES:
        print(f"\nQ: {query}")
        try:
            results = retrieve(query, top_k=3)
            for i, r in enumerate(results, 1):
                snippet = r["content"][:100].replace("\n", " ")
                print(f"  [{i}] {r['filename']}  (dist={r['distance']:.4f})")
                print(f"      {snippet}…")
        except ValueError as e:
            print(f"  (No results — {e})")


if __name__ == "__main__":
    main()
