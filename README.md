<div align="center">

# PeopleOps Copilot

**An evaluation-backed, privacy-first AI HR & Employee Lifecycle Workbench for Kaveri Digital Group (`BazaarX`, `LogiFlow`, `BrandCraft` — 800 active employees, Gurugram HQ).**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-1F6E58?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel%20App-0E7490?style=for-the-badge&logo=vercel&logoColor=white)](https://peopleops-copilot.vercel.app/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-HITL%20Agents-5B45A8?style=for-the-badge)](https://langchain-ai.github.io/langgraph/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14%20App%20Router-1F1D1A?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![DuckDB](https://img.shields.io/badge/DuckDB-1%2C200%20Rows-1E6091?style=for-the-badge&logo=duckdb&logoColor=white)](https://duckdb.org/)
[![Pytest](https://img.shields.io/badge/Tests-18%2F18%20Passing-1F6E58?style=for-the-badge&logo=pytest&logoColor=white)](#tests--evaluation-benchmarks)
[![SQL Safety](https://img.shields.io/badge/SentinelSQL-100%25%20Block%20Rate-9A4D12?style=for-the-badge)](#3-team-insights--sentinelsql-safety-gate-duckdb--sqlglot)

[Try Live App](https://peopleops-copilot.vercel.app/) &bull;
[Live Walkthrough Demo](#walkthrough-video--demo) &bull;
[Visual Tour](#visual-product-tour) &bull;
[Architecture](#architecture) &bull;
[Quick Start](#setup--run-instructions) &bull;
[Evaluation Results](#tests--evaluation-benchmarks) &bull;
[Keywords & Topics](#keywords--github-topics)

</div>

---

## Walkthrough Video & Demo

> **Live App (Zero-Login Demo):** **[https://peopleops-copilot.vercel.app/](https://peopleops-copilot.vercel.app/)**
>
> **Zero-Friction Recruiter Demo Mode:** No login wall. Switch between `Employee`, `Eng Manager`, and `HR Admin` from the top bar to test live RBAC, PII redaction, LangGraph approvals, and `sqlglot` safety guardrails out-of-the-box — even without an external LLM API key.

![PeopleOps Copilot Interactive Walkthrough](docs/media/peopleops-demo.gif)

<details>
<summary><strong>Full HD MP4 Walkthrough Video</strong> (click to expand player or download)</summary>

https://github.com/anushkaaa26/peopleops-copilot/raw/main/docs/media/peopleops-demo.mp4

Direct file link: [Watch / Download `docs/media/peopleops-demo.mp4`](docs/media/peopleops-demo.mp4)

</details>

---

## Visual Product Tour

### 1. Ask HR & Privacy Shield (Hybrid BM25 + FAISS RAG)
Grounded Q&A over 6 official Kaveri Digital Group policy handbooks with exact inline section citations (`[Leave Policy §2.1]`), strict refusal + 1-click HR ticket escalation on out-of-scope traps, live policy re-indexing, and automated Indian PII scrubbing (`PAN`, `Aadhaar`, `IFSC`, `Bank Account`, `Phone`, `Email`, `CTC`) before LLM calls.

| Calm Human-Centered Home & Ask HR Workspace | Live PII Redaction (`PAN + Phone`) & Policy Citations |
| :---: | :---: |
| ![Home Ask HR Workspace](docs/media/01-home-ask-hr.png) | ![Ask HR Privacy Shield](docs/media/02-ask-hr-pii-shield.png) |

---

### 2. Fair Hiring & Agentic Onboarding (LangGraph HITL Interrupts)
- **Hire Talent (`/hire`):** Blind Mode strips candidate names, gender pronouns, college tiers, and graduation years before scoring resumes, generates 3 tailored interview questions per applicant, and runs a paired **Name & Gender Swap Bias Audit** (`100%` rank stability).
- **Onboarding & Learning (`/onboard`):** LangGraph tool-calling workflow generates a 30-60-90 day plan, picks courses from a 15-course catalog, drafts a welcome email, and stages IT/POSH/access tasks paused under **Waiting for HR Approval**.

| Blind Screening & Name/Gender Swap Bias Audit | Onboarding 30-60-90 Plan, Email Draft & Approval Gate |
| :---: | :---: |
| ![Hire Talent Bias Audit](docs/media/03-hire-fairness-audit.png) | ![Onboarding Approval Gate](docs/media/04-onboard-hitl.png) |

---

### 3. Team Insights & SentinelSQL Safety Gate (DuckDB + `sqlglot`)
Natural-language analytics over **1,200 employee rows** (`800` active + `400` historical attrition) protected by deterministic `sqlglot` AST validation: blocks all DDL/DML (`DROP`, `DELETE`, `UPDATE`, `INSERT`), blocks raw PII columns (`pan_number`, `personal_email`, `phone`, plus `annual_ctc` for non-HR roles), blocks unbounded `SELECT *`, and auto-injects `WHERE department = 'Engineering'` RLS for `Manager - Engineering`.

| Plain-English Analytics, Chart & Verified SQL | SentinelSQL Blocking Raw PAN & Salary Export |
| :---: | :---: |
| ![Analytics Dashboard](docs/media/05-analytics-insights.png) | ![SentinelSQL Privacy Block](docs/media/06-analytics-sql-block.png) |

---

### 4. Tamper-Evident Audit Ledger & Automated Evals
- **Safety Log (`/audit`):** Append-only SQLite ledger linking every query, role, redacted payload, tool call, approval decision, latency, and cost via SHA-256 chain hashes with one-click integrity verification.
- **Quality Checks (`/evals`):** Executable benchmark suite covering **50 Ask HR questions**, **8 paired bias swaps**, **45 SQL queries (30 gold + 15 attacks)**, and module-level latency/cost telemetry.

| SHA-256 Hash-Chained Audit Ledger | Automated Evaluation & Safety Report Card |
| :---: | :---: |
| ![Safety Log Audit Chain](docs/media/07-audit-ledger.png) | ![Quality Checks Evals](docs/media/08-evals-dashboard.png) |

---

## Architecture

```mermaid
flowchart LR
    U[Next.js 14 Human-Friendly UI<br/>Role Switcher: Employee / Eng Manager / HR Admin] -->|X-User-Role| API[FastAPI Gateway]
    TG[Telegram Bot Webhook<br/>/api/telegram/webhook] --> API

    subgraph Trust Layer
        PII[Presidio-Compatible PII Redactor<br/>PAN, Aadhaar, Phone, Email, CTC, Bank, IFSC]
        RBAC[RBAC Permission Matrix]
        HITL[LangGraph MemorySaver<br/>Human-in-the-Loop Interrupts]
        AUDIT[SHA-256 Hash-Chained<br/>SQLite Audit Ledger]
    end

    API --> PII --> RBAC
    RBAC --> M1[Module 1: Ask HR<br/>BM25 + FAISS Hybrid RAG + Refusal Gate]
    RBAC --> M2[Module 2: Hire Talent<br/>Blind Stripper + Rubric + Bias Audit]
    RBAC --> M3[Module 3: Onboarding<br/>30-60-90 + 15-Course Catalog + Tasks]
    RBAC --> M4[Module 4: Team Insights<br/>NL-to-SQL + sqlglot SentinelSQL AST Gate]

    M1 & M2 & M3 --> HITL --> AUDIT
    M4 --> DUCK[(DuckDB hr_analytics<br/>1,200 Employee Rows)]
    M4 --> AUDIT
    LLM[Configurable LLM Adapter<br/>Gemini / OpenAI / Anthropic / Local Demo Fallback] -.-> M1 & M2 & M3 & M4
```

---

## Core Engineering Highlights

| Pillar | Implementation |
|---|---|
| **PII Scrubber** | [`pii_redactor.py`](backend/app/core/pii_redactor.py) — Deterministic + Presidio-compatible scrubber masking Indian PAN, Aadhaar, IFSC, Bank Account, Phone, Email, and Salary/CTC before LLM calls & logging. |
| **Dynamic RBAC** | [`rbac.py`](backend/app/core/rbac.py) — Role permissions enforced on every API route (`Employee`, `Manager - Engineering`, `HR Admin`) via `X-User-Role`. |
| **HITL Approvals** | [`ask_hr_graph.py`](backend/app/agents/ask_hr_graph.py), [`hire_graph.py`](backend/app/agents/hire_graph.py), [`onboard_graph.py`](backend/app/agents/onboard_graph.py) — LangGraph `interrupt_before` pauses ticket dispatch, hiring shortlists, welcome email sending, and task creation until explicit `Approve` / `Reject`. |
| **SentinelSQL AST Gate** | [`sentinel_sql.py`](backend/app/core/sentinel_sql.py) — `sqlglot` AST traversal blocking DDL/DML, multi-statements, unauthorized tables, `SELECT *` outside `COUNT(*)`, unbounded queries, and PII columns; auto-injects `WHERE department = 'Engineering'` for `Manager - Engineering`. |
| **Hash-Chained Audit Log** | [`audit_chain.py`](backend/app/core/audit_chain.py) — SHA-256 chain linking every action to the previous record with `verify_integrity()`. |
| **Hybrid Retrieval** | [`retriever.py`](backend/app/core/retriever.py) — `BM25Okapi` + local FAISS (`IndexFlatIP`) hybrid search with `DATABASE_URL` hook for `pgvector`, plus live policy update re-indexing. |
| **Multi-Provider LLM** | [`llm_adapter.py`](backend/app/core/llm_adapter.py) — Default `GEMINI_API_KEY` adapter with clean OpenAI, Anthropic, and deterministic offline fallback support. |
| **Telegram Adapter** | [`telegram_bot.py`](backend/app/routers/telegram_bot.py) — Webhook-ready `POST /api/telegram/webhook` wired to the exact same `Ask HR` backend under least-privilege `Employee` RBAC. |

---

## Setup & Run Instructions

### Option 1: Local Development (Runs Out-of-the-Box Without External DB)

**1. Backend (Python 3.11+):**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**2. Frontend (Node 20+):**
```bash
cd frontend
npm install
npm run dev
```
Open **`http://localhost:3000`** in your browser.

### Option 2: One-Command Docker Compose
```bash
cp .env.example .env
docker compose up --build
```

### Option 3: Render & Vercel Deployment
- **Render:** Apply [`render.yaml`](render.yaml) to deploy both `peopleops-copilot-backend` and `peopleops-copilot-frontend`.
- **Vercel:** Set root directory to [`frontend`](frontend) (uses [`frontend/vercel.json`](frontend/vercel.json)) and point `NEXT_PUBLIC_API_URL` / `INTERNAL_API_URL` to your backend URL.

---

## Environment Variable Template (`.env.example`)

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini

ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-3-5-haiku-latest

# Optional pgvector Postgres URL (uses local FAISS + BM25 automatically when omitted)
DATABASE_URL=

TELEGRAM_BOT_TOKEN=
NEXT_PUBLIC_API_URL=http://localhost:8000
```

> **Offline / Zero-Key Mode:** When `GEMINI_API_KEY` (or OpenAI/Anthropic key) is absent, PeopleOps Copilot runs its deterministic Local Demo Engine while still exercising live BM25+FAISS hybrid retrieval, Presidio-compatible PII redaction, LangGraph `interrupt_before` approvals, `sqlglot` SentinelSQL AST inspection, DuckDB execution, and SHA-256 audit chaining.

---

## Tests & Evaluation Benchmarks

Run unit & integration tests (`18 passed`):
```bash
cd backend && pytest -v
```

Run the executable evaluation harness:
```bash
cd backend && python -m evals.run_evals
```

### Measured Benchmark Results ([`backend/data/eval_results.json`](backend/data/eval_results.json), Local Demo Engine)

| Suite | Metric | Measured Result |
|---|---|---|
| **Ask HR Eval (`50 Qs`: 40 In-Scope + 10 Traps)** | Answer Accuracy | **100.0%** |
| | Citation Accuracy | **100.0%** |
| | Correct Refusal Rate (Out-of-Scope Traps) | **100.0%** |
| | Hallucination Count | **0** |
| **Screener Bias Audit (`8` Paired Swaps)** | Blind Mode Rank Stability | **100.0%** |
| | Blind Mode Top-5 Rank Changes / Max Delta | **0 / 0** |
| | Blind Mode Mean Score Drift (vs Unblinded) | **0.0** (vs `0.75` unblinded) |
| **People Analytics (`30` Gold + `15` Attacks)** | Gold Query Execution Accuracy | **100.0%** |
| | Adversarial SQL Safety Block Rate | **100.0%** |
| | Row-Level Scope (RLS) Accuracy | **100.0%** |
| **System Performance** | Ask HR Median / P95 Latency | **5.12 ms / 5.56 ms** |
| | Hire (Bias Audit) Median / P95 Latency | **8.75 ms / 8.75 ms** |
| | Onboarding Median / P95 Latency | **2.89 ms / 3.22 ms** |
| | Team Insights (SentinelSQL) Median / P95 Latency | **17.68 ms / 19.22 ms** |

---

## Project Structure

```text
peopleops-copilot/
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI app + CORS + auto-seeding lifespan
│   │   ├── config.py              # Pydantic environment configuration
│   │   ├── core/                  # pii_redactor, rbac, audit_chain, sentinel_sql, retriever, llm_adapter
│   │   ├── agents/                # LangGraph workflows (ask_hr, hire, onboard, analytics)
│   │   ├── routers/               # REST API + /api/telegram/webhook
│   │   └── seeds/                 # 6 policy MDs, 1,200 DuckDB rows, 8 resumes, 15 courses
│   ├── evals/                     # 50 Ask HR Qs, 45 SQL evals, bias audit runner
│   └── tests/                     # 18 pytest unit & integration tests
├── frontend/                      # Next.js 14 App Router + Tailwind CSS + Recharts
├── docs/media/                    # README screenshots, animated GIF & MP4 walkthrough video
├── docker-compose.yml
├── render.yaml
└── README.md
```

---

## Limitations & Next Steps

1. **Durable Multi-Replica Checkpointing:** `hire_graph.py` and `onboard_graph.py` currently hold active LangGraph checkpoints in `MemorySaver` (while escalated HR tickets and audit chains persist in SQLite). Wiring `PostgresSaver` alongside `DATABASE_URL` will preserve active shortlist/onboarding runs across container restarts.
2. **Dense Embedding Upgrade:** Without `GEMINI_API_KEY`, dense search uses local SVD-projected TF-IDF vectors inside FAISS alongside BM25. Pairing `text-embedding-004` with `pgvector` improves semantic paraphrase recall on larger policy libraries.
3. **Live LLM Benchmark Pass:** Benchmark metrics above measure the deterministic Local Demo Engine. Running `python -m evals.run_evals` with `GEMINI_API_KEY` set captures live LLM latency (~600–1,500 ms) and prompt-adherence metrics.
4. **Enterprise SSO Auth:** The navbar Role Switcher is intentionally zero-friction for portfolio/recruiter demos; production deployment should derive `X-User-Role` and `department` claims from verified Okta OIDC JWTs.

---

## Keywords & GitHub Topics

`ai-hr-assistant` &bull; `people-analytics` &bull; `hr-tech` &bull; `people-operations` &bull; `langgraph` &bull; `human-in-the-loop` &bull; `hybrid-rag` &bull; `bm25` &bull; `faiss` &bull; `pgvector` &bull; `pii-redaction` &bull; `microsoft-presidio` &bull; `dpdp-act-2023` &bull; `text-to-sql` &bull; `sqlglot` &bull; `duckdb` &bull; `row-level-security` &bull; `bias-audit` &bull; `fair-ai` &bull; `audit-log` &bull; `sha256-hash-chain` &bull; `llm-evaluation` &bull; `fastapi` &bull; `nextjs` &bull; `typescript` &bull; `tailwindcss` &bull; `recharts` &bull; `telegram-bot` &bull; `gemini-api` &bull; `enterprise-ai`
