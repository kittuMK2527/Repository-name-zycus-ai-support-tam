# AI Support & TAM Intelligence Platform

An internal AI platform supporting Technical Support and Technical Account Management (TAM) teams with intelligent ticket triage, account health analysis, and a comprehensive evaluation framework.

---

## 1. Overview

This platform provides two core capabilities:

1. **Intelligent Ticket Triage** — Automatically classify, prioritize, and route support tickets with structured analysis and draft responses.
2. **TAM Account Health Summariser** — Generate actionable account health briefs for QBR preparation with risk detection and talking points.

Both capabilities are backed by a RAG-based knowledge base retrieval system and served through a professional Streamlit UI and FastAPI endpoints.

## 2. Problem

Support teams handle hundreds of tickets daily with varying urgency and complexity. TAMs need to prepare comprehensive account briefs from scattered data sources. Manual triage is slow, inconsistent, and error-prone.

## 3. Solution

An AI-powered platform that:
- Retrieves relevant knowledge base content for each ticket
- Classifies urgency using rule-based evidence extraction
- Generates structured triage assessments with reasoning
- Detects churn and escalation risks from ticket and account data
- Produces executive summaries for QBR preparation
- Provides a professional UI for non-technical users

## 4. Architecture

### 4.1 High-Level System Architecture

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                        AI Support & TAM Intelligence                        ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐          ║
║  │                 │    │                 │    │                 │          ║
║  │   🎨 Streamlit  │    │   ⚡ FastAPI     │    │   🧪 Pytest     │          ║
║  │      UI         │    │    Routes       │    │   / CLI         │          ║
║  │                 │    │                 │    │                 │          ║
║  │  Port: 8501     │    │  Port: 8000     │    │  Standalone     │          ║
║  └────────┬────────┘    └────────┬────────┘    └────────┬────────┘          ║
║           │                      │                      │                    ║
║           └──────────────────────┼──────────────────────┘                    ║
║                                  │                                           ║
║                    ┌─────────────┴─────────────┐                             ║
║                    │                           │                             ║
║                    │     📦 Service Layer       │                             ║
║                    │     (Business Logic)      │                             ║
║                    ├───────────────────────────┤                             ║
║                    │  📋 Triage Service         │                             ║
║                    │  🏢 TAM Service            │                             ║
║                    │  📊 Evaluation Harness    │                             ║
║                    └─────────────┬─────────────┘                             ║
║                                  │                                           ║
║              ┌───────────────────┼───────────────────┐                       ║
║              │                   │                   │                       ║
║    ┌─────────┴─────────┐  ┌──────┴──────┐  ┌────────┴────────┐             ║
║    │                   │  │             │  │                  │             ║
║    │  🔍 Retrieval     │  │  🤖 LLM     │  │  📂 Data         │             ║
║    │     Engine        │  │   Client    │  │    Loaders      │             ║
║    │                   │  │             │  │                  │             ║
║    │  TF-IDF Search    │  │ OpenAI API  │  │  JSON / CSV      │             ║
║    │  Cosine Similarity│  │ Temp: 0     │  │  Loaders         │             ║
║    └─────────┬─────────┘  └─────────────┘  └──────────────────┘             ║
║              │                                                              ║
║    ┌─────────┴─────────┐                                                   ║
║    │                   │                                                   ║
║    │  📚 Knowledge     │                                                   ║
║    │     Base          │                                                   ║
║    │                   │                                                   ║
║    │  9 MD documents   │                                                   ║
║    │  Product docs     │                                                   ║
║    │  Error guides     │                                                   ║
║    └───────────────────┘                                                   ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

