import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#666666"))

        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 800, "LexVed: Institutional Legal AI & Agentic RAG Platform")
            self.drawRightString(541, 800, "Technical Architecture & Presentation Guide")
            self.setStrokeColor(colors.HexColor("#D4AF37"))
            self.setLineWidth(0.75)
            self.line(54, 794, 541, 794)

        # Footer (all pages)
        self.setStrokeColor(colors.HexColor("#E0E0E0"))
        self.setLineWidth(0.5)
        self.line(54, 45, 541, 45)
        
        self.setFont("Helvetica", 8)
        self.drawString(54, 32, "Confidential - Institutional Handover & Technical Reference (v2.5)")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(541, 32, page_text)
        self.restoreState()

def build_pdf(filename="/home/arjun/Desktop/LexVed/LexVed_Description.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    GOLD = colors.HexColor("#B8860B")
    DARK_BLUE = colors.HexColor("#0F172A")
    SLATE = colors.HexColor("#334155")
    LIGHT_BG = colors.HexColor("#F8FAFC")
    BOX_BG = colors.HexColor("#F1F5F9")
    BORDER_COLOR = colors.HexColor("#CBD5E1")
    SUCCESS_GREEN = colors.HexColor("#166534")

    # Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=DARK_BLUE,
        alignment=0,
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=GOLD,
        spaceAfter=15
    )

    meta_style = ParagraphStyle(
        'MetaStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=SLATE
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=DARK_BLUE,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=GOLD,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        'H3',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=DARK_BLUE,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=SLATE,
        spaceAfter=6
    )

    body_bold = ParagraphStyle(
        'BodyBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=13,
        textColor=DARK_BLUE,
        spaceAfter=4
    )

    script_style = ParagraphStyle(
        'Script',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#1E293B")
    )

    table_header = ParagraphStyle(
        'TH',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white,
        alignment=1
    )

    table_cell = ParagraphStyle(
        'TC',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=DARK_BLUE
    )

    table_cell_bold = ParagraphStyle(
        'TCB',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=DARK_BLUE
    )

    story = []

    # ==========================================
    # COVER / HEADER SECTION
    # ==========================================
    story.append(Paragraph("LEXVED: INSTITUTIONAL LEGAL AI & AGENTIC RAG", title_style))
    story.append(Paragraph("Complete Technical Architecture, Multi-Phase Evolution & Handover Presentation Guide", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=GOLD, spaceAfter=12))

    meta_text = (
        "<b>Platform Version:</b> 2.5 (Production Consolidated) &nbsp;|&nbsp; "
        "<b>Target Jurisprudence:</b> Indian Legal Corpus & Landmark Supreme Court Rulings<br/>"
        "<b>Core Architecture:</b> LangGraph Multi-Agent Swarm + Dual-Database Hybrid Retrieval (Pinecone/Qdrant)<br/>"
        "<b>Frontend:</b> Next.js 16.2 Turbopack with Omnitrix Model Wheel & 60/40 Split-Screen PDF Viewer<br/>"
        "<b>Documentation Purpose:</b> Evaluator Defense, Technical Interviews, and Institutional Handover"
    )
    story.append(Paragraph(meta_text, meta_style))
    story.append(Spacer(1, 14))

    # ==========================================
    # PART I: EXECUTIVE OVERVIEW & PROBLEM STATEMENT
    # ==========================================
    story.append(Paragraph("PART I: EXECUTIVE OVERVIEW & CORE ARCHITECTURE", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceAfter=8))
    
    story.append(Paragraph("<b>1. What is LexVed?</b>", h2_style))
    story.append(Paragraph(
        "LexVed is a production-grade, stateful <b>Legal Intelligence and Retrieval-Augmented Generation (RAG) Platform</b> engineered "
        "specifically for institutional legal research. Unlike generic search tools, LexVed combines deep vector search, "
        "exact statutory BM25 keyword matching, dynamic sub-query decomposition, CrossEncoder neural reranking, and "
        "autonomous multi-agent reasoning loops with built-in compliance auditing to eliminate hallucinations.",
        body_style
    ))

    story.append(Paragraph("<b>2. Why Traditional RAG Fails in Legal Environments</b>", h2_style))
    story.append(Paragraph(
        "In legal research, accuracy has zero room for error. Traditional RAG systems consistently fail due to three critical flaws:",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Linear Rigidity:</b> Standard RAG executes a hardcoded <code>Query → Retrieve → Generate</code> sequence. It cannot iterate, verify missing precedents, or choose different tools dynamically.<br/>"
        "• <b>Context Drift:</b> In multi-turn dialogue, lawyers ask follow-up questions ('What are its exceptions?'). Without intelligent query condensation, retrieval engines produce zero relevant hits.<br/>"
        "• <b>Citation Hallucinations & Lack of Accountability:</b> LLMs frequently invent non-existent statute sections or fabricate precedents. Traditional pipelines provide no mechanism to cross-examine drafts against retrieved text before answering.",
        body_style
    ))

    # Architecture Overview Table
    story.append(Spacer(1, 6))
    tech_data = [
        [Paragraph("Layer", table_header), Paragraph("Technology / Framework", table_header), Paragraph("Key Role in Platform", table_header)],
        [Paragraph("Cognitive Core", table_cell_bold), Paragraph("LangGraph + StateGraph", table_cell), Paragraph("Stateful agentic tool loops, cyclic routing, and compliance auditor checkpoints", table_cell)],
        [Paragraph("LLM Models", table_cell_bold), Paragraph("Llama-3.3-70B, Llama-3.1-8B, Cohere Command-R, Ollama Qwen 2.5", table_cell), Paragraph("Cascaded model routing: fast generation, deep brief synthesis, and resilient cloud failover", table_cell)],
        [Paragraph("Vector Database", table_cell_bold), Paragraph("Pinecone (Serverless) + Qdrant (Self-Hosted)", table_cell), Paragraph("39,589 vectors indexed; high-dimensional semantic search across legal PDFs", table_cell)],
        [Paragraph("Hybrid Retrieval", table_cell_bold), Paragraph("Dense Embeddings (BGE-M3/MPNet) + BM25 + CrossEncoder", table_cell), Paragraph("Multi-angle sub-query decomposition, Reciprocal Rank Fusion (RRF), and neural reranking", table_cell)],
        [Paragraph("Backend Framework", table_cell_bold), Paragraph("FastAPI (Python 3.10) + Uvicorn", table_cell), Paragraph("Asynchronous startup pre-warming, zero-buffer NDJSON streaming, thread-safe ContextVars", table_cell)],
        [Paragraph("Frontend Interface", table_cell_bold), Paragraph("Next.js 16.2 (Turbopack) + React 19 + TailwindCSS", table_cell), Paragraph("Omnitrix Model Wheel, inline 60/40 Split-Screen PDF Viewer, 31-KPI Audit Dashboard", table_cell)],
    ]
    t_tech = Table(tech_data, colWidths=[100, 160, 227])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK_BLUE),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_tech)
    story.append(Spacer(1, 14))

    # ==========================================
    # PART II: THE 5-PHASE ARCHITECTURAL EVOLUTION
    # ==========================================
    story.append(Paragraph("PART II: THE 5-PHASE ARCHITECTURAL EVOLUTION", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceAfter=8))

    story.append(Paragraph("<b>Phase 1: Stateful Single Agent (LangGraph Tool Loop)</b>", h2_style))
    story.append(Paragraph(
        "Transitioned the platform from a linear single-pass lookup into a <b>cyclic state machine</b>. "
        "The model acts as an autonomous router with access to a structured legal toolbox: "
        "<code>retrieve_documents</code> (hybrid retrieval), <code>extract_citations</code> (statutory regex), "
        "<code>extract_entities</code> (SpaCy legal NER), and <code>deidentify_text</code> (PII scrubbing). "
        "If search results are inadequate, the agent loops back to refine queries before synthesizing its brief.",
        body_style
    ))

    story.append(Paragraph("<b>Phase 2: Multi-Tier Memory & Intelligent Query Condensation</b>", h2_style))
    story.append(Paragraph(
        "Overcame the 'context drift' barrier by implementing an <b>Intelligent Query Condensation Engine</b>. "
        "When a user asks a follow-up inquiry, the engine examines conversational state and rephrases the input "
        "into a standalone search query preserving case titles, section codes, and party names. "
        "Paired with thread-safe session checkpointers and long-term JSON memory for client fact recall.",
        body_style
    ))

    story.append(Paragraph("<b>Phase 3: Deterministic Legal Workflow Automation (/brief)</b>", h2_style))
    story.append(Paragraph(
        "Engineered deterministic Directed Acyclic Graph (DAG) pipelines for structured legal tasks. "
        "Using macro commands like <code>/brief &lt;case_name&gt;</code>, the system executes sequential nodes: "
        "Research → Legal Citation Extraction → Structured Brief Drafting (Title, Facts, Issues, Holdings, Rationale) → PII Sanitization, "
        "delivering standardized executive briefs in seconds.",
        body_style
    ))

    story.append(Paragraph("<b>Phase 4: Collaborative Multi-Agent Swarm (/swarm)</b>", h2_style))
    story.append(Paragraph(
        "Split cognitive load across dedicated agent nodes to eliminate single-LLM tool dilution: "
        "<b>Legal Researcher</b> (dense/sparse retrieval), <b>Drafting Counsel</b> (case brief synthesis), "
        "<b>Compliance Auditor / Critic</b> (evaluates draft against retrieved source text and triggers revision loops if discrepancies exist), "
        "and <b>PII Redactor</b> (scrubs confidential identifiers).",
        body_style
    ))

    story.append(Paragraph("<b>Phase 5: Production Consolidation, Multi-Query Decomposition & UI Overhaul (Latest Release)</b>", h2_style))
    story.append(Paragraph(
        "The current production build unifies backend performance hardening with an executive presentation layer:<br/>"
        "• <b>Dynamic Multi-Query Decomposition:</b> Breaks compound questions into 2-3 focused sub-queries, queries Dense + BM25 indices concurrently, fuses hits with Reciprocal Rank Fusion (RRF), and reranks with <code>cross-encoder/ms-marco-MiniLM-L-6-v2</code>.<br/>"
        "• <b>Cascaded Model Failover:</b> Zero-downtime failover routing: Groq/Hugging Face → Cohere (<code>command-r-08-2024</code>) → Local air-gapped Ollama instances.<br/>"
        "• <b>Startup Pre-Warming:</b> Pre-loads 19,793-chunk BM25 index and neural weights asynchronously during server boot, dropping first-request latency from 40s to &lt;250ms.<br/>"
        "• <b>Executive UI Overhaul:</b> Next.js 16.2 Turbopack frontend with the Omnitrix Model Wheel, inline 60/40 Split-Screen PDF Viewer, and dark prestige aesthetic.",
        body_style
    ))
    story.append(Spacer(1, 14))

    # ==========================================
    # PART III: COMPLETE SLIDE-BY-SLIDE PRESENTATION SCRIPT
    # ==========================================
    story.append(PageBreak())
    story.append(Paragraph("PART III: SLIDE-BY-SLIDE PRESENTATION SCRIPT & DEMO GUIDE", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceAfter=8))
    story.append(Paragraph(
        "Use this section as your definitive presentation script during project evaluations, design reviews, or interviews. "
        "Each slide contains exact verbatim talking points and corresponding live UI demonstration steps.",
        body_style
    ))

    # Presentation Table
    pres_data = [
        [Paragraph("Slide / Stage", table_header), Paragraph("Spoken Script ('What to Say')", table_header), Paragraph("Live Screen Demo ('What to Show')", table_header)],
        
        [
            Paragraph("<b>Slide 0</b><br/>Problem Statement & Hook<br/><i>(30 sec)</i>", table_cell_bold),
            Paragraph(
                "\"Good morning. Today I am presenting <b>LexVed</b>, an institutional-grade legal intelligence platform. "
                "Traditional RAG pipelines fail in law because of <b>context drift</b>, <b>citation hallucinations</b>, and <b>rigid linear execution</b>. "
                "A standard system retrieves documents and generates text blindly without fact-checking itself. "
                "LexVed transforms this through a 5-phase architectural evolution into a stateful, autonomous legal agent with self-correcting compliance auditing.\"",
                script_style
            ),
            Paragraph("Display the <b>Landing Page</b>. Point out the 4 core pillars: Multi-Agent Swarm, Hybrid RAG, Citation Audit, and Sub-Query Decomposition.", table_cell)
        ],
        
        [
            Paragraph("<b>Slide 1</b><br/>Phase 1: Stateful LangGraph Agent<br/><i>(45 sec)</i>", table_cell_bold),
            Paragraph(
                "\"In <b>Phase 1</b>, we replaced the rigid <code>Retrieve → Generate</code> pipeline with a cyclic state machine built on <b>LangGraph</b>. "
                "The agent acts as an autonomous router: it reasons first, decides which tools to invoke from our legal toolbox—such as hybrid search, citation extraction, or PII redaction—and loops back to evaluate tool results before ever generating an answer.\"",
                script_style
            ),
            Paragraph("Switch the mode pill to <b>AGENT</b>. Send a query and expand the <b>Reasoning Trace accordion</b> showing thoughts and tool calls.", table_cell)
        ],

        [
            Paragraph("<b>Slide 2</b><br/>Phase 2: Multi-Tier Memory & Condensation<br/><i>(45 sec)</i>", table_cell_bold),
            Paragraph(
                "\"In <b>Phase 2</b>, we solved conversational context drift. When a lawyer asks a follow-up like <i>'What are the exceptions to this liability?'</i>, "
                "standard RAG fails because searching for 'exceptions' without the case name yields zero hits. "
                "Our <b>Query Condensation Engine</b> rephrases follow-ups into standalone legal search queries preserving case names and section codes, paired with thread-safe session checkpointers.\"",
                script_style
            ),
            Paragraph("Ask a primary legal question, then send a follow-up starting with <i>'What are its statutory requirements?'</i>. Show the terminal/trace rephrasing it cleanly.", table_cell)
        ],

        [
            Paragraph("<b>Slide 3</b><br/>Phases 3 & 4: Workflows & Swarm<br/><i>(45 sec)</i>", table_cell_bold),
            Paragraph(
                "\"In <b>Phases 3 and 4</b>, we introduced workflow automation and multi-agent swarms. "
                "Using <code>/brief</code>, the system runs a deterministic DAG drafting structured legal briefs in seconds. "
                "Under <code>/swarm</code>, cognitive load is distributed among specialized agents: a <b>Researcher</b>, a <b>Drafting Counsel</b>, a <b>PII Redactor</b>, and a <b>Compliance Auditor</b> that critiques the draft line-by-line against raw documents to guarantee zero hallucinations.\"",
                script_style
            ),
            Paragraph("Show a structured brief output with Title, Facts, Issues, Holdings, and Rationale sections clearly demarcated.", table_cell)
        ],

        [
            Paragraph("<b>Slide 4</b><br/>Phase 5: Production Hardening & UI<br/><i>(60 sec)</i>", table_cell_bold),
            Paragraph(
                "\"In <b>Phase 5</b>, we hardened LexVed for production: "
                "First, <b>Dynamic Multi-Query Decomposition</b> splits compound questions into 2-3 sub-queries, searching our 39,589-vector Pinecone index and BM25 concurrently via RRF and CrossEncoder reranking. "
                "Second, <b>Cascaded Fallback</b> guarantees 100% uptime: if cloud endpoints hit limits, it immediately fails over to Cohere or local Ollama. "
                "Third, <b>Startup Pre-Warming</b> drops first-token latency below 250ms. "
                "And our modern UI features an interactive <b>Model Wheel</b> and inline <b>60/40 Split-Screen PDF Viewer</b>.\"",
                script_style
            ),
            Paragraph("Click the <b>Model Wheel</b> to demonstrate animated switching between Fast, Reasoning, and Swarm. Click a citation badge to open the <b>Split-Screen PDF Viewer</b>.", table_cell)
        ],

        [
            Paragraph("<b>Slide 5</b><br/>Conclusion & QA Verification<br/><i>(15 sec)</i>", table_cell_bold),
            Paragraph(
                "\"We audited LexVed across a 31-dimension KPI benchmark suite (ROUGE, BERTScore, Faithfulness, Citation Precision) and verified it end-to-end against Supreme Court landmark jurisprudence. "
                "LexVed is fully functional, resilient, and ready for institutional legal deployment. Thank you.\"",
                script_style
            ),
            Paragraph("Display the <b>Metrics Dashboard</b> tab showing side-by-side comparative charts and the 86+ verified history entries.", table_cell)
        ]
    ]

    t_pres = Table(pres_data, colWidths=[90, 230, 167])
    t_pres.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK_BLUE),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_pres)
    story.append(Spacer(1, 14))

    # ==========================================
    # PART IV: EVALUATOR DEFENSE & TECHNICAL Q&A
    # ==========================================
    story.append(Paragraph("<b>Evaluator Defense & Technical Q&A Matrix</b>", h2_style))
    story.append(Paragraph(
        "Be prepared to answer these common technical questions from interviewers or evaluators:",
        body_style
    ))

    qa_data = [
        [Paragraph("Anticipated Evaluator Question", table_header), Paragraph("Authoritative Answer to Deliver", table_header)],
        [
            Paragraph("<b>How do you prevent hallucinations in legal briefs?</b>", table_cell_bold),
            Paragraph("We employ a two-tier defense: First, the CrossEncoder reranker scores context passages before prompting, discarding irrelevant noise. Second, the LangGraph Compliance Auditor node inspects generated statements against the retrieved text, looping back for automated revision if ungrounded assertions are found.", table_cell)
        ],
        [
            Paragraph("<b>Why use a Dual-Database (Pinecone + Qdrant) architecture?</b>", table_cell_bold),
            Paragraph("Pinecone serverless provides high scalability for our 39,589-vector production repository without managing cloud servers. Qdrant provides a local, air-gapped containerized option for sensitive on-premise deployments where client data cannot leave the private network.", table_cell)
        ],
        [
            Paragraph("<b>What happens if the primary LLM API hits rate limits or goes down?</b>", table_cell_bold),
            Paragraph("Our generator incorporates an automated cascaded fallback: if Groq or Hugging Face returns HTTP 402/429 status codes, the stream seamlessly fails over to Cohere Command-R, and if offline, to local GPU-accelerated Ollama instances without terminating user sessions.", table_cell)
        ],
        [
            Paragraph("<b>How do you handle complex multi-statute legal questions?</b>", table_cell_bold),
            Paragraph("Via Dynamic Query Decomposition: Llama-3.1-8B extracts 2-3 focused search queries, executes concurrent dense and sparse searches across all of them, merges results via Reciprocal Rank Fusion (RRF), and scores them with a CrossEncoder before prompting.", table_cell)
        ],
    ]
    t_qa = Table(qa_data, colWidths=[160, 327])
    t_qa.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK_BLUE),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_qa)
    story.append(Spacer(1, 14))

    # ==========================================
    # PART V: SCIENTIFIC BENCHMARKS & QA VERIFICATION
    # ==========================================
    story.append(PageBreak())
    story.append(Paragraph("PART IV: SCIENTIFIC BENCHMARKS & QA VERIFICATION SCORECARD", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceAfter=8))
    story.append(Paragraph(
        "LexVed incorporates a 31-metric evaluation suite (M1-M31) measuring infrastructure latency, retrieval quality, "
        "lexical precision, and grounded legal faithfulness. Below are the verified results from the automated QA test suite:",
        body_style
    ))

    scorecard_data = [
        [Paragraph("Test ID", table_header), Paragraph("Legal Domain & Query Focus", table_header), Paragraph("Retrieved Landmark Precedents", table_header), Paragraph("Result", table_header), Paragraph("Latency", table_header)],
        [Paragraph("TC-1", table_cell_bold), Paragraph("Section 138 NI Act: Guarantor liability for security cheques", table_cell), Paragraph("<i>I.C.D.S. Ltd vs. Beena Shabeer (2002)</i>", table_cell), Paragraph("<b>PASSED</b>", table_cell_bold), Paragraph("5.80s", table_cell)],
        [Paragraph("TC-2", table_cell_bold), Paragraph("Service Law: Family Benefit Scheme vs. Compassionate Appointment", table_cell), Paragraph("<i>Balbir Kaur vs. Steel Authority of India (2000)</i>", table_cell), Paragraph("<b>PASSED</b>", table_cell_bold), Paragraph("7.24s", table_cell)],
        [Paragraph("TC-3", table_cell_bold), Paragraph("Multi-Turn Memory: Statutory defenses for cheque dishonour complaint", table_cell), Paragraph("<i>Cref Finance Ltd vs. Shree Shanthi Homes (2005)</i>", table_cell), Paragraph("<b>PASSED</b>", table_cell_bold), Paragraph("38.91s", table_cell)],
        [Paragraph("TC-4", table_cell_bold), Paragraph("Sub-Query Decomposition: Section 319 Cr.P.C. court powers & scope", table_cell), Paragraph("Decomposed into 3 targeted parallel search vectors", table_cell), Paragraph("<b>PASSED</b>", table_cell_bold), Paragraph("5.49s", table_cell)],
        [Paragraph("TC-5", table_cell_bold), Paragraph("Audit Trail Persistence: Historical logging & latency metrics", table_cell), Paragraph("86+ verified queries indexed with latency and tokens", table_cell), Paragraph("<b>PASSED</b>", table_cell_bold), Paragraph("&lt;0.01s", table_cell)],
    ]
    t_sc = Table(scorecard_data, colWidths=[40, 160, 167, 60, 60])
    t_sc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK_BLUE),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_sc)
    story.append(Spacer(1, 14))

    # ==========================================
    # PART VI: SYSTEM QUICK-START & OPERATIONAL GUIDE
    # ==========================================
    story.append(Paragraph("PART V: SYSTEM QUICK-START & OPERATIONAL GUIDE", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceAfter=8))

    story.append(Paragraph("<b>1. How to Launch LexVed</b>", h2_style))
    story.append(Paragraph(
        "<b>Terminal 1 — Backend API (FastAPI on Port 5000):</b><br/>"
        "<code>cd /home/arjun/Desktop/LexVed/backend && source venv/bin/activate && python3 app.py</code><br/><br/>"
        "<b>Terminal 2 — Frontend Interface (Next.js 16.2 Turbopack on Port 3000 / 3001):</b><br/>"
        "<code>cd /home/arjun/Desktop/LexVed/frontend && npm run dev</code>",
        body_style
    ))

    story.append(Paragraph("<b>2. Default Access Credentials</b>", h2_style))
    auth_data = [
        [Paragraph("User Role", table_header), Paragraph("Username", table_header), Paragraph("Password", table_header), Paragraph("Access Privileges", table_header)],
        [Paragraph("Legal Researcher", table_cell_bold), Paragraph("<code>user</code>", table_cell), Paragraph("<code>lexved2025</code>", table_cell), Paragraph("Universal & Agentic Chat, PDF Viewer, Case Upload", table_cell)],
        [Paragraph("System Administrator", table_cell_bold), Paragraph("<code>admin</code>", table_cell), Paragraph("<code>lexved@admin</code>", table_cell), Paragraph("Full Access, Global Query History, Health Checks, KPI Audit", table_cell)],
    ]
    t_auth = Table(auth_data, colWidths=[110, 80, 100, 197])
    t_auth.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK_BLUE),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_auth)
    story.append(Spacer(1, 14))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated updated PDF at: {filename}")

if __name__ == "__main__":
    build_pdf()
