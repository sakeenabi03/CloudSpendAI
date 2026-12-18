# ☁️ CloudSpend AI

> **An AI-powered full-stack web application that scans Azure Resource Groups, detects cost optimization opportunities, and delivers actionable fix commands — powered by Google Gemini.**

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Why CloudSpend AI?](#-why-cloudspend-ai)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [System Architecture](#-system-architecture)
- [Request Flow](#-request-flow)
- [Project Structure](#-project-structure)
- [Database Schema](#-database-schema)
- [API Reference](#-api-reference)
- [Environment Variables](#-environment-variables)
- [Local Development Setup](#-local-development-setup)
- [Viewing the Database in a Browser](#-viewing-the-database-in-a-browser)
- [Mock vs Live Azure Mode](#-mock-vs-live-azure-mode)
- [Screenshots](#-screenshots)
- [Demo Video](#-demo-video)
- [Known Issues & Fixes](#-known-issues--fixes)

---

## 🔎 Overview

CloudSpend AI automates cloud cost auditing. A user selects an Azure Resource Group, triggers an analysis, and the system:

1. **Scans** all resources in that group via the **Azure SDK for Python** (or mock data for local development).
2. Sends the resource inventory to **Google Gemini** for AI-powered cost analysis.
3. **Streams** real-time progress updates to the browser via **WebSockets**.
4. **Persists** the structured JSON report to **PostgreSQL** and presents it in a rich UI.

---

## 💡 Why CloudSpend AI?

Azure provides native tools like Azure Advisor and Azure Cost Management, but this LLM-based solution offers unique advantages:

1. **Context-Aware Reasoning** — Native tools rely on fixed thresholds. An LLM can analyze custom tags (e.g., `environment: backup-dr`) and naming conventions to understand *why* a resource exists, avoiding false positives.
2. **Auto-Remediation Generation** — Instead of just flagging waste, the AI generates the exact `az` CLI commands needed to fix or deallocate resources.
3. **Multi-Cloud Potential** — The architecture can be extended to AWS and GCP by swapping the scanner module, creating a single pane of glass for multi-cloud FinOps.
4. **Learning Showcase** — Demonstrates integrating official cloud SDKs, LLM reasoning, async full-stack web apps, and real-time WebSocket streams.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 **JWT Authentication** | Stateless Bearer token auth with bcrypt password hashing |
| ☁️ **Azure Resource Scanning** | Uses the official **Azure SDK for Python** (`azure-mgmt-resource`), with mock fallback |
| 🤖 **AI Cost Analysis** | Gemini identifies over-provisioned, unused, and misconfigured resources |
| 📡 **Real-time WebSocket Progress** | Step-by-step streaming of analysis stages to the browser |
| 📊 **Analysis History** | All past runs stored in PostgreSQL, browsable and clickable |
| 🛠️ **Actionable Fix Commands** | Each issue ships with a ready-to-run Azure CLI remediation command |
| 🐳 **Dockerised Database** | PostgreSQL 15 runs as a Docker container (`aicloudcost-pg`) |
| 🔁 **Retry & Error Handling** | Exponential backoff on Gemini 503/429, WebSocket error propagation |

---

## 🧰 Tech Stack

### Backend

| Layer | Technology |
|---|---|
| Framework | **FastAPI** (async, Python 3.12+) |
| ASGI Server | **Uvicorn** |
| Database Driver | **asyncpg** (async PostgreSQL driver) |
| ORM / Schema | Raw SQL with auto-migration via `asyncpg` on startup |
| Authentication | **PyJWT** + **bcrypt** |
| AI Client | **httpx** calling the Gemini REST API |
| AI Model | `gemini-4-hydrogen` via `generativelanguage.googleapis.com` |
| Azure Integration | **Azure SDK for Python** (`azure-identity`, `azure-mgmt-resource`) |
| Real-time | **WebSockets** (FastAPI native) |
| Config | **python-dotenv** |

### Frontend

| Layer | Technology |
|---|---|
| Framework | **React 19** with **TypeScript** |
| Build Tool | **Vite** |
| Routing | **React Router DOM v7** |
| HTTP Client | **Axios** |
| Styling | **Tailwind CSS v4** (via `@tailwindcss/vite` plugin) |
| Icons | **Lucide React** |
| Date Formatting | **date-fns** |

### Infrastructure

| Component | Technology |
|---|---|
| Database | **PostgreSQL 15** (Docker: `aicloudcost-pg`) |
| Container Runtime | **Docker** |

---

## 🏗 System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          CLIENT BROWSER                                  │
│                                                                          │
│  ┌──────────┐  ┌───────────┐  ┌───────────┐  ┌──────────────────────┐  │
│  │  Login / │  │ Dashboard │  │  History  │  │       Report         │  │
│  │  Signup  │  │  (Trigger │  │ (Past     │  │ (Issues + Fix Cmds)  │  │
│  │  Pages   │  │  Analysis)│  │  Analyses)│  │                      │  │
│  └────┬─────┘  └─────┬─────┘  └─────┬─────┘  └──────────────────────┘  │
│       │  React Router│              │                                    │
│       │  + Axios     │ WebSocket    │  Axios                             │
└───────┼──────────────┼─────────────┼────────────────────────────────────┘
        │              │             │
        │ HTTP/REST     │ ws://       │ HTTP/REST
        ▼              ▼             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    FASTAPI BACKEND  (port 8000)                          │
│                                                                          │
│  ┌─────────────────┐   ┌──────────────────┐   ┌──────────────────────┐ │
│  │  Auth Router    │   │  Analysis Router  │   │   History Router     │ │
│  │                 │   │                  │   │                      │ │
│  │ POST /signup    │   │ POST /analyze    │   │ GET /history         │ │
│  │ POST /login     │   │ GET  /resource-  │   │                      │ │
│  │                 │   │      groups      │   │                      │ │
│  │  [bcrypt +      │   │ WS  /ws/progress │   │                      │ │
│  │   PyJWT]        │   │     /{id}        │   │                      │ │
│  └────────┬────────┘   └────────┬─────────┘   └──────────┬───────────┘ │
│           │                     │                         │             │
│           │            ┌────────┴──────────┐              │             │
│           │            │  asyncio.Task      │              │             │
│           │            │  (background job) │              │             │
│           │            │                   │              │             │
│           │            │  1. azure_scanner │              │             │
│           │            │  2. ai_analyzer   │              │             │
│           │            │  3. db persist    │              │             │
│           │            │  4. ws broadcast  │              │             │
│           │            └────────┬──────────┘              │             │
│           │                     │                         │             │
└───────────┼─────────────────────┼─────────────────────────┼─────────────┘
            │                     │                         │
            ▼                     │                         │
┌───────────────────┐             │                         │
│   PostgreSQL 15   │◄────────────┘─────────────────────────┘
│  (Docker)         │
│                   │
│  ┌─────────────┐  │
│  │    users    │  │
│  │ ─────────── │  │
│  │ id (PK)     │  │
│  │ email       │  │
│  │ password_   │  │
│  │  hash       │  │
│  │ created_at  │  │
│  └─────────────┘  │
│                   │
│  ┌─────────────┐  │
│  │  analyses   │  │
│  │ ─────────── │  │
│  │ id (PK)     │  │
│  │ user_id(FK) │  │
│  │ resource_   │  │
│  │  group      │  │
│  │ resources_  │  │
│  │  scanned    │  │
│  │ issues_found│  │
│  │ estimated_  │  │
│  │  savings    │  │
│  │ analysis_   │  │
│  │  result(JSONB)│ │
│  │ status      │  │
│  │ created_at  │  │
│  └─────────────┘  │
└───────────────────┘
            ▲
            │
┌───────────┴───────────────────────────────────────────┐
│              EXTERNAL SERVICES                         │
│                                                        │
│  ┌──────────────────────┐  ┌────────────────────────┐ │
│  │   Azure SDK          │  │  Google Gemini API      │ │
│  │                      │  │  generativelanguage.    │ │
│  │  ResourceManagement  │  │  googleapis.com/v1beta/ │ │
│  │  Client              │  │  interactions           │ │
│  │                      │  │                         │ │
│  │  [Mock mode          │  │  Model:                 │ │
│  │   available]         │  │  gemini-4-hydrogen      │ │
│  └──────────────────────┘  └────────────────────────┘ │
└───────────────────────────────────────────────────────┘
```

---

## 🔄 Request Flow

### End-to-End Pipeline

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                          CLOUDSPEND AI — FULL FLOW                           │
└──────────────────────────────────────────────────────────────────────────────┘

  ┌──────────┐     ┌────────────────┐     ┌─────────────┐     ┌──────────────┐
  │ Browser  │     │ FastAPI        │     │ PostgreSQL  │     │ External     │
  │ (React)  │     │ (port 8000)    │     │ (Docker)    │     │ Services     │
  └────┬─────┘     └───────┬────────┘     └──────┬──────┘     └──────┬───────┘
       │                   │                     │                   │
       │ 1. POST /api/auth/signup                │                   │
       │──────────────────►│                     │                   │
       │                   │ bcrypt hash + INSERT│                   │
       │                   │────────────────────►│                   │
       │                   │◄──── user id ───────│                   │
       │◄── JWT token ─────│                     │                   │
       │  (stored in localStorage)               │                   │
       │                   │                     │                   │
       │ 2. GET /api/resource-groups             │                   │
       │──────────────────►│                     │                   │
       │                   │── USE_MOCK_AZURE_CLI?                   │
       │                   │   ├─ "true"  → MOCK_RESOURCE_GROUPS      │
       │                   │   └─ "false" → Azure SDK (az login) ────┼──► Azure
       │◄── ["dev-rg", ...]│                     │                   │
       │                   │                     │                   │
       │ 3. POST /api/analyze { resource_group } │                   │
       │──────────────────►│                     │                   │
       │                   │ analysis_id = uuid4()                   │
       │                   │ asyncio.create_task(process_analysis)   │
       │◄── { analysis_id }│                     │                   │
       │                   │                     │                   │
       │ 4. WS /ws/progress/{analysis_id}        │                   │
       │══════════════════►│  (handshake, stored in ws_connections)  │
       │                   │                     │                   │
       │       ┌───────────┴─────────────────────┴───────────────────┐│
       │       │  process_analysis() background task                ││
       │       │                                                    ││
       │       │  a. await asyncio.sleep(1)  ← let WS connect       ││
       │       │  b. ws.send("Fetching resource groups...")         ││
       │       │  c. ws.send("Scanning resources in <rg>...")       ││
       │       │  d. scan_resources(rg)                             ││
       │       │       mock → MOCK_RESOURCES                        ││
       │       │       live → ResourceManagementClient ─────────────┼┼─► Azure
       │       │  e. ws.send("Analyzing costs with AI...")          ││
       │       │  f. analyze_resources(resources, rg)               ││
       │       │       httpx POST Gemini /interactions ─────────────┼┼─► Gemini
       │       │       (retry on 503/429/5xx w/ exponential backoff)││
       │       │  g. ws.send("Storing results...")                  ││
       │       │  h. INSERT INTO analyses (...) ────────────────────┼┼─► PostgreSQL
       │       │  i. ws.send("Analysis complete")                   ││
       │       └────────────────────────────────────────────────────┘│
       │                   │                     │                   │
       │◄══ progress frames ══│                  │                   │
       │  navigate('/history') after 1.5s        │                   │
       │                   │                     │                   │
       │ 5. GET /api/history                     │                   │
       │──────────────────►│ SELECT ... WHERE user_id=$1             │
       │                   │────────────────────►│                   │
       │◄── [analysis rows]│◄────────────────────│                   │
       │                   │                     │                   │
       │ 6. Click a row → navigate('/report', { state: { report } }) │
       │     (no network call — data passed via React Router state)  │
       │                   │                     │                   │
       │  Report renders summary, estimated_savings, issues[]       │
       │  with severity badges and fix_command CLI snippets          │
```

---

### Authentication Flow

```
┌──────────┐          ┌──────────────┐         ┌─────────────┐
│ Browser  │          │  FastAPI     │         │  PostgreSQL │
└────┬─────┘          └──────┬───────┘         └──────┬──────┘
     │                       │                        │
     │ POST /api/auth/signup │                        │
     │ { email, password }   │                        │
     │──────────────────────►│                        │
     │                       │ SELECT id FROM users   │
     │                       │ WHERE email = $1       │
     │                       │───────────────────────►│
     │                       │◄── [] (no existing)────│
     │                       │ bcrypt.hashpw(password)│
     │                       │ INSERT INTO users      │
     │                       │ RETURNING id           │
     │                       │───────────────────────►│
     │                       │◄── { id: 1 } ──────────│
     │                       │ jwt.encode({ sub: "1", │
     │                       │   exp: +24h })         │
     │◄── { access_token,    │                        │
     │      token_type }─────│                        │
     │ localStorage.setItem  │                        │
     │ ('token', ...)        │                        │
     │ navigate('/')         │                        │
     │                       │                        │
     │ (Subsequent requests) │                        │
     │ Authorization:        │                        │
     │ Bearer <JWT>          │                        │
     │──────────────────────►│ jwt.decode(token)      │
     │                       │ → user_id: "1"         │
```

---

### Analysis Flow (HTTP + WebSocket)

```
┌──────────┐     ┌──────────────┐    ┌─────────────┐   ┌──────────────┐  ┌──────────────┐
│ Browser  │     │  FastAPI     │    │  PostgreSQL  │   │  Azure SDK   │  │  Gemini API  │
│(Dashboard│     │  Backend     │    │             │   │  (or mock)   │  │  (LLM)       │
└────┬─────┘     └──────┬───────┘    └──────┬──────┘   └──────┬───────┘  └──────┬───────┘
     │                  │                   │                  │                 │
     │ GET /api/resource-groups             │                  │                 │
     │─────────────────►│                  │                  │                 │
     │                  │ list_resource_groups()              │                 │
     │                  │─────────────────────────────────────►│                │
     │◄── ["dev-rg", ...]                  │                  │                 │
     │                  │                  │                  │                 │
     │ POST /api/analyze│                  │                  │                 │
     │ { resource_group: "dev-rg" }        │                  │                 │
     │─────────────────►│                  │                  │                 │
     │                  │ analysis_id = uuid4()               │                 │
     │                  │ asyncio.create_task(process_analysis())               │
     │◄── { analysis_id }                  │                  │                 │
     │                  │                  │                  │                 │
     │ WS CONNECT       │                  │                  │                 │
     │ ws://localhost:8000/ws/progress/{analysis_id}          │                 │
     │═════════════════►│                  │                  │                 │
     │◄═════════════════│  [handshake]     │                  │                 │
     │                  │                  │                  │                 │
     │     ── asyncio.Task begins ──       │                  │                 │
     │                  │ sleep(1)  [allow WS to connect]     │                 │
     │◄═ "Fetching resource groups..." ═══│                  │                 │
     │◄═ "Scanning resources in dev-rg..."│                  │                 │
     │                  │ scan_resources("dev-rg")             │                 │
     │                  │─────────────────────────────────────►│                │
     │                  │◄── [{ type, name, location, sku, tags }, ...] ────────│
     │◄═ "Analyzing costs with AI..."      │                  │                 │
     │                  │ analyze_resources(resources, rg)     │                 │
     │                  │ httpx POST /v1beta/interactions      │                 │
     │                  │ x-goog-api-key: <GEMINI_API_KEY>     │                 │
     │                  │──────────────────────────────────────────────────────►│
     │                  │◄── { summary, estimated_savings, issues_count, issues }│
     │                  │    [JSON parsed; retry on 503/429/5xx]                │
     │◄═ "Storing results..."              │                  │                 │
     │                  │ INSERT INTO analyses (user_id, rg, ...)               │
     │                  │─────────────────►│                  │                 │
     │                  │◄── OK            │                  │                 │
     │◄═ "Analysis complete" ══════════════│                  │                 │
     │ [ws.close()]     │                  │                  │                 │
     │ [navigate('/history') after 1.5s]   │                  │                 │
```

---

### History & Report Flow

```
┌──────────┐          ┌──────────────┐         ┌─────────────┐
│ Browser  │          │  FastAPI     │         │  PostgreSQL │
│(History) │          │  Backend     │         │             │
└────┬─────┘          └──────┬───────┘         └──────┬──────┘
     │                       │                        │
     │ GET /api/history      │                        │
     │ Authorization: Bearer <JWT>                    │
     │──────────────────────►│                        │
     │                       │ SELECT id,             │
     │                       │  resource_group,       │
     │                       │  resources_scanned,    │
     │                       │  issues_found,         │
     │                       │  estimated_savings,    │
     │                       │  created_at,           │
     │                       │  analysis_result       │
     │                       │ FROM analyses          │
     │                       │ WHERE user_id = $1     │
     │                       │ ORDER BY created_at DESC│
     │                       │───────────────────────►│
     │                       │◄── [rows]──────────────│
     │◄── [{ id, resource_group, resources_scanned,   │
     │       issues_found, estimated_savings,          │
     │       created_at, analysis_result }]────────────│
     │                       │                        │
     │ [User clicks a row]   │                        │
     │ navigate('/report', { state: { report: item } })│
     │ [NO network call — data passed via Router state]│
     │                       │                        │
     │ Report page renders:  │                        │
     │  - summary            │                        │
     │  - estimated_savings  │                        │
     │  - issues[] with      │                        │
     │    severity badges &  │                        │
     │    fix_command CLI    │                        │
```

---

### Live Azure Branch (`USE_MOCK_AZURE_CLI="false"`)

```
┌────────────────────────────────────────────────────────────────────┐
│  azure_scanner.py                                                  │
│                                                                    │
│  _use_mock()  ──► reads USE_MOCK_AZURE_CLI from .env               │
│                                                                    │
│  if _use_mock():                                                   │
│      return MOCK_RESOURCE_GROUPS / MOCK_RESOURCES                  │
│      (no Azure credential, no AZURE_SUBSCRIPTION_ID read)          │
│                                                                    │
│  else:                                                             │
│      _get_client()                                                 │
│        ├─ AzureCliCredential()        ← requires `az login`        │
│        └─ ResourceManagementClient(credential, AZURE_SUBSCRIPTION_ID)│
│                                                                    │
│      await asyncio.to_thread(_list_rgs_sync)                       │
│      await asyncio.to_thread(_scan_resources_sync, rg)             │
│                                                                    │
│  → Live mode scans your real subscription;                         │
│    mock mode never touches Azure or the subscription ID.           │
└────────────────────────────────────────────────────────────────────┘
```

> **Note**: In live mode the dollar figures are still Gemini estimates, not Azure billing data. No pricing API is called — the LLM infers from resource types/SKUs and your tags.

---

## 📁 Project Structure

```
CloudSpendAI/
│
├── backend/
│   ├── main.py                 # FastAPI app, all routes, WebSocket manager, startup/shutdown
│   ├── ai_analyzer.py          # Gemini REST client, prompt engineering, JSON parsing, retries
│   ├── azure_scanner.py        # Azure SDK wrapper + mock data for local dev
│   ├── db.py                   # asyncpg connection pool, init_db() creates tables on startup
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # Environment variables (not committed)
│   └── .env.example            # Template for .env
│
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json           # Root pointer file (references tsconfig.app.json)
│   ├── tsconfig.app.json       # App TS config — must include "jsx": "react-jsx"
│   ├── vite.config.ts          # Vite + React + Tailwind CSS v4 plugin setup
│   └── src/
│       ├── main.tsx            # React DOM render entry point
│       ├── App.tsx             # Root router, ProtectedRoute guard
│       ├── index.css           # @import "tailwindcss";
│       ├── components/
│       │   ├── Navbar.tsx      # Top nav with Dashboard/History links, Logout
│       │   └── ProgressTracker.tsx  # Real-time WebSocket message list
│       └── pages/
│           ├── Login.tsx       # POST /api/auth/login
│           ├── Signup.tsx      # POST /api/auth/signup
│           ├── Dashboard.tsx   # Fetches RGs, triggers analysis, opens WebSocket
│           ├── History.tsx     # GET /api/history
│           └── Report.tsx      # Renders analysis_result JSONB, severity badges, fix commands
│
└── infra/
    ├── provision.sh            # Optional: provision test Azure resources (VM, Storage, IP)
    ├── teardown.sh             # Cleanup script to delete provisioned test resources
    └── README.md               # Infrastructure deployment instructions
```

---

## 🗄 Database Schema

### `users`

| Column | Type | Constraints |
|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` |
| `email` | `VARCHAR(255)` | `UNIQUE NOT NULL` |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` (bcrypt) |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` |

### `analyses`

| Column | Type | Constraints |
|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` |
| `user_id` | `INTEGER` | `REFERENCES users(id)` |
| `resource_group` | `VARCHAR(255)` | `NOT NULL` |
| `resources_scanned` | `INTEGER` | |
| `issues_found` | `INTEGER` | |
| `estimated_savings` | `VARCHAR(255)` | e.g. `"$1,250/month"` |
| `analysis_result` | `JSONB` | Full LLM structured output |
| `status` | `VARCHAR(50)` | `DEFAULT 'pending'` → `'completed'` |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` |

> Tables are auto-created by `init_db()` on every backend startup using `CREATE TABLE IF NOT EXISTS`.

---

## 🔌 API Reference

### Auth

| Method | Endpoint | Auth | Body | Response |
|---|---|---|---|---|
| `POST` | `/api/auth/signup` | None | `{ email, password }` | `{ access_token, token_type }` |
| `POST` | `/api/auth/login` | None | `{ email, password }` | `{ access_token, token_type }` |

### Resources

| Method | Endpoint | Auth | Response |
|---|---|---|---|
| `GET` | `/api/resource-groups` | Bearer JWT | `["rg-name-1", "rg-name-2"]` |

### Analysis

| Method | Endpoint | Auth | Body | Response |
|---|---|---|---|---|
| `POST` | `/api/analyze` | Bearer JWT | `{ resource_group: string }` | `{ analysis_id: uuid, status: "started" }` |
| `GET` | `/api/history` | Bearer JWT | — | `[AnalysisRecord]` |

### WebSocket

| Protocol | Endpoint | Messages |
|---|---|---|
| `WS` | `/ws/progress/{analysis_id}` | Text frames: progress strings, `"Analysis complete"`, or `"Error: ..."` |

### AI Response Schema (stored in `analysis_result` JSONB)

```json
{
  "summary": "string",
  "estimated_savings": "$1,250/month",
  "issues_count": 3,
  "issues": [
    {
      "resource_name": "string",
      "issue_type": "over-provisioned | unused | misconfigured",
      "severity": "high | medium | low",
      "explanation": "string",
      "fix_command": "az vm deallocate --name ... --resource-group ..."
    }
  ]
}
```

---

## ⚙️ Environment Variables

Create `backend/.env` from `backend/.env.example`:

```env
# PostgreSQL connection string
DATABASE_URL="postgresql://jules:jules@127.0.0.1:5432/aicloudcost"

# JWT signing secret — change in production!
JWT_SECRET="supersecretjwtkeythatshouldbechanged"

# Google Gemini API key — get from https://aistudio.google.com/apikey
GEMINI_API_KEY="your-gemini-api-key-here"

# Set to "true" to use mock Azure data (no az CLI needed)
USE_MOCK_AZURE_CLI="true"

# Live mode only — ignored when USE_MOCK_AZURE_CLI="true"
# AZURE_SUBSCRIPTION_ID="00000000-0000-0000-0000-000000000000"
```

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | ✅ | asyncpg-compatible PostgreSQL DSN |
| `JWT_SECRET` | ✅ | Secret for signing/verifying JWTs |
| `GEMINI_API_KEY` | ✅ | API key from Google AI Studio |
| `USE_MOCK_AZURE_CLI` | Optional | `"true"` skips real Azure, uses hardcoded mock resources |
| `AZURE_SUBSCRIPTION_ID` | Live mode only | Azure subscription GUID; ignored in mock mode |

---

## 🚀 Local Development Setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker Desktop
- (Optional, live mode only) Azure CLI authenticated with `az login`

### 1. Start PostgreSQL via Docker

```bash
docker run -d \
  --name aicloudcost-pg \
  -e POSTGRES_USER=jules \
  -e POSTGRES_PASSWORD=jules \
  -e POSTGRES_DB=aicloudcost \
  -p 5432:5432 \
  postgres:15
```

### 2. Backend

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your GEMINI_API_KEY

# Start the server (tables are created automatically on startup)
uvicorn main:app --reload --port 8000
```

Backend: `http://localhost:8000` · Interactive docs: `http://localhost:8000/docs`

### 3. Frontend

```bash
cd frontend

npm install
npm run dev
```

Frontend: `http://localhost:5173`

---
## 🗃 Viewing the Database in a Browser

You can inspect the PostgreSQL data through a web UI using **Adminer** (a single lightweight container).

### 1. Start Adminer

```bash
docker run -d \
  --name aicloudcost-adminer \
  --link aicloudcost-pg:db \
  -p 8080:8080 \
  adminer
```

### 2. Open it

Go to **http://localhost:8080** and log in:

| Field | Value |
|---|---|
| System | PostgreSQL |
| Server | `db` |
| Username | `<username>` |
| Password | `<password>` |
| Database | `<database_name>` |

### 3. What you'll see

The top breadcrumb reads `PostgreSQL » db » aicloudcost » Schema: public`, confirming you are connected to the right database and schema.

![Adminer overview](docs/screenshots/adminer-overview.png)

| Area | What it shows |
|---|---|
| **Left sidebar** | `DB: aicloudcost`, `Schema: public`, plus shortcuts: `SQL command`, `Import`, `Export`, `Create table`, and `select analyses` / `select users` |
| **Tables and views (2)** | Your two app tables: **`analyses`** (every cost-analysis run + full AI JSON report) and **`users`** (registered accounts with bcrypt password hashes) |
| **Rows column** | Click a table name to see its actual rows (`?` just means not pre-counted) |
| **Sequences** | `analyses_id_seq` and `users_id_seq` — the auto-increment counters behind each table's `SERIAL` primary key |
| **Search data in tables** | Quick `LIKE` filter across both tables |
| **Selected / Truncate / Drop** | Bulk actions — avoid `Truncate`/`Drop` unless you intend to wipe data |

### 4. Common tasks

**Browse analyses** — click `analyses` in the table list (or `select analyses` in the sidebar). You'll see one row per run: `resource_group`, `resources_scanned`, `issues_found`, `estimated_savings`, `analysis_result` (JSONB), `status`, `created_at`.

**Browse users** — click `users` (or `select users`). Passwords are stored as bcrypt hashes, never plain text.

**Run custom SQL** — click **SQL command** in the sidebar, paste e.g.:

```sql
SELECT id, resource_group, issues_found, estimated_savings, created_at
FROM analyses
ORDER BY created_at DESC;
```

then click **Execute**.

**Export data** — click **Export**, choose SQL / CSV / JSON, and download.

### 5. Database Screenshots

**Overview** — the `aicloudcost` database with both tables (`users` and `analyses`) in the `public` schema:

![Adminer overview](docs/screenshots/adminer-overview.png)

**SQL command** — running custom queries directly from the browser:

![Adminer SQL command](docs/screenshots/adminer-sql-command.png)

**Analyses table** — every cost-analysis run with the overall resources scanned, issues found, estimated savings, and the full AI JSON report:

![Adminer analyses table](docs/screenshots/adminer-analyses-table.png)

**Users table** — registered accounts; passwords are stored as bcrypt hashes, never plain text:

![Adminer users table](docs/screenshots/adminer-users-table.png)

### 6. Stop / remove Adminer

```bash
docker stop aicloudcost-adminer && docker rm aicloudcost-adminer
```

> **Note**: The `--link aicloudcost-pg:db` flag lets Adminer reach your PostgreSQL container by the hostname `db`. If you prefer not to use `--link`, use `host.docker.internal` as the Server in the login form (on Linux, add `--add-host=host.docker.internal:host-gateway` to the `docker run` command).
---

## 🔄 Mock vs Live Azure Mode

| Mode | `USE_MOCK_AZURE_CLI` | Requirements |
|---|---|---|
| **Mock** (default) | `"true"` | No Azure account needed. Returns hardcoded 3 resources: a `Standard_D8s_v3` VM, `Premium_P4` SQL DB, and an unused Public IP. |
| **Live** | `"false"` | Requires `az login` + `AZURE_SUBSCRIPTION_ID` + sufficient subscription permissions. Uses the official **Azure SDK** to fetch real resources. |

The mock resources are intentionally "expensive-looking" to give the LLM meaningful material for generating cost-saving recommendations.

### To switch to live Azure

**1. Install Azure CLI and authenticate:**

```bash
az login
az account show --query id -o tsv   # copy this subscription ID
```

**2. Edit `backend/.env`:**

```env
USE_MOCK_AZURE_CLI="false"
AZURE_SUBSCRIPTION_ID="<paste-your-subscription-id>"
```

**3. Restart the backend:**

```bash
uvicorn main:app --reload --port 8000
```

Now the Dashboard's resource group dropdown lists **your real resource groups**, and analysis scans **your real resources**. Gemini generates `az` fix commands with your real resource names.

> **Permissions**: Reader role on the subscription (or on the target resource groups) is sufficient — the scanner only calls `resource_groups.list()` and `resources.list_by_resource_group()`, both read-only.
>
> **Note**: In live mode, the dollar amounts are still LLM estimates, not Azure billing data. No pricing API is called. The fix commands are AI suggestions and should be reviewed before running.

---

## 🖼 Screenshots

### Signup

![Signup](docs/screenshots/signup.png)

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

### History

![History](docs/screenshots/history.png)

### Report

![Report](docs/screenshots/report.png)

---

## 🎬 Demo Video

Watch the full walkthrough:

[![CloudSpend AI Demo](docs/screenshots/video-thumbnail.png)](docs/demo.webm)

---

## 🛠 Known Issues & Fixes

### Gemini `ReadTimeout`

**Cause**: Non-streaming Gemini calls wait for the full response before returning; slow generations hit the `httpx` read timeout.

**Fix**: Use `httpx.Timeout(connect=10, read=180, write=30, pool=10)` and disable connection reuse:

```python
limits=httpx.Limits(max_keepalive_connections=0)
```

### Gemini `503 Service Unavailable`

**Cause**: Google's servers are temporarily overloaded; free-tier traffic is deprioritized.

**Fix**: Exponential backoff with jitter, retrying only on `503`/`429`/`5xx`:

```python
delay = base_delay * (2 ** attempt) + random.uniform(0, 1)
await asyncio.sleep(delay)
```

### WebSocket progress never appears

**Cause**: The frontend connects to the WebSocket *after* the POST response, but the background task starts immediately.

**Mitigation**: `asyncio.sleep(1)` at the start of `process_analysis()` gives the client time to establish the WebSocket connection.

### All `.tsx` files show red in the editor

**Cause**: Missing `@types/react` / `@types/react-dom`, or `tsconfig.app.json` missing `"jsx": "react-jsx"`, or no root `tsconfig.json`.

**Fix**:

```bash
npm install -D @types/react @types/react-dom
```

Ensure `tsconfig.app.json` contains `"jsx": "react-jsx"`, and create a root `tsconfig.json`:

```json
{
  "files": [],
  "references": [{ "path": "./tsconfig.app.json" }]
}
```
