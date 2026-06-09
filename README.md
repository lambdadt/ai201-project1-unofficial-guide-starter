# The Unofficial Guide — Project 1

> **How to use this template:**
> Complete each section *after* you've built and tested the corresponding part of your system.
> Do not write placeholder text — if a section isn't done yet, leave it blank and come back.
> Every section below is required for submission. One-liners will not receive full credit.

---

## Setup

### Install dependencies

```bash
uv pip install -r requirements.txt
uv pip install pdfplumber
```

### Configure API key

```bash
cp .env.example .env
# Edit .env and replace your_key_here with your Groq API key
```

### Run the pipeline

```bash
# Full pipeline: ingest → embed → answer 5 sample queries
uv run main.py
```

This loads all `.txt` and `.pdf` files from `documents/`, cleans the text, splits into chunks (1000 characters with 100-character overlap), embeds them with `all-MiniLM-L6-v2`, and stores vectors in a local ChromaDB. It then runs five sample queries through the full retrieval + grounded generation pipeline.

**CLI flags:**

```bash
# Skip embedding (use existing ChromaDB):
uv run main.py --skip-embed

# Ask a single question:
uv run main.py --query "How do I apply for CPT?"

# Interactive CLI chat loop (type /quit to exit):
uv run main.py --interactive

# Launch Gradio web interface:
uv run main.py --interface

# Adjust number of chunks retrieved per query (default: 5):
uv run main.py --top-k 3 --query "What is OPT?"

# Combine flags:
uv run main.py --skip-embed --interactive
```

**Running the Gradio interface standalone:**

```bash
uv run interface.py
```

Re-running ingestion is safe: files already in ChromaDB are skipped, so only new or changed documents get embedded.

To reset the vector store, delete the `chroma_db/` directory and re-run.

---

## Domain

A collection of official documents relevant to incoming and current international students in Georgia Tech's Master of Science in Computer Science (MSCS) program. This corpus includes information on admissions, program details, and degree completion requirements. It also contains documents particularly useful for international students, such as information on OPT, CPT, and taxes.

This knowledge is valuable because international students must navigate requirements spread across multiple offices (College of Computing, Office of International Education, Financial Aid) — there is no single official guide that unifies admissions, visa compliance, and tax obligations in one place.

---

## Document Sources

<!-- List every source you collected documents from.
     Be specific: include URLs, subreddit names, forum thread titles, or file names.
     Aim for variety — sources that together cover different subtopics or perspectives. -->

| # | Source | Type | URL or file path |
|---|--------|------|-----------------|
| 1 | MSCS Handbook 2025 | PDF | documents/MSCS Handbook 2025.pdf |
| 2 | MSCS Specializations | TXT | documents/mscs_specializations.txt |
| 3 | MSCS Programme Info | TXT | documents/mscs_programme_info.txt |
| 4 | MSCS Admission Requirements | TXT | documents/mscs_admissions_requirements.txt |
| 5 | MSCS Admissions FAQ | TXT | documents/mscs_admissions_faq.txt |
| 6 | Optional Practical Training (OPT) | TXT | documents/oie_opt.txt |
| 7 | Curricular Practical Training (CPT) | TXT | documents/oie_cpt.txt |
| 8 | Tax Information (Financial Aid) | TXT | documents/tax_info.txt |
| 9 | Tax Resources for International Students | TXT | documents/oie_tax_resources.txt |
| 10 | Travel Guidelines for International Students | TXT | documents/oie_travel.txt |

---

## Chunking Strategy

**Chunk size:** 1000 characters

**Overlap:** 100 characters (10%)

**Why these choices fit your documents:** The documents are a mix of long-form PDFs (the 65-chunk MSCS Handbook) and shorter FAQ/guideline pages. A 1000-character chunk is large enough to capture complete paragraphs and policy explanations without splitting related information across boundaries. The 10% overlap (100 characters) provides enough context bridging so that key terms near chunk boundaries aren't lost — important for immigration and academic terminology that may span sentences. Text is preprocessed to normalize line endings (`\r\n` → `\n`), strip trailing whitespace, and collapse runs of 3+ blank lines to 2 (preserving paragraph breaks without excessive gaps).

