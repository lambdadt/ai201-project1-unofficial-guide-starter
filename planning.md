# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

<!-- What domain did you choose? Why is this knowledge valuable and hard to find through official channels? -->

A collection of official documents relevant to incoming and current international students in Georgia Tech's Master of Science in Computer Science (MSCS) program. This corpus includes information on admissions, program details, and degree completion requirements. It also contains documents particularly useful for international students, such as information on OPT, CPT, and taxes.

---

## Documents

<!-- List your specific sources: URLs, subreddit names, forum threads, or file descriptions.
     Aim for at least 10 sources that together cover different subtopics or perspectives within your domain. -->

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | MSCS Admissions | MSCS Handbook | https://www.cc.gatech.edu/sites/default/files/documents/2025/MSCS%20Handbook%202025.pdf |
| 2 | MSCS Admissions | MSCS Specializations | https://prod-cc.cc.gatech.edu/ms-computer-science-specializations |
| 3 | MSCS Admissions | MSCS Programme Info | https://www.cc.gatech.edu/degree-programs/master-science-computer-science |
| 4 | MSCS Admissions | Admission Requirements | https://www.cc.gatech.edu/ms-computer-science-admission-requirements |
| 5 | MSCS Admissions | Admissions FAQ | https://www.cc.gatech.edu/ms-computer-science-admissions-faq |
| 6 | Office of International Education | Optional Practical Training | https://isss.oie.gatech.edu/content/optional-practical-training |
| 7 | Office of International Education | Curricular Practical Training | https://isss.oie.gatech.edu/content/curricular-practical-training-cpt-georgia-tech |
| 8 | Finance | Tax Information | https://finaid.gatech.edu/manage-aid/tax-information |
| 9 | Office of International Education | Tax Resources for International Students | https://isss.oie.gatech.edu/content/tax-resources |
| 10 | Office of International Education | Travel Guidelines for International Students | https://isss.oie.gatech.edu/isss/travel |

---

## Chunking Strategy

<!-- How will you split documents into chunks?
     State your chunk size (in tokens or characters), overlap size, and explain why those
     numbers fit the structure of your documents.
     A review-heavy corpus warrants different chunking than a long FAQ. -->

**Chunk size:**
1000

**Overlap:**
100

**Reasoning:**
1000 - 2000 is a good chunk size in characters, and overlap should be 10-20% of the chunk size, according to <https://www.newline.co/@zaoyang/fixed-size-chunking-in-rag-pipelines-a-guide--af509f11>.

---

## Retrieval Approach

<!-- Which embedding model are you using (e.g., all-MiniLM-L6-v2 via sentence-transformers)?
     How many chunks will you retrieve per query (top-k)?
     If you were deploying this for real users and cost wasn't a constraint, what tradeoffs
     would you weigh in choosing a different embedding model — context length, multilingual
     support, accuracy on domain-specific text, latency? -->

**Embedding model:**
all-MiniLM-L6-v2

**Top-k:**
5

**Production tradeoff reflection:**
If cost weren't a constraint, I'd consider upgrading from all-MiniLM-L6-v2 (384-dimension, 256-token context window) to a larger model like BAAI/bge-large-en-v1.5 (1024-dimension, 512-token context window). The larger context window would better capture long FAQ entries and policy paragraphs without splitting them mid-sentence during embedding, and the higher-dimensional embeddings would improve retrieval precision for domain-specific queries that use specialized immigration or academic terminology. The tradeoff is increased latency and storage — larger embeddings mean a bigger vector index and slower similarity searches — but for a production system serving international students who need accurate, up-to-date answers about visas and degree requirements, the accuracy gain outweighs the performance cost.

---

## Evaluation Plan

<!-- List your 5 test questions with their expected correct answers.
     Questions should be specific enough that you can judge whether the system's response
     is right or wrong. "What are good dining halls?" is too vague.
     "What do students say about wait times at [dining hall name] during lunch?" is testable. -->

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |

---

## Anticipated Challenges

<!-- What could go wrong? Name at least two specific risks with reasoning.
     Consider: noisy or inconsistent documents, missing source attribution, off-topic
     retrieval, chunks that split key information across boundaries. -->

1.

2.

---

## Architecture

```
  documents/                   ingestion.py             sentence-            chromadb
  .txt + .pdf                  clean_text()             transformers
       |                            |                        |                   |
       v                            v                        v                   v
+----------------+   text   +------------+   chunks   +-------------+   vectors   +-----------+
|  DOCUMENT      | -------> | CHUNKING   | ---------> | EMBEDDING   | ----------> | VECTOR    |
|  INGESTION     |          |            |            |             |             | STORE     |
|                |          | chunk_size |            | all-MiniLM  |             |           |
| pdfplumber     |          | = 1000     |            | -L6-v2      |             | ChromaDB  |
| (for PDFs)     |          | overlap    |            |             |             |           |
|                |          | = 100      |            |             |             |           |
+----------------+          +------------+            +-------------+             +-----------+
                                                                                         |
                                                                                         | query
                                                                                         v
+----------------+                                                              +-----------+
|  GENERATION    |  <---------------------------------------------------------- | RETRIEVAL |
|                |                    top-k chunks                              |           |
| Groq API       |                                                              | top-k = 5 |
| (LLaMA/Mixtral)|                                                              |           |
+----------------+                                                              +-----------+
      |
      v
  answer
```

