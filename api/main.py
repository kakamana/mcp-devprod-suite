"""FastAPI for the MCP DevProd Suite.

Endpoints:
    GET  /health
    POST /tool_call    - route a natural-language request and execute (or dry-run)
    GET  /audit        - return the in-memory audit log

Each call writes an audit row before tool execution.
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="MCP DevProd Suite", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DISCLAIMER = (
    "This router is a productivity aid. Verify destructive actions before "
    "disabling dry-run mode in production."
)


class ToolCallRequest(BaseModel):
    natural_language_request: str = Field(min_length=2, max_length=400)
    dry_run: bool = False


class ToolCallResponse(BaseModel):
    tool: str
    params: dict[str, Any]
    result: list[dict[str, Any]]
    audit_id: str
    proba_dict: dict[str, float] = {}
    note: str | None = None
    decision_aid_disclaimer: str = DISCLAIMER


class AuditRow(BaseModel):
    audit_id: str
    ts: float
    request: str
    tool: str
    proba: float
    abstain: bool
    dry_run: bool
    result_hash: str | None = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/tool_call", response_model=ToolCallResponse)
def tool_call(req: ToolCallRequest) -> ToolCallResponse:
    try:
        from mcp_devprod.serve import route_and_call
        out = route_and_call(req.natural_language_request, dry_run=req.dry_run)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Mock backends not built. Run `python -m mcp_devprod.data` first.",
        ) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
    return ToolCallResponse(**out)


@app.get("/audit", response_model=list[AuditRow])
def audit(limit: int = 100) -> list[AuditRow]:
    from mcp_devprod.serve import get_audit_log
    return [AuditRow(**r) for r in get_audit_log(limit=limit)]
