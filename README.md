# The Unofficial Guide — Project 1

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

## Sample Chunks

Five chunks from different documents, showing the variety of content and structure across the corpus:

**Chunk 1 — `oie_opt.txt` (chunk 0)**
> Optional Practical Training (OPT) is a benefit of the F-1 visa program that allows you to pursue experiential learning opportunities in the U.S. that directly relate to your program of study. While an OIE Designated School Official (DSO) recommends a student for OPT, the F-1 student visa holder must…

This is the opening paragraph of the OPT guide — defines what OPT is at a high level.

**Chunk 2 — `oie_cpt.txt` (chunk 0)**
> Curricular Practical Training
> Eligibility Requirements
> CPT Application Process
> Maintaining Status and Enrollment During CPT
> Timeline and Deadlines
> Transfer and Change of Degree Level Students
> Updating and Changing a CPT Authorization
> Calculating CPT Days Used
> Tips for Obtaining CPT
> Part-T…

This chunk is mostly a table of contents / navigation structure from the CPT page. It gives an overview of what the document covers but very little actual content.

**Chunk 3 — `mscs_admissions_requirements.txt` (chunk 0)**
> MS Computer Science Admission Requirements
> Admission to the program is highly selective; there are many more qualified applicants than there are places in the program. The challenge for the College every year is to select a class from a highly qualified pool. The College looks for compelling reasons…

The admissions requirements intro — sets context about selectivity, then lists what the committee evaluates (statement of purpose, letters, test scores, GPA).

**Chunk 4 — `oie_tax_resources.txt` (chunk 0)**
> 2021 Recovery Rebate Credit
> In December, the IRS announced that over a million taxpayers did not claim or file a 2021 U.S. tax return to claim the Recovery Rebate Credit ("RRC") — as such, the IRS began simply mailing $1,400 checks to taxpayers…

The tax resources page opens with time-sensitive IRS news (the Recovery Rebate Credit), not with the actual resources listing. The Sprintax and tax filing guidance appears later in the document.

**Chunk 5 — `mscs_specializations.txt` (chunk 0)**
> M.S. Computer Science Specializations
> Students in the M.S. Computer Science degree programs may choose one of 11 specializations. For more information, please consult this list of specializations and core courses:
> Artificial Intelligence…

Lists the 11 available specializations and begins detailing the first one (AI) with its prerequisite and core courses.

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

## Retrieval Test Results

Three queries showing what chunks the system retrieves before generation. Each test uses `top_k=3` to show the tightest results.

### Query 1: "What is OPT?"

| Rank | Document | Distance | Snippet |
|------|----------|----------|---------|
| 1 | oie_opt.txt | 0.9510 | Optional Practical Training (OPT) is a benefit of the F-1 visa program that allows you to pursue experiential learning o… |
| 2 | oie_opt.txt | 0.9982 | idence by the deadline, USCIS will deny your OPT application. Once USCIS receives the additional information, an officer… |
| 3 | oie_opt.txt | 1.0433 | ate on the I-20. Students are encouraged to ensure their I-20 program end date aligns with the end of term in which they… |

**Why these are relevant:** All three chunks come from `oie_opt.txt`, which is exactly the right document. Chunk 1 is the introductory paragraph that defines OPT — the most direct match for "What is OPT?" Chunk 2 covers the OPT application process and USCIS deadlines. Chunk 3 covers I-20 timing considerations for OPT. The embedding model correctly identified "OPT" as a strong signal to route all retrieval to the dedicated OPT document.

### Query 2: "How do I apply for CPT?"

| Rank | Document | Distance | Snippet |
|------|----------|----------|---------|
| 1 | oie_cpt.txt | 0.7415 | h their academic advisor to submit a request for CPT. Graduate students majoring in City and Regional Planning or Infor… |
| 2 | oie_cpt.txt | 0.7461 | ademic program to participate in the CPT experience. Please note that final eligibility for CPT is determined at the tim… |
| 3 | oie_cpt.txt | 0.8177 | Students need to submit separate CPT applications for each term and must also be eligible to receive internship credits… |

**Why these are relevant:** Again, all three chunks come from the correct document, `oie_cpt.txt`. Chunk 1 covers working with an academic advisor to submit the CPT request — directly about the application process. Chunk 2 covers program permission and eligibility determination. Chunk 3 covers the per-term application requirement. The distances are tighter here (0.74–0.82) than the OPT query, suggesting the phrase "apply for CPT" maps more specifically to CPT application instructions than "What is OPT" maps to OPT definitions.