### 4.2 Task 1 — Ticket Triage Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         📋 TICKET TRIAGE PIPELINE                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌───────────────┐                                                          │
│  │ Ticket Input  │  Subject + Body                                          │
│  │  (User/API)   │                                                          │
│  └───────┬───────┘                                                          │
│          │                                                                  │
│          ▼                                                                  │
│  ┌───────────────────────────────────────────┐                              │
│  │  🔍 Step 1: KB Retrieval                  │                              │
│  │                                           │                              │
│  │  • TF-IDF vectorization of ticket text    │                              │
│  │  • Cosine similarity against 9 KB docs    │                              │
│  │  • Return top-k relevant chunks           │                              │
│  │  • Extract evidence quotes                │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  ⚖️  Step 2: Rule-Based Classification    │                              │
│  │                                           │                              │
│  │  • Keyword matching for product area      │                              │
│  │  • Pattern detection for issue category   │                              │
│  │  • Evidence extraction for urgency        │                              │
│  │  • Known issue matching                   │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  🧠 Step 3: LLM Reasoning Generation     │                              │
│  │                                           │                              │
│  │  • Inject retrieved context into prompt   │                              │
│  │  • Generate reasoning explanation         │                              │
│  │  • Draft first response message           │                              │
│  │  • Temperature = 0 (deterministic)        │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  📤 Step 4: Structured Output             │                              │
│  │                                           │                              │
│  │  • Validate schema (Pydantic)             │                              │
│  │  • Return JSON response                   │                              │
│  │                                           │                              │
│  │  Output Fields:                           │                              │
│  │  ├── product_area                         │                              │
│  │  ├── issue_category                      │                              │
│  │  ├── urgency (P1-P4)                      │                              │
│  │  ├── reasoning                            │                              │
│  │  ├── known_issue (bool)                   │                              │
│  │  ├── knowledge_base_matches[]             │                              │
│  │  ├── recommended_responder_team           │                              │
│  │  └── draft_first_response                 │                              │
│  └───────────────────────────────────────────┘                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.3 Task 2 — Account Health Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    🏢 ACCOUNT HEALTH PIPELINE                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌───────────────┐                                                          │
│  │  Account ID   │  e.g., ACC-3336                                          │
│  │  (User/API)   │                                                          │
│  └───────┬───────┘                                                          │
│          │                                                                  │
│          ▼                                                                  │
│  ┌───────────────────────────────────────────┐                              │
│  │  🔎 Step 1: Account Lookup                │                              │
│  │                                           │                              │
│  │  • Load accounts.json                     │                              │
│  │  • Fetch account metadata                 │                              │
│  │  • Health status, TAM, ARR, NPS           │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  📅 Step 2: 90-Day Ticket Filter          │                              │
│  │                                           │                              │
│  │  • Load tickets.csv                       │                              │
│  │  • Filter by created_at (last 90 days)    │                              │
│  │  • Filter by account_id                   │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  ⚠️  Step 3: Risk Detection               │                              │
│  │                                           │                              │
│  │  • Churn signals (competitor mentions)    │                              │
│  │  • Escalation flags (exec involvement)    │                              │
│  │  • Recurring issue patterns               │                              │
│  │  • Data loss incidents                    │                              │
│  │  • Performance degradation                │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  📊 Step 4: Metric Calculation            │                              │
│  │                                           │                              │
│  │  • Total tickets (90d)                    │                              │
│  │  • Open tickets count                     │                              │
│  │  • P1 tickets count                       │                              │
│  │  • Health status determination            │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  🧠 Step 5: LLM Summary Generation       │                              │
│  │                                           │                              │
│  │  • Executive summary (3-5 sentences)      │                              │
│  │  • Risk explanations                      │                              │
│  │  • Talking points for QBR                 │                              │
│  │  • Temperature = 0 (deterministic)        │                              │
│  └─────────────────────┬─────────────────────┘                              │
│                        │                                                    │
│                        ▼                                                    │
│  ┌───────────────────────────────────────────┐                              │
│  │  📤 Step 6: Structured Output             │                              │
│  │                                           │                              │
│  │  Output Fields:                           │                              │
│  │  ├── account_id                           │                              │
│  │  ├── company                              │                              │
│  │  ├── executive_summary                    │                              │
│  │  ├── open_risks[]                         │                              │
│  │  │   ├── ticket_id                        │                              │
│  │  │   ├── risk_type                        │                              │
│  │  │   ├── reason                           │                              │
│  │  │   └── evidence_quote                   │                              │
│  │  ├── recommended_talking_points[]         │                              │
│  │  └── metrics                              │                              │
│  └───────────────────────────────────────────┘                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.4 RAG Retrieval Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       🔍 RAG RETRIEVAL FLOW                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                     Knowledge Base (9 MD files)                     │    │
│  │  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐          │    │
│  │  │ DataBridge│ │ CloudSync │ │AnalyticsHub│ │ SSO Guide │  ...     │    │
│  │  │    Pro    │ │    Pro    │ │           │ │           │          │    │
│  │  └─────┬─────┘ └─────┬─────┘ └─────┬─────┘ └─────┬─────┘          │    │
│  └────────┼──────────────┼──────────────┼──────────────┼───────────────┘    │
│           │              │              │              │                    │
│           ▼              ▼              ▼              ▼                    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    📄 Document Chunking                             │    │
│  │                                                                     │    │
│  │  • Split on '---' horizontal rules                                  │    │
│  │  • Preserve heading hierarchy                                       │    │
│  │  • Each chunk = { content, document, section }                      │    │
│  └───────────────────────────┬─────────────────────────────────────────┘    │
│                              │                                              │
│                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    🧮 TF-IDF Vectorization                         │    │
│  │                                                                     │    │
│  │  • Tokenize text                                                    │    │
│  │  • Compute term frequency (TF)                                      │    │
│  │  • Apply inverse document frequency (IDF)                           │    │
│  │  • Build sparse TF-IDF matrix                                       │    │
│  └───────────────────────────┬─────────────────────────────────────────┘    │
│                              │                                              │
│  Query: "ERR_CONNECTION_TIMEOUT"                                             │
│                              │                                              │
│                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    📐 Cosine Similarity                             │    │
│  │                                                                     │    │
│  │  • Vectorize query text                                             │    │
│  │  • Compute similarity against all chunks                            │    │
│  │  • Sort by score descending                                         │    │
│  │  • Return top-k (default: 5) results                                │    │
│  └───────────────────────────┬─────────────────────────────────────────┘    │
│                              │                                              │
│                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    📋 Retrieved Context                              │    │
│  │                                                                     │    │
│  │  ┌──────────────────────────────────────────────────────────────┐   │    │
│  │  │ Chunk 1 (score: 0.89)                                        │   │    │
│  │  │ Document: databridge-pro.md                                  │   │    │
│  │  │ Section: Error Codes                                         │   │    │
│  │  │ Content: "ERR_CONNECTION_TIMEOUT — Source unreachable..."     │   │    │
│  │  └──────────────────────────────────────────────────────────────┘   │    │
│  │  ┌──────────────────────────────────────────────────────────────┐   │    │
│  │  │ Chunk 2 (score: 0.72)                                        │   │    │
│  │  │ Document: cloudsync-pro.md                                   │   │    │
│  │  │ Section: Troubleshooting                                     │   │    │
│  │  │ Content: "Connection issues often stem from firewall..."     │   │    │
│  │  └──────────────────────────────────────────────────────────────┘   │    │
│  │                              ...                                    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.5 Evaluation Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     📊 EVALUATION HARNESS FLOW                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌───────────────┐                                                          │
│  │  Test Cases   │  10 cases (5 Task 1 + 5 Task 2)                         │
│  │  (evals/)     │                                                          │
│  └───────┬───────┘                                                          │
│          │                                                                  │
│          ▼                                                                  │
│  ┌───────────────────────────────────────────┐                              │
│  │  🔄 For Each Test Case:                   │                              │
│  │                                           │                              │
│  │  ┌─────────────────────────────────────┐  │                              │
│  │  │ 1. Run Service (Triage / TAM)       │  │                              │
│  │  │    └── Compare against expected     │  │                              │
│  │  └──────────────────────┬──────────────┘  │                              │
│  │                         │                 │                              │
│  │                         ▼                 │                              │
│  │  ┌─────────────────────────────────────┐  │                              │
│  │  │ 2. Rule-Based Scoring               │  │                              │
│  │  │    ├── Schema validity              │  │                              │
│  │  │    ├── Required fields present      │  │                              │
│  │  │    ├── Urgency validation           │  │                              │
│  │  │    ├── Evidence quote matching      │  │                              │
│  │  │    └── No fabricated ticket IDs     │  │                              │
│  │  └──────────────────────┬──────────────┘  │                              │
│  │                         │                 │                              │
│  │                         ▼                 │                              │
│  │  ┌─────────────────────────────────────┐  │                              │
│  │  │ 3. LLM-as-Judge Scoring            │  │                              │
│  │  │    ├── Semantic quality assessment   │  │                              │
│  │  │    ├── Reasoning quality            │  │                              │
│  │  │    └── Response helpfulness         │  │                              │
│  │  └──────────────────────┬──────────────┘  │                              │
│  │                         │                 │                              │
│  │                         ▼                 │                              │
│  │  ┌─────────────────────────────────────┐  │                              │
│  │  │ 4. Combined Score                   │  │                              │
│  │  │    └── Pass/Fail + Quality Score    │  │                              │
│  │  └─────────────────────────────────────┘  │                              │
│  └───────────────────────────────────────────┘                              │
│          │                                                                  │
│          ▼                                                                  │
│  ┌───────────────────────────────────────────┐                              │
│  │  📄 Evaluation Report                     │                              │
│  │                                           │                              │
│  │  ├── Summary                              │                              │
│  │  │   ├── Total tests                      │                              │
│  │  │   ├── Pass rate                        │                              │
│  │  │   ├── Average quality score            │                              │
│  │  │   ├── Task 1 score                     │                              │
│  │  │   └── Task 2 score                     │                              │
│  │  │                                       │                              │
│  │  └── Per-test Results                     │                              │
│  │      ├── Test ID                          │                              │
│  │      ├── Passed/Failed                    │                              │
│  │      ├── Quality score                    │                              │
│  │      └── Failure reason (if failed)       │                              │
│  └───────────────────────────────────────────┘                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.6 Data Flow Summary

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        🔄 COMPLETE DATA FLOW                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│                          ┌─────────────┐                                    │
│                          │    User     │                                    │
│                          └──────┬──────┘                                    │
│                                 │                                           │
│              ┌──────────────────┼──────────────────┐                        │
│              │                  │                  │                        │
│              ▼                  ▼                  ▼                        │
│    ┌─────────────────┐ ┌───────────────┐ ┌───────────────┐                 │
│    │  Streamlit UI   │ │  FastAPI API  │ │  CLI/Tests    │                 │
│    │                 │ │               │ │               │                 │
│    │  POST /triage   │ │  POST /api/   │ │  pytest       │                 │
│    │  POST /health   │ │   v1/triage   │ │  evaluate     │                 │
│    └────────┬────────┘ │  POST /api/   │ └───────┬───────┘                 │
│             │          │   v1/account  │         │                         │
│             │          └───────┬───────┘         │                         │
│             │                  │                 │                         │
│             └──────────────────┼─────────────────┘                         │
│                                │                                            │
│                                ▼                                            │
│                    ┌───────────────────────┐                               │
│                    │    Service Layer      │                               │
│                    │                       │                               │
│                    │  triage_ticket()      │                               │
│                    │  get_account_health() │                               │
│                    │  run_evaluation()     │                               │
│                    └───────────┬───────────┘                               │
│                                │                                            │
│              ┌─────────────────┼─────────────────┐                          │
│              │                 │                 │                          │
│              ▼                 ▼                 ▼                          │
│    ┌─────────────────┐ ┌───────────────┐ ┌───────────────┐                 │
│    │   Retrieval     │ │    LLM        │ │    Data       │                 │
│    │                 │ │   Client      │ │   Loaders     │                 │
│    │  • Load KB      │ │               │ │               │                 │
│    │  • Chunk docs   │ │  • OpenAI     │ │  • accounts   │                 │
│    │  • TF-IDF       │ │  • Fallback   │ │    .json      │                 │
│    │  • Cosine sim   │ │    mode       │ │  • tickets    │                 │
│    │  • Top-k        │ │  • Temp=0     │ │    .csv       │                 │
│    └────────┬────────┘ └───────────────┘ └───────────────┘                 │
│             │                                                               │
│             ▼                                                               │
│    ┌─────────────────┐                                                       │
│    │  Knowledge Base │                                                       │
│    │                 │                                                       │
│    │  9 MD files     │                                                       │
│    │  • DataBridge   │                                                       │
│    │  • CloudSync    │                                                       │
│    │  • AnalyticsHub │                                                       │
│    │  • SSO Guide    │                                                       │
│    │  • ...          │                                                       │
│    └─────────────────┘                                                       │
│                                                                             │
│    ┌─────────────────────────────────────────────────────────────────┐      │
│    │                    Output (JSON Response)                       │      │
│    │                                                                 │      │
│    │  Task 1: { product_area, urgency, reasoning, ... }             │      │
│    │  Task 2: { executive_summary, risks[], talking_points[] }      │      │
│    └─────────────────────────────────────────────────────────────────┘      │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 5. Task 1 — Intelligent Ticket Triage

