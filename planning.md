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
| 1 | How long can I work on OPT, and what happens if I'm unemployed? | Post-completion OPT is 12 months. Students get a 90-day unemployment allowance — days start accruing from the approved OPT start date on the EAD card if the student has no employment. Exceeding 90 days of unemployment terminates the OPT authorization. Students become eligible for another 12 months at each higher degree level. |
| 2 | What are the eligibility requirements to apply for CPT at Georgia Tech? | Must have completed at least one full academic year (fall + spring) of full-time enrollment inside the U.S. Must have completed sufficient coursework in the major. Must have permission from the academic program. Transfer students can apply as early as their second semester. Online students transferring to the Atlanta campus need one full academic year on campus first. Medical/academic reduced course loads generally don't impact eligibility. |
| 3 | What GRE score do I need to apply for the MSCS program? | GRE scores are required for the Atlanta Campus MSCS program. Expected minimums: 153 Verbal, 155 Quantitative, 3.0 Analytical Writing. Scores below these minimums don't automatically disqualify an applicant — applications are reviewed holistically. |
| 4 | What travel documents and signatures do international students need to re-enter the US? | The travel document enumerates: F-1/J-1 students in Active SEVIS status can travel with the "required documentation." It does not list specific documents in the main body — it points readers to an FAQ (which was not fully captured in the text extraction). The document emphasizes that travel carries risk and advises consulting OIE advisors before traveling. This is a deliberately thin source — a good test of whether the system fabricates details the document doesn't contain. |
| 5 | What tax resources are available for international students at Georgia Tech? | Sprintax tax preparation software (access codes available through iStart). Form 8843 must be filed by all international students present in the U.S. The Office of Scholarships and Financial Aid (OSFA) can answer general tax questions. The Bursar's Office handles treaty-based tax withholding exemptions (Form W-8BEN). Sprintax covers federal returns; state returns are available for a separate fee. |

---

## Anticipated Challenges

<!-- What could go wrong? Name at least two specific risks with reasoning.
     Consider: noisy or inconsistent documents, missing source attribution, off-topic
     retrieval, chunks that split key information across boundaries. -->

1. **Fixed-size chunking splits related policies across boundaries.** The corpus has long FAQ-style documents (oie_cpt.txt is 36 chunks, oie_opt.txt is 31 chunks) where eligibility criteria, application steps, and edge cases are spread across multiple paragraphs. A 1000-character fixed split can cut a multi-part requirement (e.g., CPT eligibility conditions + exceptions) across two different chunks, so retrieval only gets half the picture. The 100-character overlap mitigates this somewhat, but it doesn't guarantee that logically related paragraphs stay together. This could cause the LLM to answer from an incomplete view of a policy.

2. **The embedding model may not capture domain-specific immigration terminology.** `all-MiniLM-L6-v2` is a general-purpose model trained on broad web text. Acronyms like OPT, CPT, I-20, SEVIS, and EAD are immigration-specific and may not have strong semantic associations in the model's training distribution. A query like "What paperwork do I need to travel?" might not map well to a chunk about "I-20 travel signatures" because the model doesn't know that "paperwork" and "I-20" are related concepts. This could cause retrieval to return chunks from semantically adjacent but wrong documents — for example, pulling OPT-related I-20 content for a travel question.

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