### Query 3: "What tax resources are available?"

| Rank | Document | Distance | Snippet |
|------|----------|----------|---------|
| 1 | tax_info.txt | 1.1211 | l Aid is Taxable? The Internal Revenue Service (IRS) considers some financial aid to be taxable income. Under current f… |
| 2 | oie_tax_resources.txt | 1.2236 | 21-tax-return. Individuals who received this check erroneously should follow the instructions online… |
| 3 | tax_info.txt | 1.2555 | d on Form 1098-t, it does not have a reporting mechanism that identifies taxable aid. The responsibility remains with yo… |

**Why these are partially relevant:** The distances are noticeably higher (1.12–1.26) compared to the OPT and CPT queries — the embedding model is less confident. Chunk 1 from `tax_info.txt` covers IRS rules about taxable aid, which is tangentially about tax resources but not a direct list of what's available. Chunk 2 from `oie_tax_resources.txt` is about the 2021 Recovery Rebate Credit — a specific IRS notice, not the tax resources listing. The actual Sprintax and filing guidance content sits in later chunks of `oie_tax_resources.txt` that didn't surface at `top_k=3`. The embedding model struggles here because "tax resources" is a broad concept and the corpus splits tax content across two documents with varying specificity.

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

## Example Responses

### Grounded response 1: CPT eligibility

**Q: What are the eligibility requirements to apply for CPT at Georgia Tech?**

To be eligible to apply for CPT at Georgia Tech, you must have completed at least one academic year of study inside the U.S., be enrolled in the same field of study at your previous school, have completed sufficient coursework in your major to be successful in a CPT experience for that program, and have permission from your academic program to participate in the CPT experience [oie_cpt.txt]. Additionally, if you have recently completed a change of degree level process for your SEVIS record, you can apply for CPT authorization to begin as early as your second semester at Georgia Tech [oie_cpt.txt]. Online students transferring to the Atlanta campus must enroll full-time for one academic year inside the U.S. before becoming eligible for Curricular Practical Training [oie_cpt.txt].

Every claim cites the same source document, and I verified each claim exists in `oie_cpt.txt` by searching the raw text. The answer is dense with specific requirements — this is the system working as intended.

### Grounded response 2: GRE scores

**Q: What GRE score do I need to apply for the MSCS program?**

To apply for the MSCS program, you are expected to have a GRE score of at least 153 in the Verbal, 155 in the Quantitative, and 3.0 in the Analytical sections [mscs_admissions_faq.txt, mscs_admissions_requirements.txt].

Short, direct, and the numbers exactly match the source documents. The system correctly pulled from two overlapping sources and cited both. No extra fluff — the LLM stuck to what was in the context and didn't add advice about studying or retaking the test.

### Refusal response: out-of-scope query

**Q: What is the weather like in Atlanta?**

I don't have enough information on that.

The system correctly refuses to answer. No fallback to general knowledge — it doesn't say "Atlanta has hot humid summers and mild winters" despite the LLM certainly knowing that. The grounding prompt works.

---

## Query Interface

The system has both a CLI mode and a Gradio web UI.

**Gradio interface** — launch with `uv run main.py --interface` or `uv run interface.py`. Opens at `http://localhost:7860`.

Input/output layout:
- **Input**: A text box labeled "Your question" with placeholder text showing an example query
- **Output**: Two fields — an "Answer" textbox (8 lines, read-only) showing the LLM's response, and a "Sources" markdown block listing each retrieved document with its filename, distance score, and a content snippet
- **Trigger**: Either clicking the "Ask" button or pressing Enter submits the query

**CLI interface** — launch with `uv run main.py --interactive` for a REPL-style loop or `uv run main.py --query "your question"` for a single shot.

### Sample interaction (CLI)

```
MSCS Unofficial Guide — Interactive Mode
Type your question, or /quit to exit.

> What is OPT and how long can I work on it?
Retrieved 5 chunks.

============================================================
Q: What is OPT and how long can I work on it?
============================================================

You can work on OPT for up to 12 months, but you are permitted up to 90
days of unemployment during your post-completion OPT benefit [oie_opt.txt].
If you are unemployed, the unemployment days begin accruing if you do not
have any employment from the approved OPT start date listed on your EAD
card [oie_opt.txt]. If you accrue or exceed the 90 day limit of
unemployment, your OPT will be terminated [oie_opt.txt].

Sources:
  [1] oie_opt.txt  (distance=0.5923)
      ployment during your post-completion OPT benefit. The unemployment
      days begin accruing if you do not have any employment…
  [2] oie_opt.txt  (distance=0.8126)
      re receiving your OPT EAD card, nor prior to the start date listed
      on your OPT EAD card. F-1 student visa holders in vio…
  [3] oie_opt.txt  (distance=0.8788)
      education level. Students become eligible for another 12 months of
      practical training at each higher education level. St…
  [4] oie_opt.txt  (distance=0.8973)
      rt your plans to OIE. Here are some timing considerations on when
      to complete your "Change of Degree Level" e-form:  You…
  [5] oie_opt.txt  (distance=0.9313)
      Optional Practical Training (OPT) is a benefit of the F-1 visa
      program that allows you to pursue experiential learning o…
```