**Marks: 30**

Accepts a support ticket (subject + body) and returns structured analysis:

- **Product Area** classification
- **Issue Category** (Bug, Feature Request, How-To, Performance, etc.)
- **Urgency** (P1–P4) with evidence-based reasoning
- **Known Issue** detection against knowledge base
- **KB References** with relevance and evidence
- **Responder Team** recommendation
- **Draft First Response** message

### Priority Methodology

| Priority | Criteria |
|----------|----------|
| P1 | Production outage, business stopped, security breach |
| P2 | Major impact, >50 users affected, no workaround |
| P3 | Moderate impact, workaround available, escalation signals |
| P4 | Minor issue, cosmetic, low impact |

## 6. Task 2 — TAM Account Health Summariser

**Marks: 25**

Generates a comprehensive account brief with:

- **Executive Summary** (3–5 sentences for QBR preparation)
- **Open Risks & Flagged Issues** with ticket IDs, risk types, reasons, and evidence quotes
- **Recommended Talking Points** based on account data and ticket history

Filters tickets to the **last 90 days** based on `created_at` timestamp.

### Risk Types

- **Churn** — Competitor mentions, declining usage, low NPS
- **Escalation** — Executive involvement, severe frustration
- **Recurring** — Persistent unresolved issues
- **Data Loss** — Data corruption or loss incidents
- **Performance** — Significant degradation

