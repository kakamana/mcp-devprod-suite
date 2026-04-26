"""Inference + tool-execution wrapper.

`route_and_call(text)` returns a dict with the chosen tool, params, mock result,
and an audit-id, after appending a row to the in-memory audit log.
"""
from __future__ import annotations

import hashlib
import json
import time
import uuid
from functools import lru_cache
from pathlib import Path

import pandas as pd

from . import models as M

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"

ABSTAIN_THRESHOLD = 0.55

_AUDIT: list[dict] = []


@lru_cache(maxsize=1)
def _load_router():
    try:
        return M.load("router_lr.pkl")
    except FileNotFoundError:
        return None


@lru_cache(maxsize=1)
def _load_tables():
    return dict(
        gh=pd.read_parquet(PROCESSED / "gh.parquet"),
        jira=pd.read_parquet(PROCESSED / "jira.parquet"),
        confluence=pd.read_parquet(PROCESSED / "confluence.parquet"),
    )


def _exec_github(text: str, tables: dict) -> dict:
    df = tables["gh"]
    needle = text.lower()
    hits = df[df["title"].str.lower().str.contains("|".join(needle.split()[:3]), regex=True, na=False)].head(5)
    return dict(
        tool="github",
        params={"q": text},
        result=[dict(pr_id=r.pr_id, repo=r.repo, title=r.title, state=r.state) for r in hits.itertuples()],
    )


def _exec_jira(text: str, tables: dict) -> dict:
    df = tables["jira"]
    hits = df[df["summary"].str.lower().str.contains("|".join(text.lower().split()[:3]), regex=True, na=False)].head(5)
    return dict(
        tool="jira",
        params={"q": text},
        result=[dict(issue_key=r.issue_key, summary=r.summary, status=r.status, assignee=r.assignee) for r in hits.itertuples()],
    )


def _exec_confluence(text: str, tables: dict) -> dict:
    df = tables["confluence"]
    hits = df[df["title"].str.lower().str.contains("|".join(text.lower().split()[:3]), regex=True, na=False)].head(5)
    return dict(
        tool="confluence",
        params={"q": text},
        result=[dict(page_id=r.page_id, space=r.space, title=r.title) for r in hits.itertuples()],
    )


_EXECUTORS = {
    "github": _exec_github,
    "jira": _exec_jira,
    "confluence": _exec_confluence,
}


def route_only(text: str) -> dict:
    """Return the routing decision without executing the tool."""
    model = _load_router()
    if model is None:
        # Naive keyword fallback if the LR has not been trained.
        if any(k in text.lower() for k in ("pr ", "merge", "commit")):
            return dict(tool="github", proba=0.6, abstain=False)
        if any(k in text.lower() for k in ("ticket", "jira", "epic")):
            return dict(tool="jira", proba=0.6, abstain=False)
        if any(k in text.lower() for k in ("page", "wiki", "confluence")):
            return dict(tool="confluence", proba=0.6, abstain=False)
        return dict(tool="ambiguous", proba=0.5, abstain=True)

    pred, proba = M.predict(model, [text])
    classes = model["classes"]
    p = dict(zip(classes, proba[0]))
    top = max(p, key=p.get)
    return dict(
        tool=top,
        proba=float(p[top]),
        abstain=bool(p[top] < ABSTAIN_THRESHOLD or top == "ambiguous"),
        proba_dict={k: float(v) for k, v in p.items()},
    )


def route_and_call(text: str, dry_run: bool = False) -> dict:
    audit_id = str(uuid.uuid4())
    ts = time.time()
    decision = route_only(text)
    audit_row = dict(
        audit_id=audit_id,
        ts=ts,
        request=text,
        tool=decision["tool"],
        proba=decision.get("proba", 0.0),
        abstain=decision.get("abstain", False),
        dry_run=dry_run,
    )
    _AUDIT.append(audit_row)

    if decision.get("abstain") or decision["tool"] == "ambiguous":
        result = dict(
            tool="ambiguous",
            params={"q": text},
            result=[],
            note="Router abstained — please pick a tool explicitly.",
        )
    elif dry_run:
        result = dict(
            tool=decision["tool"],
            params={"q": text},
            result=[],
            note="Dry-run mode — no backend call executed.",
        )
    else:
        tables = _load_tables()
        result = _EXECUTORS[decision["tool"]](text, tables)

    rh = hashlib.sha1(json.dumps(result.get("result", []), sort_keys=True, default=str).encode()).hexdigest()
    audit_row["result_hash"] = rh
    return dict(
        tool=result["tool"],
        params=result["params"],
        result=result["result"],
        audit_id=audit_id,
        proba_dict=decision.get("proba_dict", {}),
        note=result.get("note"),
    )


def get_audit_log(limit: int = 100) -> list[dict]:
    return list(reversed(_AUDIT[-limit:]))