---

## Evaluation Report

| # | Question | Expected answer | System response (summarized) | Retrieval quality | Response accuracy |
|---|----------|-----------------|------------------------------|-------------------|-------------------|
| 1 | How long can I work on OPT, and what happens if I'm unemployed? | 12 months post-completion OPT; 90-day unemployment allowance; days accrue from EAD start date if unemployed; exceeding 90 days terminates OPT | 12 months, 90-day unemployment limit, days begin accruing from approved start date if no employment. Exceeding 90 days terminates OPT. All claims cited [oie_opt.txt]. | Relevant — all 5 chunks from oie_opt.txt | **Accurate** |
| 2 | What are the eligibility requirements to apply for CPT at Georgia Tech? | 1 academic year full-time in US; sufficient coursework in major; program permission; transfer students eligible from 2nd semester; online students need 1 year on campus; reduced course load doesn't affect eligibility | Completed 1 academic year in US, same field of study, sufficient coursework, program permission. Change of degree level allows CPT as early as 2nd semester. Online students need 1 year on Atlanta campus. Reduced course load may not impact eligibility. All cited [oie_cpt.txt]. | Relevant — 3 of 5 chunks from oie_cpt.txt | **Accurate** |
| 3 | What GRE score do I need to apply for the MSCS program? | 153 Verbal, 155 Quantitative, 3.0 Analytical Writing; scores below minimum don't auto-disqualify | 153 Verbal, 155 Quantitative, 3.0 Analytical sections. Cited [mscs_admissions_faq.txt, mscs_admissions_requirements.txt]. Exact numbers match the documents. | Relevant — chunks from admissions FAQ and requirements | **Accurate** |
| 4 | What travel documents and signatures do international students need to re-enter the US? | The oie_travel.txt document is thin — it says students need Active SEVIS status and "required documentation" but doesn't list specifics; directs readers to an FAQ not fully captured | Valid F-1/J-1 visa, valid passport, I-20 with student signature on page 1 and OIE's OPT recommendation on page 2, active SEVIS status. Cited [oie_opt.txt] and [oie_travel.txt]. | Partially relevant — only 2 of 5 chunks from oie_travel.txt; 2 from oie_opt.txt leaked in | **Partially accurate** |
| 5 | What tax resources are available for international students at Georgia Tech? | Sprintax software (access codes via iStart); Form 8843 required; OSFA answers tax questions; Bursar's Office handles treaty exemptions (W-8BEN); Sprintax covers federal, state returns cost extra | Sprintax software for federal returns (state returns for a fee); OSFA and ISSS provide general guidance; Bursar's Office reviews treaty claims for tax withholding. All cited [oie_tax_resources.txt, tax_info.txt]. | Relevant — chunks from oie_tax_resources.txt and tax_info.txt | **Accurate** |

**Retrieval quality:** Relevant / Partially relevant / Off-target  
**Response accuracy:** Accurate / Partially accurate / Inaccurate

---

## Failure Case Analysis

**Question that failed:** "What is the deadline to apply for MSCS and what application materials do I need?"

**What the system returned:** The system said the deadline is February 1 and listed three application materials: the online application, three recommendation letters, and GRE scores. It also noted a strong CS background is recommended. All cited from the admissions requirements document and handbook.

The answer is factually correct for what it covers — but it is incomplete. The admissions requirements document explicitly lists four more required materials: a minimum 3.0 GPA, TOEFL or IELTS scores (100 TOEFL / 7.5 IELTS with section minimums), transcripts, and a statement of purpose. TOEFL/IELTS is especially critical since this system is built for international students. The LLM missed every one of these.

