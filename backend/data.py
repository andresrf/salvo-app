"""Salvo — mock data layer.

Everything the UI shows, served as plain dicts so you can wire a real
warehouse / orchestrator later by replacing these functions.
"""
from __future__ import annotations
import random
from datetime import datetime

# ---------------------------------------------------------------- topology
PIPELINES = [
    {"id": "external_sync",    "stage": "source", "status": "healthy",
     "throughput": "1.8k req", "latency": "142ms"},
    {"id": "bronze_ingest",    "stage": "bronze", "status": "healthy",
     "rows": "1.2M", "duration": "4.3s"},
    {"id": "silver_transform", "stage": "silver", "status": "healthy",
     "rows": "980K", "duration": "6.1s"},
    {"id": "gold_aggregate",   "stage": "gold",   "status": "healthy",
     "rows": "42K",  "duration": "2.7s"},
]

# edges of the DAG (data flows source -> bronze -> silver -> gold)
EDGES = [
    ("external_sync", "bronze_ingest"),
    ("bronze_ingest", "silver_transform"),
    ("silver_transform", "gold_aggregate"),
]

# ---------------------------------------------------------------- metrics
METRICS = {
    "memory_cases": 50,
    "mttr_seconds": 8.4,
    "mttr_trend": "-23% this week",
    "resolved_today": 12,
    "resolved_breakdown": "11 auto · 1 PR",
    "active_incidents": 0,
}

# ---------------------------------------------------------------- activity feed
ACTIVITY = [
    {"time": "14:18:22", "kind": "pr",     "text": "PR generated for <b>silver_transform</b> · <span class='c'>null_spike</span> · case_049"},
    {"time": "13:51:04", "kind": "fix",    "text": "Applied to <b>bronze_ingest</b> · <span class='c'>retry w/ backoff</span> · case_048"},
    {"time": "13:22:47", "kind": "memory", "text": "Case written · <span class='c'>case_047</span> · upstream_delay"},
    {"time": "12:45:11", "kind": "fix",    "text": "Applied to <b>gold_aggregate</b> · <span class='c'>cluster restart</span> · case_046"},
    {"time": "11:33:50", "kind": "pr",     "text": "PR generated for <b>silver_transform</b> · <span class='c'>schema_drift</span> · case_045"},
]

# ---------------------------------------------------------------- active incident
INCIDENT = {
    "id": "inc_8x4a2k",
    "pipeline": "silver_transform",
    "error": "SchemaEvolutionError",
    "detail": "unexpected column co2_offset_kg detected during transformation",
    "started": "14:23:09",
    "downstream_at_risk": ["gold_aggregate"],
    "blast_radius": [
        {"id": "external_sync",    "status": "ok"},
        {"id": "bronze_ingest",    "status": "healthy"},
        {"id": "silver_transform", "status": "failed"},
        {"id": "gold_aggregate",   "status": "at_risk"},
    ],
    "similar_cases": [
        {"id": "case_038", "match": 0.94, "summary": "Schema drift on silver_transform — new column added upstream",
         "author": "vanessa.li", "fix": "schema_patch"},
        {"id": "case_022", "match": 0.87, "summary": "Unexpected column in bronze table caused cast failure",
         "author": "marco.fernandez", "fix": "mergeSchema=true"},
        {"id": "case_041", "match": 0.81, "summary": "Source contract evolved without notification",
         "author": "andres.morales", "fix": "schema_patch"},
    ],
    "trace": [
        {"span": "retrieve", "start": 0.00, "dur": 0.31, "status": "done"},
        {"span": "analyze",  "start": 0.31, "dur": 1.24, "status": "done"},
        {"span": "classify", "start": 1.55, "dur": 0.42, "status": "done"},
        {"span": "decide",   "start": 1.97, "dur": 0.18, "status": "done"},
    ],
    "hypothesis": {
        "confidence": 0.82, "risk": "medium", "fix_type": "schema_patch",
    },
    "decision": "generate_pr",
    "pull_request": {
        "number": 247,
        "title": "Fix schema drift in silver_transform",
        "file": "silver_transform/schema.yaml",
        "diff": [
            {"op": "ctx", "text": "  schema:"},
            {"op": "del", "text": "columns: [id, region, emissions_kg]"},
            {"op": "add", "text": "columns: [id, region, emissions_kg, co2_offset_kg]"},
            {"op": "add", "text": "cast: co2_offset_kg as DECIMAL(10,2)"},
            {"op": "add", "text": "options: mergeSchema=true"},
        ],
        "based_on": "case_038",
    },
}

