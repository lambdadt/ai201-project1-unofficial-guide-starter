# AGENTS.md — AI201 Project 1: The Unofficial Guide

## Project Overview

A RAG (Retrieval-Augmented Generation) pipeline that answers questions about Georgia Tech's MSCS program for international students. The pipeline ingests text documents, chunks them, embeds with `sentence-transformers`, stores vectors in `chromadb`, retrieves relevant chunks, and generates grounded answers via the Groq API.

Python 3.12+. Virtual environment at `.venv/`. Dependencies managed with `pip` + `requirements.txt`.

---

## Build / Lint / Test Commands

### Environment setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run the pipeline

```bash
python main.py
```

### Linting (ruff)

```bash
# Install ruff if not already available
pip install ruff

# Check for issues (no auto-fix)
ruff check .

# Auto-fix safe issues
ruff check --fix .

# Format code
ruff format .
```

### Testing (pytest)

```bash
# Install pytest if not already available
pip install pytest

# Run all tests
pytest

# Run a single test file
pytest tests/test_chunking.py

# Run a single test function
pytest tests/test_chunking.py::test_chunk_text

# Run with verbose output
pytest -v

# Run only tests matching a keyword
pytest -k "retrieval"
```

### Type checking (mypy or pyright)

```bash
pip install mypy
mypy .
```

### Environment variables

Copy `.env.example` to `.env` and set `GROQ_API_KEY`. Never commit `.env`.

```bash
cp .env.example .env
```

---

## Project Structure

```
.
├── main.py                  # Entry point — orchestrates the RAG pipeline
├── documents/               # Source text files (.txt, .pdf) for the corpus
├── pyproject.toml           # Project metadata (dependencies are in requirements.txt)
├── requirements.txt         # Pinned dependencies
├── .venv/                   # Virtual environment (gitignored)
├── .env.example             # Template for API keys
├── planning.md              # Project spec — architecture, evaluation plan, etc.
├── README.md                # Submission template with rubric sections
└── tests/                   # Test files (create this directory)
```

---

## Code Style Guidelines

### Formatting

- **Formatter**: ruff. Use `ruff format .` before committing.
- **Line length**: 100 characters (configured in `pyproject.toml` as `[tool.ruff] line-length = 100`).
- **Indentation**: 4 spaces. No tabs.
- **Trailing commas**: Use trailing commas in multi-line collections, dicts, and call expressions.
- **Blank lines**: Two blank lines between top-level definitions. One blank line between methods.
- **Triple-quoted strings**: Use `"""` for docstrings, `'''` only to avoid backslash-escaping internal quotes.

### Imports

- **Order**: standard library → third-party → local. One blank line between each group.
- **Style**: Use `import module` for modules, `from module import Name` for specific names. Avoid `from module import *`.
- **Local imports**: Use explicit relative imports within the project (`from .chunking import chunk_text`).

### Types

- Use type hints on all function signatures and public module-level variables.
- Use `from __future__ import annotations` at the top of each file for PEP 604-style unions (`str | None` instead of `Optional[str]`).
- Prefer built-in generics: `list[str]` over `List[str]` (Python 3.12+ compatible).
- For complex types, define aliases (e.g., `ChunkList = list[dict[str, str]]`).

### Naming Conventions

- **Modules/files**: `snake_case` (e.g., `vector_store.py`, `embed_chunks.py`).
- **Functions**: `snake_case` (e.g., `chunk_text()`, `generate_answer()`).
- **Classes**: `PascalCase` (e.g., `VectorStore`, `DocumentLoader`).
- **Constants**: `UPPER_SNAKE_CASE` at module level (e.g., `DEFAULT_CHUNK_SIZE = 500`).
- **Private helpers**: Prefix with single underscore (e.g., `_tokenize()`).
- **Variables**: `snake_case`. Avoid single-letter names except in comprehensions or short loops (`i`, `ch`).

### Error Handling

- Let exceptions propagate from library calls rather than swallowing them silently.
- When catching exceptions, catch the most specific type possible (e.g., `FileNotFoundError`, not `Exception`).
- Use `try/finally` for resource cleanup (files, DB connections). Prefer context managers (`with`).
- Validate API keys and required env vars early (at import or startup), raising a clear `ValueError` if missing.
- Add meaningful error messages that include the problematic value or path.

### Docstrings

- Use Google-style docstrings with Args, Returns, and Raises sections.
- Every public function and class must have a docstring.
- Module-level docstrings at the top of each file describing the module's purpose.

```python
def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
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
```

### General Practices

- Follow existing patterns. If a file uses a particular style for logging or config, match it.
- Keep functions small and single-purpose. If a function exceeds ~40 lines, consider splitting it.
- API keys and secrets are loaded from environment variables via `python-dotenv` / `os.getenv()`. Never hardcode or commit them.
- The `.env` file is gitignored. Use `.env.example` as a template.
- Prefer `pathlib.Path` over `os.path` for file operations.
- Use f-strings for string formatting. Prefer `logging` over `print` once the pipeline grows beyond a single script.

### Dependencies

- Add new dependencies to `requirements.txt` with a pinned version (`>=` or `==`).
- The core stack: `sentence-transformers`, `chromadb`, `groq`, `python-dotenv`.
- Optional: `pdfplumber` for PDF ingestion, `gradio` or `streamlit` for a query UI.

### Testing

- Put tests in a `tests/` directory at the project root.
- Name test files `test_<module>.py` and test functions `test_<behavior>`.
- Use pytest fixtures for shared setup (e.g., a temporary vector DB, sample documents).
- Test each pipeline stage independently: chunking, embedding, retrieval, and generation.
- For generation tests, mock the Groq API client rather than hitting the real API.

---

## Key Notes for Agents

- This is a **course project starter template**. The student writes the implementation. Do not write code in `main.py` on your own initiative unless asked.
- `planning.md` contains the student's design decisions (chunking strategy, embedding model, top-k, etc.). Read it before implementing any pipeline stage.
- `README.md` is the submission template with required rubric sections. Fill it out only when the student asks.
- Documents live in `documents/` as `.txt` and `.pdf` files. Use `pathlib.Path("documents").glob("**/*.txt")` to iterate over them.
- The Groq API key is loaded from `os.getenv("GROQ_API_KEY")`. Always check it's set before making API calls.
