# LexVed: Multi-Model RAG Framework for Legal Information Retrieval

A production-grade Retrieval-Augmented Generation (RAG) system engineered for institutional legal document analysis. LexVed features a multi-agent cognitive architecture, dynamic model routing, a dual-database hybrid retrieval pipeline, and an integrated 27-KPI automated benchmark suite.

## Core Features and Capabilities

### 1. Stateful Tool-Based Agent Architecture (LangGraph)
LexVed has transitioned from a rigid, multi-agent pipeline to a state-managed orchestrator built on **LangGraph**:
* **Autonomous Tool Use:** Instead of a hardcoded retrieve-then-synthesize flow, the system is guided by a stateful agent loop. The LLM evaluates the query and chooses dynamically from a suite of legal tools.
* **Dynamic Tool Suite:** Registered tools include:
  - `retrieve_documents`: Triggers the entire advanced hybrid retrieval engine (Dense + BM25 Sparse + RRF + CrossEncoder).
  - `extract_citations`: Regex and NER patterns to extract specific legal provisions (e.g. IPC, CrPC, AIR, SCC citations).
  - `extract_entities`: SpaCy-powered Named Entity Recognition to categorize parties, courts, dates, and locations.
  - `deidentify_text`: Automatic PII redact engine.
* **Self-Correcting Compliance Audit Node:** A dedicated compliance auditor node checks the final text against the retrieved source texts for factual consistency, looping back to the agent for revision if hallucinations or unsupported assertions are found.
* **Stateful Message Memory:** Utilizes a graph state with an `add_messages` reducer to accumulate query inputs, agent thoughts, tool execution outputs, and compliance audit revision history across sequential reasoning steps.

### 2. Intelligent Context Memory
LexVed maintains conversation continuity across multi-turn interactions:
* **Query Condensation Engine:** Automatically rephrases follow-up questions into standalone queries to maintain retrieval accuracy.
* **Contextual Persistence:** Pass-through memory ensures the agent stays locked onto the case subject established in previous messages.

### 3. Data Integrity & Fingerprinting
LexVed ensures 100% data integrity for large-scale legal corpuses:
* **SHA-256 Fingerprinting:** Every PDF is cryptographicly fingerprinted before ingestion. The system automatically identifies and skips duplicate files, preventing vector database bloat and redundant processing.
* **Content-Aware Caching:** Ingestion caches are indexed by content hash rather than filename, ensuring modifications to documents are detected even if filenames remain unchanged.

### 4. Advanced Hybrid Retrieval
The platform utilizes a multi-tiered retrieval strategy to guarantee maximum recall and precision:
* **Dynamic Query Decomposition:** Complex or compound legal queries are automatically decomposed into 2-3 targeted search-friendly sub-queries, run in parallel/concurrent retrieval threads, merged via RRF, and consolidated using the CrossEncoder.
* **Production Hybrid Index:** Active connection to the 19,483-vector production repository (MPNet-based).
* **Dense Vector Search:** Understands the semantic intent of complex legal queries using high-dimensional embeddings (Pinecone/Qdrant).
* **Sparse Search (BM25):** Ensures critical exact-keyword matches, such as specific statute sections or docket numbers, are never missed.
* **Reciprocal Rank Fusion (RRF) & CrossEncoder Reranking:** Merges dense and sparse results and re-scores the combined list based on deep contextual relevance before feeding the context to the LLMs.

### 5. Configurable Intelligence Engine
The system supports two core operational modes dynamically configured from backend metadata:
* **Standard Mode (Universal):** A fixed, lightning-fast RAG pipeline (retrieve → generate) leveraging `llama-3.1-8b-instant` or `mixtral-8x7b-32768`.
* **Agent Mode (Agentic):** Escalates to `llama-3.3-70b-versatile` inside the LangGraph state machine, allowing the AI to autonomously decide when to use tools, analyze data, and synthesize case law.
* **Evaluation Node:** Employs `meta-llama/Llama-3.1-8B-Instruct` on Hugging Face for high-performance KPI judging.

### 5. Enterprise Interface
The frontend is built on Next.js 14 and Framer Motion, delivering a premium, glassmorphic UI ("All Black But Gold" aesthetic). It features:
* Real-time streaming of Agentic Reasoning Chains.
* **Interactive Split-Screen PDF Viewer & Highlight Pane:** Selecting a case citation splits the screen (60% Chat, 40% PDF side-panel) to load the source document at the exact page number next to a dedicated bottom highlight panel showing the matching text context.
* **Smart Citations:** Falls back to opening in a new tab if split-screen is not active, automatically jumping to the cited page using secure one-time URL tokens.
* **GPU-Aware Loading:** Transparent UI feedback during local model cold-starts ("Loading neural weights into local GPU memory...") eliminates perceived latency frustration.
* A comprehensive Metrics Dashboard for benchmark visualization.

