"""Salvo — FastAPI backend.

Serves the static frontend, exposes the demo data over a small REST API,
and streams live agent-activity events over a WebSocket.

Run from the project root (salvo-app/):

    uvicorn backend.main:app --reload --port 8000

then open http://localhost:8000
"""
from __future__ import annotations

import asyncio
import random
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import data

app = FastAPI(title="Salvo", version="0.1.0")

# Allow a separately-served frontend (e.g. Live Server on :5500) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


# ----------------------------------------------------------------- REST API
@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/metrics")
async def metrics():
    return data.METRICS


@app.get("/api/topology")
async def topology():
    return {"pipelines": data.PIPELINES, "edges": data.EDGES}


@app.get("/api/activity")
async def activity():
    return data.ACTIVITY


@app.get("/api/incidents")
async def incidents():
    return {"active": [data.INCIDENT]}


@app.get("/api/incidents/{incident_id}")
async def incident_detail(incident_id: str):
    if incident_id == data.INCIDENT["id"]:
        return data.INCIDENT
    return {"error": "not_found", "id": incident_id}


@app.get("/api/memory")
async def memory():
    return {
        "total": len(data.CASES) + 41,
        "hotspots": data.HOTSPOTS,
        "cases": data.CASES,
    }


# ----------------------------------------------------------------- WebSocket
@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await websocket.accept()
    try:
        # replay a little recent backlog so the stream isn't empty on connect
        for event in reversed(data.ACTIVITY[:5]):
            await websocket.send_json({"type": "activity", "event": event})

        # then push synthetic live events
        while True:
            await asyncio.sleep(random.uniform(4.0, 8.0))
            await websocket.send_json({"type": "activity", "event": data.random_event()})
    except WebSocketDisconnect:
        return


# ----------------------------------------------------------------- static
# Mounted last so the API routes above take precedence.
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