**Root cause (tied to a specific pipeline stage):** The failure is at retrieval. Only **1 of 5** retrieved chunks came from `mscs_admissions_requirements.txt` — the other 4 came from the MSCS Handbook, a general 65-chunk PDF. The single admissions chunk that was retrieved (distance 0.8578) was the document's introductory paragraph. The actual application requirements — GPA, TOEFL/IELTS scores, transcripts, statement of purpose — are listed in the next section of the document, which fell into a different chunk that wasn't retrieved.

Why did this happen? The embedding model (`all-MiniLM-L6-v2`) scored the MSCS Handbook chunks higher than the admissions requirements document chunks for the query "application materials." The handbook is a large document that frequently mentions "application," "admission," "courses," and "degree" — all semantically adjacent to the query. So the handbook drowned out the shorter, more targeted admissions requirements document (only 3 chunks total). The model didn't recognize that "application materials" is semantically closer to "recommendation letters and test scores" (in the requirements doc) than to "course audits" and "registration time zones" (in the handbook chunks it actually returned).

**What you would change to fix it:** Increase `top_k` from 5 to 10 for queries where precision matters more than speed — this nearly guarantees the admissions requirements document's remaining chunks would surface. Alternatively, add a metadata-aware retrieval step that boosts chunks from documents whose filenames match query terms (e.g., "application" → boost `mscs_admissions_requirements.txt` and `mscs_admissions_faq.txt`). This hybrid retrieval approach would compensate for the embedding model's tendency to favor large documents over small, targeted ones.

---

## Spec Reflection

**One way the spec helped you during implementation:** The Architecture diagram forced me to think about data contracts between pipeline stages before writing any code. Knowing that chunks would flow as `{filename, chunk_id, content}` dicts from ingestion to embedding to retrieval meant I could build each module independently and know they'd fit together. When I got to the generation stage, I just grabbed the same dict shape from `retrieve()` and passed it to `generate_answer()` — no format translation needed anywhere in the pipeline.

**One way your implementation diverged from the spec, and why:** The planning spec's evaluation plan was blank when I started, and the sample queries in `main.py` only printed retrieved chunks with distance scores — there was no generation step wired in. When I got to Milestone 5, I realized the sample queries needed to exercise the full pipeline (retrieval + generation + source display) to actually evaluate grounding. So I refactored `main.py` to run the sample queries through `generate_answer()` and added the `--query`, `--interactive`, and `--interface` flags to make the system testable in different modes rather than a single hardcoded path. This wasn't in the original architecture diagram but made the system much easier to evaluate and demo.

---

## AI Usage

**Instance 1 — Grounded generation and Gradio interface (Milestone 5)**

I gave OpenCode (powered by DeepSeek V4 Pro) my Architecture diagram, the Retrieval Approach section (top-k=5, all-MiniLM-L6-v2), and a detailed spec: the grounding prompt must use mandatory language, the output format should be `{answer, sources}`, and source attribution must be programmatic (not left to the LLM). I also described the Gradio Blocks structure I wanted.

It produced `generate.py` with `generate_answer()` using Groq's API and `interface.py` with a working Gradio app. The code was structurally solid — proper type hints, docstrings, error handling.

What I changed: the system prompt. The initial version was too soft — it said things like "please try to answer from the documents." I rewrote it to use mandatory, all-caps language ("CRITICAL RULES — YOU MUST FOLLOW THESE EXACTLY") with three numbered, non-negotiable rules. I also insisted on `_build_sources()` as a separate function that compiles sources from the input chunks rather than parsing whatever the LLM outputs — this was my call after seeing the model sometimes cite chunk numbers instead of filenames. The programmatic source list guarantees attribution even when the LLM citation format is inconsistent.

**Instance 2 — Ingestion and chunking (Milestone 3)**

I gave the AI my Chunking Strategy section (1000-character chunks with 100-character overlap), the Documents table specifying 9 `.txt` files and 1 `.pdf`, and told it to use `pdfplumber` for PDF extraction.

It produced `ingestion.py` with `load_document()`, `clean_text()`, `chunk_text()`, and `ingest_and_chunk()` — all wired into `main.py`. The text cleaning was thorough: it handled Windows line endings, non-breaking spaces, and collapsed excessive blank lines.

What I changed: very little in the code itself; the chunking implementation matched the spec. But I noted in my verification that the fixed-size character split doesn't respect paragraph or sentence boundaries. Chunks can cut sentences in half, which matters when a single policy requirement spans two chunks. I didn't change the approach because the spec called for fixed-size chunking and 100-character overlap, but I documented this as a limitation. If I were doing this again I'd look into recursive character splitting or paragraph-aware chunking.