## Technical Stack

| Layer | Technology |
|-------|-----------|
| **Language Models** | Llama 3.1 8B, Llama 3.3 70B, Mixtral 8x7B, Qwen 2.5 (70B/32B), Llama 3 70B |
| **Embeddings** | MPNet, MiniLM, DistilBERT, BGE-M3 |
| **Vector Databases** | Qdrant (Self-Hosted), Pinecone (Serverless) |
| **Retrieval Engine** | BM25, Reciprocal Rank Fusion, CrossEncoder |
| **Backend Framework** | FastAPI (Python 3.10) |
| **Frontend Framework** | Next.js 14, React, TailwindCSS, Framer Motion |
| **Evaluation Suite** | HuggingFace evaluate, DeBERTa NLI, SpaCy NER |

## System Prerequisites

- Python 3.10+
- Node.js 18+
- API Keys: Pinecone, Hugging Face Token (HF_TOKEN), Groq / NVIDIA / Cohere (optional fallbacks)

---

## Quick Start: Project Run Commands

### 1. Launch the Backend Server (FastAPI on Port 5000)
Open a new terminal and run:
```bash
cd backend
source venv/bin/activate
python app.py
```
* The backend will warm up `BAAI/bge-m3` weights, connect to Pinecone vector storage, and initialize at `http://localhost:5000`.
* API Health check: `curl http://localhost:5000/api/health`

### 2. Launch the Frontend UI (Next.js on Port 3000)
Open a second terminal and run:

**Development Mode:**
```bash
cd frontend
npm run dev
```

