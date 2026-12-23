# LexVed Frontend: Legal Intelligence Interface

The presentation layer of LexVed is a high-prestige, responsive web application engineered with **Next.js 16.2**, **React 19**, **TailwindCSS 4**, and **Framer Motion**. Designed around an executive "All Black But Gold" dark aesthetic, it features real-time agent reasoning visualization, an interactive Model Wheel, a split-screen PDF reader, and institutional metric auditing dashboards.

---

## Key Features & UI Components

### 1. Interactive Agent Wheel (`components/ModelWheel.tsx`)
* An animated selector on the workspace header allowing lawyers to switch models in real-time.
* Supports **Fast RAG** (`llama-3.1-8b-instant`), **Deep Reasoning** (`llama-3.3-70b-versatile`), **Cohere Fallback**, and **Autonomous Swarm**.
* Features continuous system health monitoring and live status badges for Ollama and Pinecone connections.

### 2. High-Prestige Landing Page (`components/LandingPage.tsx`)
* Introduces the platform architecture, highlighting the 4 core pillars: Multi-Agent Swarm, Dual-Database Hybrid Retrieval, Cryptographic PDF Fingerprinting, and 27-KPI Benchmark Suite.
* Includes quick-start CTA to launch directly into the legal research workspace.

### 3. Redesigned Authentication Experience (`components/LoginPage.tsx`)
* Dedicated profile tabs for **Legal Researcher** and **System Administrator**.
* Built-in credential autofill for rapid demonstration and testing.
* Client-side token lifecycle management with automatic JWT injection in all API calls.

### 4. Unified Input Bar (`components/InputBar.tsx`)
* Interactive glassmorphic mode toggle pill (`STANDARD` vs. `AGENT`).
* Multi-line expandable text entry with `Enter` (submit) and `Shift + Enter` (newline).
* Macro command triggers for `/brief <case>` and `/swarm <query>`.
* Live streaming throughput indicators (tokens/second and TTFT).

### 5. Interactive Split-Screen PDF Viewer & Highlight Pane (`app/page.tsx`)
* Clicking on any cited case law in the chat stream splits the viewport into a 60% Chat / 40% PDF side panel.
* Loads the exact referenced page via an authenticated PDF stream.
* A bottom highlight panel renders the matching sentence snippet for immediate verification.

### 6. Institutional Audit Dashboard (`components/MetricsDashboard.tsx`)
* Visualizes real-time performance across 31 evaluation dimensions (M1-M31).
* Side-by-side comparative pipeline benchmarking (Baseline Primitive vs. Enhanced Agentic).

---

## Directory Structure

```text
frontend/
├── app/
│   ├── globals.css          # Core design tokens, gradients, and custom scrollbars
│   ├── layout.tsx           # Root HTML layout with prestige fonts
│   └── page.tsx             # Main workspace, chat stream handler, split-screen PDF viewer
├── components/
│   ├── AdminPanel.tsx       # System administration, history reset, user overview
│   ├── AuthContext.tsx      # Global React Context for JWT auth state
│   ├── CaseFilesModal.tsx   # PDF upload, ingestion status, and case file manager
│   ├── ChatHistory.tsx      # Collapsible chat session history with search filters
│   ├── CitationCard.tsx     # Smart interactive case citation badges
│   ├── InputBar.tsx         # Unified input bar with agentic mode toggle
│   ├── LandingPage.tsx      # Welcome hero and platform feature showcase
│   ├── LoginPage.tsx        # Glassmorphic dual-role authentication modal
│   ├── MetricsDashboard.tsx # 31-KPI comparative benchmark visualizer
│   ├── ModelWheel.tsx       # Dynamic model router with active health checks
│   ├── ResearchHistoryModal.tsx # Full query history audit trail
│   ├── Sidebar.tsx          # Collapsible navigation, user card, and session controls
│   └── WelcomeHero.tsx      # In-chat prompt suggestions and legal guidelines
├── public/                  # High-resolution legal iconography & brand assets
└── package.json             # Next.js 16.2, TailwindCSS 4, Framer Motion dependencies
```

---

## Getting Started

### 1. Prerequisites
- **Node.js**: v18.0.0 or higher
- **LexVed Backend**: Running at `http://127.0.0.1:5000`

### 2. Installation
```bash
cd frontend
npm install
```

### 3. Environment Configuration
Create a `.env.local` file in the `frontend` root (optional; defaults to `http://127.0.0.1:5000`):
```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:5000
```

### 4. Development Server
Launch the application with Turbopack acceleration:
```bash
npm run dev
```
*Access the interface at `http://localhost:3000` (or `http://localhost:3001` if port 3000 is occupied).*

### 5. Production Build
Verify TypeScript correctness and compile optimized production bundles:
```bash
npm run build
npm start
```

---

## Default Testing Credentials

| Role | Username | Password | Privileges |
|---|---|---|---|
| **Legal Researcher** | `user` | `lexved2025` | Universal & Agentic Chat, PDF Viewer, File Ingestion |
| **System Administrator** | `admin` | `lexved@admin` | Full Workspace, System Configuration, KPI Dashboard |
