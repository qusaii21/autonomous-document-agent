# Autonomous AI Agent — Document Generation

An autonomous agent that takes a natural language request, plans its own
execution, executes each step, reflects on its own work, and produces a
polished Microsoft Word (`.docx`) document — with a Linear/Notion-style
frontend to drive and watch it work.

Backend: **Python, FastAPI, Groq (Llama 3.3 70B), python-docx**. Frontend:
**React, Vite, TypeScript, TailwindCSS, shadcn/ui-style components, Framer
Motion, Axios**. No LangChain, no CrewAI, no LangGraph, no OpenAI — the
agent loop (plan → execute → reflect → remember) is hand-rolled.

---

## 1. Overview

A user sends a request like *"Prepare a business proposal for expanding
our company internationally."* The agent:

1. Classifies the document type and decides what's missing — **one LLM
   call**, which also produces the assumptions and the task list.
2. Executes the plan: structural tasks ("Understand request", "Identify
   assumptions") are resolved for free since planning already covered
   them; all content-drafting tasks are satisfied by **one batched LLM
   call**; validation is rule-based.
3. Reflects **once**, near the end, reviewing the whole run — can insert
   one additional task (with its content already drafted in the same
   call) if it finds a genuine gap.
4. Renders everything into a formatted `.docx`, including an appendix of
   the plan itself.
5. Stores the run in a JSON memory file and returns the full plan,
   execution history, reflections, assumptions, metrics, and a download
   link — which the frontend renders as an animated workflow.

**Total Groq calls per request: 3** (down from 15–20 in the original
per-task design). See §9 and §10 for how and why.

---

## 2. Architecture Diagram

```
 ┌────────────┐        ┌─────────────────────┐        ┌─────────────────┐
 │  Frontend  │──HTTP─▶│      FastAPI        │──────▶ │      Agent       │
 │ React/Vite │◀───────│  /agent /history     │        │ (orchestrator)   │
 └────────────┘        │  /health /files      │        └────────┬─────────┘
                        └─────────────────────┘                 │
                ┌──────────────────┬────────────────────┬───────┴────────┐
                ▼                  ▼                    ▼                ▼
        ┌──────────────┐  ┌────────────────┐   ┌────────────────┐ ┌───────────┐
        │   Planner    │  │    Executor     │   │   Reflection    │ │  Memory   │
        │ 1 LLM call:  │  │ 1 LLM call:     │   │ 1 LLM call:     │ │ JSON file │
        │ plan + doc   │  │ draft ALL       │   │ review whole    │ │ history   │
        │ type +       │  │ sections at     │   │ run, optionally │ └───────────┘
        │ assumptions  │  │ once; validate  │   │ insert 1 task   │
        └──────────────┘  │ = rule-based    │   │ (with content)  │
                           └────────┬────────┘   └─────────────────┘
                                    ▼
                          ┌───────────────────┐
                          │ Document Tool      │
                          │ (.docx + plan      │
                          │  appendix, no LLM) │
                          └───────────────────┘
```

Executor and Reflection never call Groq directly — they go through
`tools/llm.py`, the single point of contact with the LLM provider, and
share one `LLMClient` instance per request so its `call_count` is the
ground truth for the `llm_call_count` metric.

---

## 3. Folder Structure

```
project/
├── README.md
├── requirements.txt
├── .env.example
├── app/
│   ├── main.py                # FastAPI app, CORS, static file mount for documents
│   ├── config.py               # Settings loaded from environment
│   ├── schemas.py               # Pydantic request/response models
│   ├── logger.py                # Central logging setup
│   ├── models.py                # Enums + dataclasses (Task, ReflectionNote, ...)
│   ├── api/
│   │   └── routes.py             # POST /agent, GET /history, GET /health
│   ├── agent/
│   │   ├── planner.py             # ONE LLM call: plan + doc type + assumptions
│   │   ├── executor.py            # ONE LLM call: batched content drafting; rest rule-based
│   │   ├── reflection.py          # ONE LLM call: end-of-run self-check + optional insert
│   │   ├── memory.py              # Persists execution history to JSON
│   │   └── agent.py               # Orchestrates the four modules + metrics + artifacts
│   ├── tools/
│   │   ├── llm.py                  # Groq API wrapper (generate / generate_json / retry / call_count)
│   │   ├── doc_generator.py        # Builds the .docx, including the plan appendix
│   │   ├── mock_data.py            # Placeholder data used only if Groq is unreachable
│   │   └── datetime_tool.py        # Timestamp / filename helpers
│   └── utils/
│       └── helpers.py               # JSON-safe serialization helpers
├── outputs/
│   ├── documents/                   # Generated .docx files (served at /files/documents/*)
│   ├── logs/                        # Rotating log files
│   ├── memory/history.json          # Execution history
│   ├── execution_plan.json          # Written each run (Part 4 demo artifact)
│   ├── execution_history.json       # Written each run
│   └── reflection.json              # Written each run, includes metrics
└── frontend/
    ├── package.json
    ├── vite.config.ts               # Dev proxy to the backend (no CORS headaches locally)
    ├── tailwind.config.js
    ├── .env.example
    └── src/
        ├── components/               # TopNav, RequestPanel, WorkflowAnimation, ExecutionTimeline,
        │   ├── ui/                   # ReflectionPanel, DocumentCard, HistorySidebar, RecentRequests
        │   └── ...                   # + button/card/badge/textarea primitives
        ├── pages/Dashboard.tsx        # Composes the whole screen
        ├── hooks/                     # useAgent, useHistory, useHealth, useTheme
        ├── services/api.ts            # Axios client
        ├── types/agent.ts             # TS types mirroring the Pydantic schemas
        └── App.tsx
```

---

## 4. Installation

### Backend

```bash
cd project
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and paste your GROQ_API_KEY (free at https://console.groq.com/keys)
```

### Frontend

```bash
cd project/frontend
npm install
cp .env.example .env   # only needed if not using the Vite dev proxy
```

## 5. Environment Variables

**Backend (`project/.env`)**

| Variable | Description | Default |
|---|---|---|
| `GROQ_API_KEY` | Your Groq API key (required) | — |
| `GROQ_MODEL` | Model name | `llama-3.3-70b-versatile` |
| `LLM_TEMPERATURE` | Sampling temperature | `0.4` |
| `LLM_MAX_TOKENS` | Max tokens per completion | `2048` |
| `LLM_MAX_RETRIES` | Retries on LLM call failure | `1` |

**Frontend (`project/frontend/.env`)**

| Variable | Description | Default |
|---|---|---|
| `VITE_API_BASE_URL` | Backend origin, only needed outside the Vite dev proxy | `""` (same-origin/proxy) |

## 6. How to Run

**Backend:**
```bash
uvicorn app.main:app --reload
```
Swagger UI: `http://127.0.0.1:8000/docs`

**Frontend** (in a second terminal):
```bash
cd frontend
npm run dev
```
Open `http://127.0.0.1:5173`. The dev server proxies `/agent`, `/history`,
`/health`, and `/files/*` to `http://127.0.0.1:8000`, so no CORS
configuration is needed locally (the backend also sets permissive CORS
headers for a non-proxied setup).

## 7. API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/agent` | Run the full autonomous pipeline on a request |
| `GET` | `/history` | Return all past executions from memory |
| `GET` | `/health` | Liveness check + model info |
| `GET` | `/files/documents/{filename}` | Download/open a generated .docx |
| `GET` | `/` | Basic info + links to docs |

---

## 8. Design Decisions

- **No agent framework.** The plan → execute → reflect → remember loop is
  plain Python across four small files. A framework adds indirection
  without adding capability at this scope, and the assignment rewards
  building the loop by hand.
- **Reflection as the mandatory engineering improvement**, made cheap. It
  runs once, at the end, over the whole execution — still genuinely
  autonomous (it can grow its own plan), but it no longer costs one call
  per task.
- **Batched content drafting.** Rather than one call per section, a single
  call drafts title, executive summary, objectives, every section, an
  optional table, recommendations, and the conclusion together, each
  tagged so the Document Tool knows where it belongs.
- **Rule-based where an LLM adds no value.** Validation checks structural
  completeness (title present, sections non-empty) — a deterministic
  check, not something worth spending a model call on.
- **Structural tasks are recognized, not re-run.** "Understand request"
  and "Identify assumptions" are already fully satisfied by the Planner's
  single call; the Executor marks them complete without touching the LLM
  again, rather than pretending to redo work that's already done.
- **One shared `LLMClient` per request.** Its `call_count` is the ground
  truth behind the `llm_call_count` metric shown in the UI — no separate
  counting logic to keep in sync.
- **Frontend proxies instead of fighting CORS.** `vite.config.ts` proxies
  API paths to the backend during development; the backend also sets
  permissive CORS headers so a separately-hosted frontend still works.
- **JSON file memory**, not a database — trivial to inspect live during a
  demo, sufficient for the scope of this assignment.

## 9. Reflection Improvement — What & Why

After the whole plan has executed, `reflection.py` sends one summary of
every completed task and the drafted content back to the LLM and asks:
was each task done correctly, is anything missing, should one task be
inserted to close a real gap, are assumptions sufficient. If it decides to
insert a task (e.g. "add a risk mitigation section"), it returns that
task's title **and drafted content in the same response**, so no second
round-trip is needed. This is what turns a plan → execute pipeline into
something that reasons about its own output rather than a deterministic
script that happens to call an LLM for the words.

## 10. Call-Budget Optimization

The original design made one LLM call per content-drafting task plus one
reflection call per task — a 6-task plan cost 10+ calls and routinely hit
HTTP 429. The current design:

| Step | Calls | Notes |
|---|---|---|
| Planning (+ assumptions) | 1 | Produces plan, doc type, and assumptions together |
| Content drafting | 1 | One call drafts every section at once |
| Validation | 0 | Rule-based |
| Reflection | 1 | One end-of-run self-check, can insert 1 task with content included |
| **Total** | **3** | Down from ~15–20 |

The architecture (Planner → Executor → Reflection → Memory) is unchanged;
only how much each module asks of the LLM changed.

## 11. Tradeoffs

**Autonomous Planning vs. Deterministic Workflows** — The plan is fully
LLM-generated, so the agent adapts to unusual requests without new code,
but task counts and titles vary run to run, which makes the API's output
shape harder to assert on strictly. The fallback plan in `planner.py`
bounds that unpredictability when the LLM is unavailable.

**Fewer, bigger LLM calls vs. many, smaller ones** — Batching content
drafting into one call cut latency and cost roughly 4–5x, but it means a
single call failure loses more work at once (mitigated by the mock
fallback, which still produces a valid, if generic, document).

Other tradeoffs considered: Simplicity vs. Extensibility (flat JSON memory
is simple now, would need a real store past a handful of concurrent
users); Speed vs. Functionality (reflection's ability to insert a task
adds a small amount of unpredictability to task counts in exchange for
genuine self-correction).

## 12. Future Improvements

- Stream execution progress over WebSockets/SSE instead of simulating
  stage progression on the frontend while waiting for one synchronous
  response.
- Real vector-backed memory (simple RAG) so the agent can reference prior
  documents when drafting related ones.
- A `GET /agent/{execution_id}` endpoint so the frontend's history and
  "recent requests" panels can re-hydrate a past run's full plan and
  reflection, not just its summary.
- Authentication and per-user history instead of a single shared memory
  file.

---

## 13. Demo Walkthrough (8–10 min)

1. **Live demo (3–4 min).** Open the frontend, submit Example 1 (standard
   request), narrate the workflow animation as it moves through Planning
   → Executing → Reflection → Memory → Word Document, then show the
   execution plan timeline, reflection panel, and download the generated
   `.docx`. Repeat briefly with Example 2 (ambiguous request) and point
   out the assumptions panel.
2. **What you built (2–3 min).** Walk through the architecture diagram
   above: FastAPI → Agent → Planner/Executor/Reflection/Memory → Tools →
   Document. Mention the call-budget optimization explicitly — it's the
   most interview-relevant engineering decision in this project.
3. **Debugging insight (1–2 min).** One real one from this build: the
   "Create Word document" task briefly showed as "running" inside its own
   execution-plan appendix, because the appendix was rendered from a
   task-list snapshot taken before the task's own status was finalized —
   fixed by marking the task complete before rendering, not after.
4. **Tradeoff discussion (1–2 min).** Use §11 above — Autonomous Planning
   vs. Deterministic Workflows is the strongest one to lead with.

## 14. Example Requests

**Example 1 — standard request**
```bash
curl -X POST http://127.0.0.1:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"request": "Create a project proposal for launching an AI-powered food delivery startup targeting college students."}'
```

**Example 2 — ambiguous/complex request**
```bash
curl -X POST http://127.0.0.1:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"request": "Prepare a business proposal for expanding our company internationally. I have not decided the target country, budget or timeline, so make reasonable assumptions, justify them, and produce a professional proposal."}'
```

## 15. Example Response

```json
{
  "success": true,
  "execution_id": "7cb971a1-1360-4ef3-82c3-3a841050dae6",
  "plan": [
    {"id": 1, "title": "Understand request", "status": "completed", "result": "Already satisfied by the planning step..."},
    {"id": 5, "title": "Create Word document", "status": "completed", "result": "Document rendered and saved to ..."},
    {"id": 7, "title": "Add risk assessment", "status": "completed", "result": "Reflection inserted this task and drafted 'Risk Assessment' directly."}
  ],
  "execution_history": ["... one entry per task ..."],
  "assumptions": ["Assumed target market is US college students.", "Assumed budget of $100,000."],
  "reflection": [{"task_id": 3, "task_title": "Generate outline", "is_sufficient": true, "missing_points": []}],
  "document_path": "outputs/documents/business_proposal_20260708_180541_7cb971a1.docx",
  "document_filename": "business_proposal_20260708_180541_7cb971a1.docx",
  "download_url": "/files/documents/business_proposal_20260708_180541_7cb971a1.docx",
  "summary": "Processed request as a business proposal. Completed 7/7 tasks, 1 additional task inserted via reflection.",
  "document_type": "business_proposal",
  "metrics": {
    "execution_duration_seconds": 4.8,
    "llm_call_count": 3,
    "tasks_executed": 7,
    "tasks_inserted": 1,
    "document_size_bytes": 38424,
    "generated_timestamp": "2026-07-08T18:05:41Z"
  }
}
```

## 16. Screenshots

*(placeholders — capture these from your own run before submitting)*

- `screenshots/dashboard-idle.png` — Dashboard before submitting a request
- `screenshots/workflow-animation.png` — Workflow animation mid-execution
- `screenshots/execution-timeline.png` — Task timeline with a reflection-inserted task
- `screenshots/reflection-panel.png` — Assumptions + self-check notes
- `screenshots/document-card.png` — Generated document card with metrics
- `screenshots/history-sidebar.png` — History drawer
- `screenshots/swagger-ui.png` — Swagger UI showing `/agent`

---

## 17. Assignment Validation Checklist

✅ FastAPI backend with `POST /agent`
✅ Autonomous planning — LLM generates the plan, not hardcoded
✅ Task generation — plan varies per request, 5–8+ tasks
✅ Execution engine — pending → running → completed/failed lifecycle
✅ Reflection / self-check — end-of-run review, can insert tasks
✅ Memory — `GET /history`, persisted to `outputs/memory/history.json`
✅ Tool orchestration — llm.py, doc_generator.py, mock_data.py, datetime_tool.py
✅ DOCX generation — polished, styled, includes an execution-plan appendix
✅ Error handling — LLM failures degrade to fallback plans/mock content, never crash the request
✅ Request validation — null / non-string / empty / <5 chars all rejected with clean 422s
✅ Two test cases — one standard, one ambiguous with missing info
✅ REST API — `/agent`, `/history`, `/health`, `/files/documents/*`
✅ Engineering improvement — Reflection (self-check + autonomous task insertion)
✅ Groq call budget — reduced from ~15–20 to 3 calls per request
✅ Modern frontend — React + Vite + TypeScript + Tailwind + Framer Motion + Axios
✅ Execution metrics surfaced — duration, LLM call count, tasks executed/inserted, document size