## 7. Task 3 — Evaluation Harness

**Marks: 20**

10 test cases (5 for Task 1, 5 for Task 2) with rule-based scoring:

### Task 1 Criteria
- Schema validity
- Urgency/Priority validation
- Product area present
- Issue category present
- Reasoning present
- KB source validity
- Responder team present
- Response present

### Task 2 Criteria
- Account ID valid
- Executive summary present (3–5 sentences)
- Risks identified
- Evidence quote matches source
- Talking points present
- No fabricated ticket IDs
- Metrics present

## 8. Task 4 — Design Note

See [design_note.md](design_note.md) for detailed coverage of:
- Failure Modes and Mitigations
- Latency vs Quality Trade-offs
- Data Sensitivity and Security
- Scaling Considerations

## 9. UI

Professional Streamlit interface with 4 pages:

1. **Ticket Triage** — Input ticket, view analysis results
2. **Account Health** — Select account, generate health brief
3. **Evaluation Dashboard** — View test results and scores
4. **System Information** — Architecture, configuration, methodology

## 10. RAG Methodology

- **Retrieval:** TF-IDF lexical search (deterministic, no external API)
- **Chunking:** Split on `---` horizontal rules, preserve heading hierarchy
- **Retrieval:** Top-k relevant chunks by cosine similarity
- **Grounding:** LLM instructed to use only retrieved content
- **Anti-hallucination:** Never invent KB documents or solutions

