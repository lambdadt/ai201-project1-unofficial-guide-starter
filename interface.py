"""Gradio web interface for the MSCS Unofficial Guide RAG pipeline.

Provides a text-in/text-out query interface that retrieves relevant chunks
from ChromaDB, generates a grounded answer via the Groq API, and displays
programmatic source attribution.
"""

from __future__ import annotations

import os

import gradio as gr
from dotenv import load_dotenv

from embed_chunks import retrieve
from generate import generate_answer


def query_rag(user_query: str) -> tuple[str, str]:
    """Run the full RAG pipeline for a single query.

    Retrieves top-5 chunks, generates a grounded answer, and formats
    the response with programmatic source attribution.

    Args:
        user_query: The question typed by the user.

    Returns:
        A tuple of (answer_html, sources_text) for the Gradio outputs.
    """
    if not user_query.strip():
        return "Please enter a question.", ""

    try:
        chunks = retrieve(user_query, top_k=5)
    except ValueError:
        return (
            "No document index found. Run the ingestion + embedding pipeline first.",
            "",
        )

    try:
        result = generate_answer(user_query, chunks)
    except ValueError as e:
        return str(e), ""

    answer: str = result["answer"]
    sources: list[dict[str, str | float]] = result["sources"]

    # Format sources as a readable list
    source_lines: list[str] = []
    for i, src in enumerate(sources, 1):
        filename: str = str(src.get("filename", "unknown"))
        distance: float = float(src.get("distance", 0.0))
        snippet: str = str(src.get("snippet", ""))
        source_lines.append(f"**[{i}] {filename}** (distance: {distance:.3f})")
        source_lines.append(f"> {snippet}")
        source_lines.append("")

    sources_text: str = "\n".join(source_lines) if source_lines else "No sources found."

    return answer, sources_text


def build_interface() -> gr.Blocks:
    """Build and return the Gradio Blocks interface.

    Returns:
        A Gradio Blocks app configured with the query interface.
    """
    with gr.Blocks(title="MSCS Unofficial Guide") as app:
        gr.Markdown(
            "# MSCS Unofficial Guide\n"
            "Ask questions about Georgia Tech's MSCS program for "
            "international students.",
        )

        with gr.Row():
            query_input = gr.Textbox(
                label="Your question",
                placeholder="e.g. How do I apply for CPT?",
                scale=4,
            )
            submit_btn = gr.Button("Ask", variant="primary", scale=0)

        answer_output = gr.Textbox(
            label="Answer",
            lines=8,
            interactive=False,
        )

        sources_output = gr.Markdown(
            label="Sources",
        )

        gr.Markdown(
            "---\n"
            "*Answers are generated from official Georgia Tech documents "
            "and OIE resources. Sources are displayed programmatically — "
            "the exact documents retrieved for this query.*",
        )

        submit_btn.click(
            fn=query_rag,
            inputs=[query_input],
            outputs=[answer_output, sources_output],
        )
        query_input.submit(
            fn=query_rag,
            inputs=[query_input],
            outputs=[answer_output, sources_output],
        )

    return app


def main() -> None:
    """Launch the Gradio interface."""
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        print("Warning: GROQ_API_KEY not set. Answers will fail until it is configured.")
        print("  cp .env.example .env  and add your key.")
    app = build_interface()
    app.launch()


if __name__ == "__main__":
    main()
