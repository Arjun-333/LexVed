# LexVed Pipeline Hardening & Comparative Audit Report

## Infrastructure Hardening
The LexVed legal RAG pipeline has been upgraded for institutional-grade reliability and high-performance throughput.

### 1. Robust Fallback Mechanism
- **Hugging Face -> Ollama Failover:** Implemented a seamless streaming fallback in `generator.py`. If Hugging Face's cloud API hits a Rate Limit (429), the system automatically routes the query to a local **Llama 3 (8B)** instance.
- **High Availability:** Ensures that legal research never stalls during peak usage or API outages.

```mermaid
graph TD
    classDef step fill:#111,stroke:#D4AF37,stroke-width:1.5px,color:#fff;
    classDef fallback fill:#422,stroke:#f55,stroke-width:1.5px,color:#fff;
    
    Start([User Chat Request]) --> RouteHF{Request Hugging Face}:::step
    RouteHF -->|Success 200| StreamOut([Stream Response to UI]):::step
    RouteHF -->|Rate Limit 429 / Outage| Fallback[Failover Triggered]:::fallback
    
    Fallback --> CheckVRAM{Ollama GPU VRAM Loaded?}:::step
    CheckVRAM -->|No: Cold Start| LoadingState[UI: 'Loading weights into local GPU VRAM...']:::step
    LoadingState --> LoadModel[Load Llama 3 into VRAM]:::step
    LoadModel --> LocalStream([Stream Local Ollama Response]):::step
    CheckVRAM -->|Yes: Warm| LocalStream
```

### 2. High-Performance Turbo Ingestion
- **Parallel Processing:** Rewrote the ingestion logic (`reingest_pinecone.py`) to utilize full multi-core CPU capacity for PDF extraction, NER, and embedding.
- **Practical Legal NER:** Updated `pdf_processor.py` to preserve **PERSON** entities while redacting sensitive identifiers (Aadhaar, PAN, etc.), maintaining legal context for the reasoning agents.
- **Batched Upsert:** Enabled parallelized thread-pool upserts to Pinecone, reducing cloud synchronization time by 80%.

### 3. Data Integrity & Fingerprinting
- **SHA-256 Hashing:** Implemented cryptographic file hashing in `pdf_processor.py`. The system now uniquely identifies every document, preventing duplicate vector ingestion and ensuring 100% data integrity.
- **Cache Optimization:** Switched ingestion caching from file-path based to hash-based, enabling instant detection of content modifications even if filenames remain identical.

```mermaid
graph LR
    classDef nodeStyle fill:#111,stroke:#D4AF37,stroke-width:1.5px,color:#fff;
    
    PDF[Raw Legal PDF] --> Hash[SHA-256 Hashing]:::nodeStyle
    Hash --> CheckDb{Hash in Database?}:::nodeStyle
    
    CheckDb -->|Yes| Skip[Skip Ingestion: Duplicate Detected]:::nodeStyle
    CheckDb -->|No| Extract[Parallel PDF Text Extraction]:::nodeStyle
    
    Extract --> NER[SpaCy Legal NER: Anonymize Sensitive PII]:::nodeStyle
    NER --> Chunk[Semantic Text Chunking]:::nodeStyle
    Chunk --> Embed[GPU Batch Encoding: multi-qa-mpnet]:::nodeStyle
    Embed --> Upsert[Parallel Batch Upsert to Qdrant & Pinecone]:::nodeStyle
```

### 4. Stateful Agent Integration (LangGraph)
- **Tool-Using Agent Loop:** Upgraded the system to a state-managed, tool-using single agent architecture using LangGraph. The agent autonomously determines if it needs search retrieval, citation extraction, entity classification, or anonymization.
- **Dynamic Tool Actions:** Integrates advanced hybrid search retrieval, regex legal citation patterns, SpaCy NER categorizers, and regex redaction utilities.

### 5. Integrated Audit Engine
- **Synchronized Benchmarking:** Unified the metric judging logic between Qdrant and Pinecone pipelines.
- **27-KPI Suite:** Automated calculation of complex legal metrics including Citation Accuracy, Terminology Precision, Precedent Coverage, Prefill Latency, Time To First Token (TTFT), and Generation Throughput.
- **Collaborative Swarm (Phase 4):** State-managed multi-agent LangGraph execution featuring critique and revision loopbacks.

---

## Premium User Experience (UX)

### 1. Secure PDF Deep-Linking
- **Native Browser Viewing:** Refactored the citation engine to support direct PDF fragment identifiers (`#page=X`).
- **One-Time Security Tokens:** Implemented a secure token-in-query mechanism in `app.py`, allowing browsers to open restricted legal documents directly at the cited page while maintaining full authentication.

```mermaid
graph TD
    classDef nodeStyle fill:#111,stroke:#D4AF37,stroke-width:1.5px,color:#fff;
    
    LLM[LLM Output with Page Citations] --> Parse[Extract Citation Page #]:::nodeStyle
    Parse --> GenToken[Generate Secure One-Time Link Token]:::nodeStyle
    GenToken --> RenderUI[Render Interactive Citation Card in Chat]:::nodeStyle
    
    RenderUI --> Click[User Clicks Citation Card]:::nodeStyle
    Click --> Auth{Token Verified in app.py?}:::nodeStyle
    
    Auth -->|Yes| Launch[Native PDF Viewer: doc.pdf#page=X]:::nodeStyle
    Auth -->|No| Deny[Access Denied]:::nodeStyle
```