**High-Performance Production Mode:**
```bash
cd frontend
npm run build
PORT=3000 node .next/standalone/server.js
```
* The web application will be accessible at **[http://localhost:3000](http://localhost:3000)**.

---

### 3. One-Command Full Stack Startup
To launch both Backend and Frontend concurrently from the project root:
```bash
# Terminal 1: Backend
(cd backend && source venv/bin/activate && python app.py) &

# Terminal 2: Frontend
(cd frontend && npm run dev)
```

---

### 4. Default Access Credentials
LexVed incorporates role-based access control with secure HMAC-SHA256 hashed authentication:

| Role | Username | Password | Access Privileges |
|---|---|---|---|
| **Legal Researcher** | `user` | `lexved2025` | Universal & Agentic Chat, Case Ingestion, Document Viewer & Highlight Drawer |
| **System Administrator** | `admin` | `lexved@admin` | Full Access, Global Query History, System Health, KPI Audit |

---

### 5. Running the Evaluation Benchmarks

* **Agentic LangGraph Benchmark (`nemotron_agentic.ipynb`):**
  Evaluates the Autonomous LangGraph cyclic state machine against the Enhanced RAG pipeline using `nvidia/nemotron-3-ultra-550b-a55b` across all 31 KPIs (M1–M31) with automatic 5-query checkpointing and landscape PDF audit generation.
* **Primitive vs. Enhanced Benchmark (`nemotron.ipynb`):**
  Evaluates baseline Primitive RAG vs. Enhanced Multi-Stage RAG on an NVIDIA A100 GPU.

## Interactive Operations

### Dynamic Model Wheel (Omnitrix UI)
The workspace header features an interactive **Model Wheel** to switch reasoning engines in real-time:
* **⚡ Fast RAG**: Low-latency single-pass extraction (`llama-3.1-8b-instant`).
* **🧠 Deep Reasoning**: High-parameter legal brief synthesis (`llama-3.3-70b-versatile`).
* **🔄 Resilient Fallback**: Cloud failover engine via Cohere (`command-r-08-2024`).
* **🤖 Agent Swarm**: Autonomous multi-step LangGraph tool loops with compliance auditing.

### Fast vs. Agentic Mode
The input bar includes an interactive glassmorphic mode pill:
* **Standard Mode (Default):** Fixed high-performance RAG (query decomposition → hybrid search → RRF → CrossEncoder → stream).
* **Agentic Mode:** Activates the LangGraph state machine with dynamic tool selection (`retrieve_documents`, `extract_citations`, `extract_entities`, `deidentify_text`, and factual compliance audit loopbacks).

### Automated Model Fallback Hierarchy
To guarantee institutional reliability, `generator.py` utilizes cascaded failover:
1. **Primary**: Fast Groq / Hugging Face cloud endpoints.
2. **Secondary Cloud Fallback**: Automated fallback to Cohere (`command-r-08-2024`) upon token depletion (HTTP 402/429).
3. **Local Failover**: Local GPU-accelerated Ollama instances (`qwen2.5:7b`, `llama3:8b`).

### Pipeline Comparisons
The Metrics Dashboard includes a dedicated "Pipelines" tab, allowing administrators to execute and compare the performance of the Baseline Primitive Pipeline against the Enhanced Multi-Agent Pipeline across a 26-KPI benchmark suite.

## Institutional Audit Metrics (M1-M31)

The platform evaluates system integrity across 31 distinct dimensions, including:
* **M1 - M3:** Infrastructure Latency (Embedding, Indexing, Retrieval).
* **M4 - M5:** Retrieval Quality (Cosine Similarity, Recall@5).
* **M6 - M12:** Lexical and Semantic Precision (ROUGE, BLEU, METEOR, BERTScore).
* **M13 - M15:** Grounding & Faithfulness (Factual Consistency Deviation, Faithfulness, Porter-Stemmed GT Coverage).
* **M20 - M24:** Legal Verification (Regex Citation Accuracy, Precedent Match, Regulatory Alignment).
* **M25 - M27:** Generation Efficiency (Prefill Latency, Time To First Token / TTFT, Generation Throughput).
* **M28 - M31:** Standard IR Benchmarks (Recall@10, MRR, nDCG@10, Precision@5).

## Embedding Models (4)

| Model | Dimensions | Source |
|-------|-----------|--------|
| multi-qa-MiniLM-L6-cos-v1 | 384 | SentenceTransformers |
| multi-qa-mpnet-base-cos-v1 | 768 | SentenceTransformers |
| multi-qa-distilbert-cos-v1 | 768 | SentenceTransformers |
| BAAI/bge-m3 | 1024 | HuggingFace |

## Evaluation Metrics (M1-M31)

| ID | Metric | Method |
|----|--------|--------|
| M1 | Embedding Latency | Timer |
| M2 | Index Point Count | DB Stats |
| M3 | Retrieval Latency | Timer |
| M4 | Cosine Similarity | SentenceTransformers |
| M5 | Recall@5 | Known Gold Chunk |
| M6-M8 | ROUGE-1/2/L | rouge-score |
| M9 | METEOR | HuggingFace evaluate |
| M10 | BLEU | HuggingFace evaluate |
| M11 | Semantic Score | Cosine(GT, Ans) |
| M12 | BERTScore F1 | bert-score |
| M13 | Factual Consistency Deviation | 1.0 - Faithfulness |
| M14 | Faithfulness | LLM Judge |
| M15 | GT Coverage (%) | Porter Stemmer Match |
| M16 | E2E Latency | Timer |
| M17 | Token Gen Latency | Timer/Tokens |
| M18 | Cost Per Query | Token Estimation |
| M19 | RAM Utilization | psutil |
| M20 | Citation Accuracy | Regex Citation Matcher |
| M21 | Term Precision | SpaCy NER |
| M22 | Precedent Match | LLM Judge |
| M23 | Regulatory Alignment | LLM Judge |
| M24 | Jurisdictional Compliance | LLM Judge |
| M25 | Prefill Latency | Local Timer |
| M26 | Time to First Token (TTFT) | Stream Timer |
| M27 | Generation Throughput (Tokens/sec) | Timer / Token Count |
| M28 | Recall@10 | Known Gold Chunk |
| M29 | Mean Reciprocal Rank (MRR) | Reciprocal Rank |
| M30 | nDCG@10 | Normalized Discounted Cumulative Gain |
| M31 | Precision@5 | Known Gold Chunk |

## Swarm Mode & GPU Benchmarking

### 1. Collaborative Swarm Mode (LangGraph Swarm)
In the chat interface, queries starting with `/swarm ` bypass the single-agent pipeline and route directly to a collaborative multi-agent swarm:
* **Researcher Agent:** Dense vector & sparse keyword retrieval.
* **Extractor Agent:** Citation parsing and SpaCy entity tagging.
* **Drafting Counsel Agent:** Document synthesis.
* **Compliance Auditor Agent:** Critiques the generated draft against raw documents and requests revision loop-backs if any hallucination is detected.
* **PII Redactor Agent:** Redacts personal details before output.

### 2. Pinecone Comparative Benchmark
A standalone script `backend/pinecone_comparative_benchmark.py` is included for execution:
* Utilizes local vector search or queries Pinecone index directly.
* Generates a side-by-side Markdown result table and a landscape PDF report `LexVed_GPU_Institutional_Audit.pdf`.

### 3. Automated Case Brief Workflow (Phase 3)
In the chat interface, queries starting with `/brief <case_name>` (e.g., `/brief Balbir Kaur`) trigger a structured, deterministic LangGraph DAG workflow:
* **Research Node:** Programmatic document retrieval from hybrid database indices.
* **Extraction Node:** Auto-extraction of legal citations and named entities from retrieved context.
* **Drafting Node:** Real-time token-level streaming of a structured Case Brief (Title, Facts, Issues, Holdings, Rationale) with built-in PII anonymization.
* **Sanitization Node:** Post-generation compliance verification and regex/SpaCy PII redaction.


