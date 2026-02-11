"""
FastAPI backend for Polyglot-RAG Assistant.

Endpoints:
  GET  /health  → health check
  POST /query   → submit a documentation question
"""

from __future__ import annotations

import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from backend import agent_logic

load_dotenv()

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Polyglot-RAG Assistant",
    description="Agentic documentation assistant for Python, Java, and JavaScript",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ─────────────────────────────────────────────────
class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    answer: str
    language: str | None = None


# ── Endpoints ─────────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    """Liveness probe."""
    return {"status": "ok"}


@app.post("/query")
async def query(req: QueryRequest):
    """
    Accept a natural-language documentation question.
    Values are streamed as JSON lines (ndjson).
    """
    async def event_generator():
        # Iterate over the async generator from agent_logic
        async for event in agent_logic.run_agent_stream(req.query):
            # Yield each event as a JSON line
            yield json.dumps(event) + "\n"

    return StreamingResponse(event_generator(), media_type="application/x-ndjson")
