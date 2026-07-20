# Salvo

Autonomous pipeline-incident agent — demo app (frontend + FastAPI backend).

Direction **E (Topology + Trace)**:
- **Dashboard** — live DAG of the data pipelines + agent activity stream
- **Incidents** — blast radius + the agent's reasoning as a trace waterfall + generated PR
- **Memory** — failure hotspots + replayable case traces

```
salvo-app/
├── frontend/          # static UI (HTML/CSS/JS) — works on its own too
│   ├── index.html     # redirects to dashboard
│   ├── dashboard.html
│   ├── incidents.html
│   ├── memory.html
│   ├── salvo.css
│   └── live.js        # WebSocket client (progressive enhancement)
├── backend/
│   ├── main.py        # FastAPI app: REST API + /ws + serves frontend
│   ├── data.py        # mock data layer — swap for a real source later
│   └── __init__.py
└── requirements.txt
```

## Run it

Requires **Python 3.9+**.

```bash
cd salvo-app

# 1. virtualenv (optional but recommended)
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. install deps
pip install -r requirements.txt

# 3. start the server (serves UI + API + WebSocket)
uvicorn backend.main:app --reload --port 8000
```

Open **http://localhost:8000** — you'll land on the dashboard. The
"WebSocket connected" status in the sidebar goes green when the live
stream is up, and new agent events appear at the top of the activity
feed every few seconds.

## API

| Method | Path                      | Returns                                   |
|--------|---------------------------|-------------------------------------------|
| GET    | `/api/health`             | `{ "status": "ok" }`                       |
| GET    | `/api/metrics`            | dashboard summary metrics                  |
| GET    | `/api/topology`           | pipelines + DAG edges                      |
| GET    | `/api/activity`           | recent activity feed                       |
| GET    | `/api/incidents`          | active incidents                           |
| GET    | `/api/incidents/{id}`     | one incident (trace, similar cases, PR)    |
| GET    | `/api/memory`             | total / hotspots / cases                   |
| WS     | `/ws`                     | live `{type:"activity", event:{…}}` stream |

Interactive docs (Swagger) at **http://localhost:8000/docs**.

## Notes

- The frontend is **progressively enhanced**: open any `frontend/*.html`
  file directly (or via VS Code Live Server) and the design renders fine
  — `live.js` simply skips the socket when there's no backend.
- All demo data lives in `backend/data.py`. Replace those dicts (or the
  functions) with calls to your warehouse / orchestrator to make it real.