---

## AI Tool Plan

<!-- For each part of the pipeline below, describe:
     - Which AI tool you plan to use (Claude, Copilot, ChatGPT, etc.)
     - What you'll give it as input (which sections of this planning.md, which requirements)
     - What you expect it to produce
     - How you'll verify the output matches your spec

     "I'll use AI to help me code" is not a plan.
     "I'll give Claude my Chunking Strategy section and ask it to implement chunk_text()
     with my specified chunk size and overlap" is a plan. -->

**Milestone 3 — Ingestion and chunking:**

- **Tool**: OpenCode harness with DeepSeek V4 Pro
- **Input**: Gave it the Chunking Strategy (1000 chars, 100 overlap), the Documents table (9 `.txt` + 1 `.pdf`), and told it to use `pdfplumber` for PDFs.
- **Expected output**: An `ingestion.py` with functions to load/clean/chunk documents, wired into `main.py` to print chunk counts per file.
- **Verification**: Run `uv run main.py` — 10 documents loaded, 195 chunks. Spot-check a few chunks to see they aren't cut mid-word. (They were — fixed-size splits without paragraph awareness cut sentences in half.)

**Milestone 4 — Embedding and retrieval:**

- **Tool**: OpenCode harness with DeepSeek V4 Pro
- **Input**: Gave it the Retrieval Approach section (all-MiniLM-L6-v2, top-k=5), the Architecture diagram showing the embedding → ChromaDB → retrieval flow, and the chunk format from `ingestion.py` (`{filename, chunk_id, content}`). Also asked for incremental embedding (skip files already in DB) and an argparse `--skip-embed` flag.
- **Expected output**: An `embed_chunks.py` with `embed_and_store()` (embeds chunks with `SentenceTransformer`, stores in ChromaDB with filename/chunk_id metadata, skips already-indexed files) and `retrieve()` (embeds query, queries ChromaDB, returns top-k chunks with distances). Updated `main.py` to wire embedding after ingestion and run five sample queries (OPT, CPT, admissions, specializations, taxes).
- **Verification**: Fresh run stored 195 chunks and returned relevant results for all 5 queries (OPT query returned exclusively `oie_opt.txt` chunks). Second run showed `New chunks stored: 0, Already indexed (skipped): 195 chunks`. `--skip-embed` skipped embedding but still retrieved from existing DB. Distance scores were tight (0.74–1.04) indicating semantically focused retrieval across all query types.

**Milestone 5 — Generation and interface:**

- **Tool**: OpenCode harness with DeepSeek V4 Pro
- **Input**: Gave it the Architecture diagram (retrieval → Groq API generation → answer flow), the Retrieval Approach (top-k=5), and the following spec: (1) grounding enforcement — system prompt must use mandatory language ("MUST", "CRITICAL") to restrict answers to retrieved context only, with explicit instruction to say "I don't have enough information on that" for uncovered topics; (2) output format — a dict with `answer` (LLM-generated text) and `sources` (programmatically compiled from input chunks, not LLM-dependent); (3) Gradio interface — `gr.Blocks` with text input, answer output, and a source list showing filename, distance, and snippet for each retrieved chunk. Also asked for `main.py` to add `--query`, `--interactive`, and `--interface` CLI flags.
- **Expected output**: A `generate.py` with `generate_answer()` using Groq's `llama-3.3-70b-versatile` at temperature=0.2, max_tokens=1024, with a three-rule system prompt enforcing grounding and inline citations. Context formatted per-chunk with source headers. `_build_sources()` to compile source list programmatically from chunks — source attribution guaranteed in code, not left to the LLM. An `interface.py` with a Gradio Blocks app wiring `retrieve()` → `generate_answer()` and displaying the answer alongside formatted sources. Updated `main.py` with `--query`, `--interactive`, `--interface`, and `--top-k` flags; default mode runs all 5 sample queries through full retrieval + generation.
- **Verification**: Tested end-to-end on 3 queries. CPT query ("How do I apply for CPT?") — all claims cited with `[oie_cpt.txt]`, fully traceable to retrieved text. Admissions query ("What are the admission requirements?") — claims verified against documents (GRE requirement confirmed present in `mscs_admissions_requirements.txt`). Out-of-domain query ("What is the weather like in Atlanta?") — returned "I don't have enough information on that." confirming grounding is enforced, not merely suggested. Gradio interface imported cleanly (`build_interface()` returns `gr.Blocks` without errors).
