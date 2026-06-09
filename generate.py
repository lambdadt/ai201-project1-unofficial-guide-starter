"""LLM generation module for the RAG pipeline.

Builds a grounding prompt from retrieved chunks, calls the Groq API, and
returns a structured answer with programmatically-attributed sources.
"""

from __future__ import annotations

import os

from groq import Groq

SYSTEM_PROMPT = """You are a helpful assistant answering questions about Georgia Tech's MSCS program for international students.

CRITICAL RULES — YOU MUST FOLLOW THESE EXACTLY:

1. Answer using ONLY the information provided in the documents below. Do NOT use any outside knowledge, general training data, common sense, or facts you may have learned elsewhere.
2. If the documents do not contain enough information to answer the question, respond with exactly this sentence: "I don't have enough information on that." Do not elaborate or explain why.
3. Cite the source of each piece of information by putting the document filename in brackets, e.g. [oie_opt.txt].

These rules are mandatory. Violating them produces incorrect answers."""

USER_PROMPT_TEMPLATE = """Question: {query}

Documents:
{context}"""


def _build_context(chunks: list[dict[str, str | float]], max_chunks: int = 5) -> str:
    """Build a formatted context string from retrieved chunks.

    Args:
        chunks: List of retrieved chunk dicts with 'content' and 'filename' keys.
        max_chunks: Maximum number of chunks to include in the context.

    Returns:
        A formatted string with chunks delimited by source headers.
    """
    parts: list[str] = []
    for i, chunk in enumerate(chunks[:max_chunks]):
        filename = chunk.get("filename", "unknown")
        content = chunk.get("content", "")
        parts.append(f"--- [{i + 1}] {filename} ---\n{content}")
    return "\n\n".join(parts)


def _build_sources(
    chunks: list[dict[str, str | float]],
    max_sources: int = 5,
) -> list[dict[str, str | float]]:
    """Build a programmatic source list from the retrieved chunks.

    Source attribution is guaranteed because we compile the source list from
    the actual chunks passed to the LLM, not from whatever the LLM claims.

    Args:
        chunks: List of retrieved chunk dicts.
        max_sources: Maximum number of source entries to return.

    Returns:
        List of source dicts with 'filename', 'chunk_id', 'distance', and
        'snippet' (first 150 chars) keys.
    """
    sources: list[dict[str, str | float]] = []
    for chunk in chunks[:max_sources]:
        content = chunk.get("content", "")
        sources.append({
            "filename": chunk.get("filename", "unknown"),
            "chunk_id": chunk.get("chunk_id", -1),
            "distance": chunk.get("distance", 0.0),
            "snippet": content[:150].replace("\n", " "),
        })
    return sources


def generate_answer(
    query: str,
    chunks: list[dict[str, str | float]],
    model: str = "llama-3.3-70b-versatile",
    api_key: str | None = None,
) -> dict[str, str | list[dict[str, str | float]]]:
    """Generate a grounded answer from retrieved context using the Groq API.

    Args:
        query: The user's question.
        chunks: List of retrieved chunk dicts from embed_chunks.retrieve().
        model: Groq model name to use for generation.
        api_key: Groq API key. If None, reads from GROQ_API_KEY env var.

    Returns:
        A dict with:
            'answer': The LLM-generated answer string.
            'sources': List of source dicts (programmatically compiled from
                the retrieved chunks, not from LLM output).

    Raises:
        ValueError: If chunks list is empty or API key is not set.
    """
    if not chunks:
        raise ValueError("No chunks retrieved. Cannot generate answer without context.")

    key: str | None = api_key or os.getenv("GROQ_API_KEY")
    if not key:
        raise ValueError(
            "GROQ_API_KEY not set. Set it in .env or pass api_key explicitly.",
        )

    context: str = _build_context(chunks)
    user_prompt: str = USER_PROMPT_TEMPLATE.format(query=query, context=context)

    client: Groq = Groq(api_key=key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=1024,
    )

    answer: str = response.choices[0].message.content or ""

    # Sources are compiled programmatically from input chunks — this is the
    # grounding guarantee: regardless of what the LLM outputs, we control
    # which sources are displayed to the user.
    sources: list[dict[str, str | float]] = _build_sources(chunks)

    return {
        "answer": answer,
        "sources": sources,
    }