## 11. Evaluation Methodology

- Rule-based scoring for structural and format validation
- LLM-as-judge for semantic quality assessment
- Evidence verification against source data
- Deterministic scoring (reproducible results)

## 12. Determinism

- Temperature = 0 for all LLM calls
- Deterministic TF-IDF retrieval (no randomness)
- Stable sorting and post-processing
- Deterministic input processing

**Note:** LLM outputs may have minor variations due to floating-point arithmetic across hardware, but the low temperature minimizes this.

## 13. Security

- API keys stored in environment variables (`.env`)
- `.env` excluded from version control
- No secrets in code or logs
- No real customer data used
- Synthetic dataset only

## 14. Setup

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd <repository-name>

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and add your LLM_API_KEY
```

## 15. Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_API_KEY` | (empty) | API key for LLM provider |
| `LLM_BASE_URL` | `https://api.openai.com/v1` | LLM API base URL |
| `LLM_MODEL` | `gpt-4o-mini` | LLM model name |
| `LLM_TEMPERATURE` | `0` | LLM temperature (0 = deterministic) |
| `RETRIEVAL_TOP_K` | `5` | Number of KB chunks to retrieve |

## 16. Running the Application

### Start Everything (Recommended)

```bash
python run.py
```

This starts both services with a single command:

| Service | URL |
|---------|-----|
| 🎨 Streamlit UI | `http://localhost:8501` |
| ⚡ FastAPI Backend | `http://localhost:8000` |
| 📚 API Docs | `http://localhost:8000/docs` |