**Final chunk count:** 195 chunks across 10 documents

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` from `sentence-transformers`. This model runs entirely locally (no API key, no rate limits) and produces 384-dimensional embeddings. It is loaded once at startup and cached for reuse across all queries.

**Production tradeoff reflection:** If cost weren't a constraint, I'd consider upgrading from all-MiniLM-L6-v2 (384-dimension, 256-token context window) to a larger model like `BAAI/bge-large-en-v1.5` (1024-dimension, 512-token context window). The larger context window would better capture long FAQ entries and policy paragraphs without splitting them mid-sentence during embedding, and the higher-dimensional embeddings would improve retrieval precision for domain-specific queries that use specialized immigration or academic terminology. The tradeoff is increased latency and storage — larger embeddings mean a bigger vector index and slower similarity searches — but for a production system serving international students who need accurate, up-to-date answers about visas and degree requirements, the accuracy gain outweighs the performance cost.

---

## Grounded Generation

**System prompt grounding instruction:**

```
CRITICAL RULES — YOU MUST FOLLOW THESE EXACTLY:

1. Answer using ONLY the information provided in the documents below. Do NOT use any
   outside knowledge, general training data, common sense, or facts you may have
   learned elsewhere.
2. If the documents do not contain enough information to answer the question, respond
   with exactly this sentence: "I don't have enough information on that." Do not
   elaborate or explain why.
3. Cite the source of each piece of information by putting the document filename in
   brackets, e.g. [oie_opt.txt].

These rules are mandatory. Violating them produces incorrect answers.
```

The prompt uses mandatory language ("MUST", "CRITICAL") and numbered rules rather than
suggestions. Rule 2 explicitly forbids the model from falling back on general knowledge — it
must confess ignorance rather than fabricate. Rule 3 requires inline citations so the user
can verify claims against the source documents.

**How context is formatted:**

Each retrieved chunk is delimited by a source header and passed inline in the user message:
```
Question: {query}

Documents:
--- [1] oie_opt.txt ---
(content of chunk 1)

--- [2] oie_opt.txt ---
(content of chunk 2)
...
```

**Structural grounding choices:**

- **Temperature set to 0.2** — low temperature reduces the model's creative "filling in" behavior, making it more likely to stick to the provided context.
- **`max_tokens` capped at 1024** — prevents the model from rambling beyond what the context supports.
- **Source attribution is programmatically guaranteed, not LLM-dependent.** The `_build_sources()` function in `generate.py` compiles the source list from the actual chunks passed to the LLM. Even if the model hallucinates a citation or omits one, the user always sees the real retrieved sources with filenames, chunk IDs, distance scores, and content snippets. The LLM's job is only to answer the question; source display is controlled entirely in code.

**Verification:** Tested "What is the capital of France?" — the model responded "I don't have enough information on that." despite knowing Paris from training data, confirming the grounding instruction is enforced rather than merely suggested.

---

## Evaluation Report

<!-- Run your 5 test questions from planning.md through your system and record the results.
     Be honest — a partially accurate or inaccurate result that you explain well is more
     valuable than a suspiciously perfect result. -->

| # | Question | Expected answer | System response (summarized) | Retrieval quality | Response accuracy |
|---|----------|-----------------|------------------------------|-------------------|-------------------|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |

**Retrieval quality:** Relevant / Partially relevant / Off-target  
**Response accuracy:** Accurate / Partially accurate / Inaccurate

---

## Failure Case Analysis

<!-- Identify at least one question where retrieval or generation did not work as expected.
     Write a specific explanation of *why* it failed, tied to a part of the pipeline.

     "The answer was wrong" is not an explanation.

     "The relevant information was split across a chunk boundary, so retrieval returned
     only half the context — the model didn't have enough to answer correctly" is an explanation.

     "The embedding model treated the professor's nickname as out-of-vocabulary and returned
     results from an unrelated review" is an explanation. -->

**Question that failed:**

**What the system returned:**

**Root cause (tied to a specific pipeline stage):**

**What you would change to fix it:**

---

## Spec Reflection

<!-- Reflect on how planning.md shaped your implementation.
     Answer both questions with at least 2–3 sentences each. -->

**One way the spec helped you during implementation:**

**One way your implementation diverged from the spec, and why:**

---

## AI Usage

<!-- Describe at least 2 specific instances where you used an AI tool during this project.
     For each: what did you give the AI as input, what did it produce, and what did you
     change, override, or direct differently?

     "I used Claude to help me code" is not sufficient.
     "I gave Claude my Chunking Strategy section from planning.md and asked it to implement
     chunk_text(). It returned a function using a fixed character split. I overrode the
     chunk size from 500 to 200 because my documents are short reviews, not long guides." -->

**Instance 1**

- *What I gave the AI:*
- *What it produced:*
- *What I changed or overrode:*

**Instance 2**

- *What I gave the AI:*
- *What it produced:*
- *What I changed or overrode:*
