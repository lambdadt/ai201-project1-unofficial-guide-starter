import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

from embed_chunks import embed_and_store, retrieve
from generate import generate_answer
from ingestion import ingest_and_chunk

SAMPLE_QUERIES = [
    "What is OPT?",
    "How do I apply for CPT?",
    "What are the admission requirements for MSCS?",
    "What specializations are available in MSCS?",
    "What tax resources are available for international students?",
]


def _run_ingestion(skip_embed: bool) -> None:
    """Run document ingestion, chunking, and embedding."""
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

    if not skip_embed:
        print()
        stored = embed_and_store(chunks)
        skipped = len(chunks) - stored
        print(f"New chunks stored: {stored}")
        if skipped:
            print(f"Already indexed (skipped): {skipped} chunks")
    else:
        print("\nSkipping embedding (--skip-embed).")


def _answer_query(query: str, top_k: int = 5) -> None:
    """Retrieve chunks and generate a grounded answer for a single query."""
    try:
        chunks = retrieve(query, top_k=top_k)
    except ValueError as e:
        print(f"Cannot retrieve: {e}")
        return

    print(f"Retrieved {len(chunks)} chunks.")
    try:
        result = generate_answer(query, chunks)
    except ValueError as e:
        print(f"Generation failed: {e}")
        return

    print()
    print("=" * 60)
    print(f"Q: {query}")
    print("=" * 60)
    print()
    print(result["answer"])
    print()
    print("Sources:")
    for i, src in enumerate(result["sources"], 1):
        print(f"  [{i}] {src['filename']}  (distance={src['distance']:.4f})")
        snippet = str(src.get("snippet", ""))[:120]
        print(f"      {snippet}…")


def _run_sample_queries(top_k: int = 5) -> None:
    """Run all sample queries with full generation."""
    for query in SAMPLE_QUERIES:
        _answer_query(query, top_k=top_k)
        print()


def _interactive_loop(top_k: int = 5) -> None:
    """Run an interactive CLI query loop."""
    print("MSCS Unofficial Guide — Interactive Mode")
    print("Type your question, or /quit to exit.")
    print()
    while True:
        try:
            query = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if query.lower() in ("/quit", "/exit", "/q"):
            break
        if not query:
            continue
        _answer_query(query, top_k=top_k)
        print()


def _launch_interface() -> None:
    """Launch the Gradio web interface."""
    import interface  # noqa: F811

    interface.main()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="RAG pipeline for MSCS international student questions",
    )
    parser.add_argument(
        "--skip-embed",
        action="store_true",
        help="Skip the embedding step (use ChromaDB as-is).",
    )
    parser.add_argument(
        "--query",
        type=str,
        metavar="QUESTION",
        help="Run a single question through the full RAG pipeline.",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Start an interactive CLI query loop.",
    )
    parser.add_argument(
        "--interface",
        action="store_true",
        help="Launch the Gradio web interface.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of chunks to retrieve per query (default: 5).",
    )
    args = parser.parse_args()

    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        print("Warning: GROQ_API_KEY not set. Set it in .env (see .env.example).")

    # Interface mode skips ingestion entirely
    if args.interface:
        _launch_interface()
        return

    # Always run ingestion first (except --interface, handled above)
    _run_ingestion(skip_embed=args.skip_embed)

    if args.query:
        print()
        _answer_query(args.query, top_k=args.top_k)
    elif args.interactive:
        print()
        _interactive_loop(top_k=args.top_k)
    else:
        # Default: run sample queries with full generation
        print()
        _run_sample_queries(top_k=args.top_k)


if __name__ == "__main__":
    main()