Press `Ctrl+C` to gracefully shut down all services.

### Individual Services

```bash
# Start only the Streamlit UI
python run.py --ui

# Start only the FastAPI backend
python run.py --backend
```

### Direct Commands

```bash
# Streamlit UI directly
streamlit run ui/streamlit_app.py

# FastAPI Server directly
uvicorn app.api.routes:app --reload --host 0.0.0.0 --port 8000
```

## 17. Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_data.py -v

# Run with coverage
pytest tests/ -v --tb=short
```

## 18. Running Evaluations

```bash
# Via Python
python -c "
from app.evaluation.evaluator import run_evaluation, save_evaluation_report
report = run_evaluation()
save_evaluation_report(report)
print(f'Pass rate: {report[\"summary\"][\"pass_rate\"]:.1%}')
"

# Via API
curl http://localhost:8000/api/v1/evaluation
```

## 19. Sample Task 1 — Ticket Triage

### Input

```json
{
  "subject": "Unable to connect DataBridge Pro to Connectors",
  "body": "We're experiencing an issue with DataBridge Pro. Our Connectors pipeline has been failing since yesterday. Error message: ERR_CONNECTION_TIMEOUT after 30s. This is impacting 47 users."
}
```

### Output

```json
{
  "product_area": "Connectors",
  "issue_category": "Bug",
  "urgency": "P2",
  "reasoning": "This ticket reports a connection timeout error affecting 47 users, indicating significant but not critical impact. The ERR_CONNECTION_TIMEOUT error is a known issue documented in the DataBridge Pro knowledge base.",
  "known_issue": true,
  "knowledge_base_matches": [
    {
      "document": "databridge-pro.md",
      "relevance": "Contains ERR_CONNECTION_TIMEOUT error documentation",
      "evidence": "ERR_CONNECTION_TIMEOUT — Source unreachable. Check network rules and firewall allowlist."
    }
  ],
  "recommended_responder_team": "Tier-2 Engineering",
  "draft_first_response": "Thank you for reporting this issue. We've identified this as a known connection timeout issue with the Connectors pipeline..."
}
```

## 20. Sample Task 2 — Account Health

### Input

```json
{
  "account_id": "ACC-3336"
}
```

### Output

```json
{
  "account_id": "ACC-3336",
  "company": "Omni Consumer Products",
  "executive_summary": "Omni Consumer Products is currently in 'At Risk' health with 'Inactive' usage trend. There have been 0 P1 incidents in the last 30 days. The account has 2 escalation notes indicating vendor evaluation and consecutive P1 tickets. Recommend discussing key pain points and renewal strategy.",
  "open_risks": [
    {
      "ticket_id": "ACCOUNT-LEVEL",
      "risk_type": "churn",
      "reason": "Escalation note indicates churn risk",
      "evidence_quote": "Decision maker considering competing vendor evaluation"
    }
  ],
  "recommended_talking_points": [
    "Discuss account health concerns - current status: At Risk",
    "Address declining usage - currently at 92% seat utilization",
    "Contract renewal discussion"
  ],
  "metrics": {
    "total_tickets_90d": 12,
    "open_tickets": 7,
    "p1_tickets_90d": 0,
    "health_status": "At Risk"
  }
}
```

## 21. Evaluation Results

Run the evaluation harness to generate results:

```bash
python -c "
from app.evaluation.evaluator import run_evaluation, save_evaluation_report
report = run_evaluation()
save_evaluation_report(report)
"
```

Results are saved to `evals/eval_report.json` and `evals/eval_report.md`.

## 22. Repository Structure

```
project/
├── app/
│   ├── api/routes.py          # FastAPI endpoints
│   ├── triage/
│   │   ├── service.py         # Triage orchestration
│   │   ├── classifier.py      # Rule-based urgency classification
│   │   └── schemas.py         # Pydantic models
│   ├── tam/
│   │   ├── service.py         # Account health service
│   │   ├── summarizer.py      # Risk detection logic
│   │   └── schemas.py         # Pydantic models
│   ├── retrieval/
│   │   ├── loader.py          # KB document loader
│   │   ├── retriever.py       # TF-IDF retriever
│   │   └── schemas.py         # Retrieval schemas
│   ├── evaluation/evaluator.py # Evaluation harness
│   ├── llm/client.py          # LLM client wrapper
│   ├── data/loaders.py        # Data loading utilities
│   └── config.py              # Configuration
├── ui/streamlit_app.py        # Streamlit UI
├── data/                      # Synthetic dataset
├── knowledge-base/            # KB markdown files
├── prompts/                   # Prompt templates
├── evals/                     # Evaluation test cases
├── tests/                     # Unit tests
├── .github/workflows/eval.yml # CI/CD
├── design_note.md             # Design document
├── requirements.txt           # Dependencies
├── .env.example               # Environment template
└── README.md                  # This file
```

## 23. Design Decisions

1. **TF-IDF over embeddings:** Deterministic, no external API dependency, sufficient for support ticket keyword matching
2. **Rule-based urgency + LLM reasoning:** Reduces LLM dependency for critical priority decisions
3. **Dual-layer classification:** Rules extract evidence, LLM provides reasoning — best of both worlds
4. **Separate prompts:** Version-controlled prompts enable A/B testing and audit trails

## 24. Limitations

- LLM availability required for full functionality (fallback mode provides basic analysis)
- TF-IDF may miss semantic similarity compared to embedding-based retrieval
- Deterministic processing cannot be mathematically guaranteed across different LLM providers
- No persistent storage — analysis is computed on-demand

## 25. Future Improvements

- Vector database (FAISS/Chroma) for semantic retrieval
- Persistent caching for repeated analyses
- Streaming responses for real-time feedback
- Multi-turn conversation for follow-up questions
- Integration with ticketing systems (Jira, Zendesk)
- A/B testing framework for prompt optimization