# ---------------------------------------------------------------- memory
HOTSPOTS = [
    {"pipeline": "silver_transform", "count": 19},
    {"pipeline": "bronze_ingest",    "count": 14},
    {"pipeline": "gold_aggregate",   "count": 11},
    {"pipeline": "external_sync",    "count": 7},
]

CASES = [
    {"id": "case_051", "summary": "Schema drift on silver_transform — unexpected co2_offset_kg column", "fix": "schema_patch",      "author": "pipeline_agent",  "date": "just now", "new": True},
    {"id": "case_050", "summary": "Null spike in bronze_ingest after upstream API redeploy",            "fix": "retry_backoff",     "author": "vanessa.li",      "date": "2h ago"},
    {"id": "case_049", "summary": "OOM in gold_aggregate — partition skew on region column",            "fix": "cluster_resize",    "author": "marco.fernandez", "date": "5h ago"},
    {"id": "case_048", "summary": "External API timeout on external_sync — provider rate limit hit",     "fix": "retry_backoff",     "author": "andres.morales",  "date": "yesterday"},
    {"id": "case_047", "summary": "Corrupt parquet partition in bronze_ingest",                         "fix": "partition_skip",    "author": "vanessa.li",      "date": "2d ago"},
    {"id": "case_046", "summary": "Cast failure on silver_transform — string to decimal",               "fix": "schema_patch",      "author": "marco.fernandez", "date": "3d ago"},
    {"id": "case_045", "summary": "Expired credential on external_sync",                                "fix": "credential_refresh","author": "andres.morales",  "date": "3d ago"},
    {"id": "case_044", "summary": "Duplicate keys in gold_aggregate dedup logic",                       "fix": "code_fix",          "author": "vanessa.li",      "date": "4d ago"},
    {"id": "case_043", "summary": "Upstream delay on bronze_ingest — source SLA missed",                "fix": "retry_backoff",     "author": "marco.fernandez", "date": "4d ago"},
    {"id": "case_042", "summary": "Schema drift on bronze_ingest — column type changed",                "fix": "schema_patch",      "author": "andres.morales",  "date": "5d ago"},
]

# ---------------------------------------------------------------- live stream
_EVENT_TEMPLATES = [
    ("fix",    "Applied to <b>{pipe}</b> · <span class='c'>retry w/ backoff</span> · {case}"),
    ("fix",    "Applied to <b>{pipe}</b> · <span class='c'>cluster restart</span> · {case}"),
    ("pr",     "PR generated for <b>{pipe}</b> · <span class='c'>schema_drift</span> · {case}"),
    ("memory", "Case written · <span class='c'>{case}</span> · upstream_delay"),
]
_PIPES = ["bronze_ingest", "silver_transform", "gold_aggregate", "external_sync"]
_case_seq = 51


def random_event() -> dict:
    """Synthesize a fresh activity event with the current wall-clock time."""
    global _case_seq
    _case_seq += 1
    kind, tmpl = random.choice(_EVENT_TEMPLATES)
    return {
        "time": datetime.now().strftime("%H:%M:%S"),
        "kind": kind,
        "text": tmpl.format(pipe=random.choice(_PIPES), case=f"case_{_case_seq:03d}"),
    }