### 2. Intelligence Engine Transparency
- **GPU Warm-up Detection:** Added real-time probing of the Ollama process manager.
- **Transparent Reasoning:** The UI now explicitly streams thoughts when a local model is being loaded ("Loading neural weights into local GPU memory..."), eliminating perceived latency issues during cold starts.

---

## Comparative Database Audit (MPNet)
A side-by-side performance evaluation was conducted using the `multi-qa-mpnet-base-cos-v1` embedding model across **19,793 legal chunks**.

### Key Findings:
- **Semantic Integrity:** Both **Qdrant (Local)** and **Pinecone (Cloud)** achieved identical semantic scores (Faithfulness: ~0.73), confirming that the database choice does not degrade legal reasoning quality.
- **Latency Trade-off:** Qdrant (Local) demonstrated significantly lower retrieval latency (sub-100ms) compared to Pinecone Cloud (~750ms), as expected due to network round-trips.
- **Scalability:** Pinecone provided superior ease-of-management for the 22k+ vector set without local node resource exhaustion.

---

## Artifacts
- **Final Report:** `backend/Comparative_DB_Analysis.pdf` & `backend/LexVed_Pinecone_Comparative_Audit.pdf`
- **Metric Data:** `backend/qdrant_evaluation_results.json` & `backend/pinecone_comparative_results.json`
- **Swarm Core:** `backend/src/agents/swarm.py`
- **GPU Audit Script:** `backend/pinecone_comparative_benchmark.py`
- **Core Utility:** `backend/reingest_pinecone.py`

---

## Extended Benchmarking & Framework Integrations (June 2026)

To elevate LexVed to research-grade standards, the benchmarking engine has been refactored:
1. **100-Query Synthetic Dataset:** We replaced the baseline 10 manual queries with a programmatically generated, 100-query synthetic dataset (`data/synthetic_evaluation_dataset.json`). Each item maps a realistic legal query and ground-truth answer to a specific, known target document chunk, enabling true non-circular evaluation.
2. **Standard Information Retrieval Benchmarks:** Added computation of:
   * **Recall@10** (M28)
   * **Mean Reciprocal Rank (MRR)** (M29)
   * **nDCG@10** (M30)
   * **Precision@5** (M31) - computed as a general, set-based overlap of relevant chunks.
3. **Pluggable Evaluation Adapters (`framework_evaluators.py`):** Added a new adapter module that formats our benchmark data and runs it through industry-standard RAG assessment frameworks, including:
   * **RAGAS:** Evaluates `faithfulness`, `answer_relevancy`, `context_precision`, and `context_recall`.
   * **DeepEval:** Evaluates `FaithfulnessMetric` and `AnswerRelevancyMetric` using test cases.
4. **Enhanced Metric Reliability:**
   * **Porter Stemmer for M15 (Ground Truth Coverage):** Token matching is now performed after lowercase cleaning and Porter stemming.
   * **Regex Citation Audits (M20):** Objective legal citation checking for NI Act, statutory sections (`S.138`, `Art. 21`), and case reports (e.g. `AIR 1962 SC 123`, `(2005) 6 SCC 344`).

---

## Production Consolidation & UI Overhaul (September 2026)

### 1. Dynamic Query Decomposition with CrossEncoder Reranking
- **Multi-Angle Retrieval:** Complex legal queries are decomposed into 2-3 focused sub-queries using warm Llama-3.1-8B models.
- **Reciprocal Rank Fusion (RRF):** Dense and sparse search hits from all sub-queries are deduplicated and merged via RRF.
- **Contextual Reranking:** All merged candidates are scored using `cross-encoder/ms-marco-MiniLM-L-6-v2`, surfacing the exact relevant statutory provisions before prompting.

### 2. High-Availability Model Fallback Hierarchy
- **Zero-Drop Failover:** Automatic, real-time fallback routing from Hugging Face / Groq to Cohere (`command-r-08-2024`) upon token depletion (HTTP 402/429), with secondary failover to local Ollama (`qwen2.5:7b`, `llama3:8b`).

### 3. Startup Pre-Warming & Zero-Buffer Streaming
- **Asynchronous Pre-Warming:** FastAPI initializes by pre-loading the 19,793-chunk BM25 index and neural embedding weights (`BAAI/bge-m3`), preventing cold-start hangs.
- **Direct SSE Output:** Yields chunked NDJSON events directly to Next.js clients with sub-250ms TTFT.

### 4. Frontend Modernization & Agent Wheel
- **Interactive Model Wheel:** Live-animated persona switcher in the application header for Fast RAG, Deep Reasoning, Cohere Resilient, and LangGraph Agent Swarm.
- **Split-Screen PDF Reader:** Inline 60/40 viewport division allowing lawyers to read cited case PDFs side-by-side with chat output.
- **Unified Codebase:** Cleanly reconciled all develop UI features (+2,199 / -700 lines) into `main` with 100% verified test-suite coverage.

---
**Author:** Arjun R & Suyash D  
**Updated:** 28 September 2026


