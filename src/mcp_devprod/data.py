"""Synthetic data generators for the MCP DevProd suite.

Outputs:
    data/processed/gh.parquet         (~5,000 rows)
    data/processed/jira.parquet       (~5,000 rows)
    data/processed/confluence.parquet (~3,000 rows)
    data/processed/routing.parquet    (~6,000 rows)

Run:
    python -m mcp_devprod.data
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"

REPOS = ["api-core", "ui-web", "ui-mobile", "data-pipeline", "infra-terraform", "ml-platform", "auth-svc"]
PROJECTS = ["PLAT", "WEB", "MOB", "DATA", "INFRA", "ML", "AUTH"]
SPACES = ["ENG", "PROD", "DESIGN", "OPS", "SECURITY"]
ASSIGNEES = ["asad", "noor", "amir", "sara", "leon", "mei", "kofi", "rui"]
LABELS = ["bug", "feature", "tech-debt", "docs", "p0", "p1", "p2", "regression"]
GH_STATES = ["open", "closed", "merged"]
JIRA_STATUSES = ["TO DO", "IN PROGRESS", "BLOCKED", "DONE"]

GH_TITLES = [
    "Fix race in {repo} cache layer",
    "Add retry to {repo} client",
    "Bump dependency in {repo}",
    "Refactor {repo} config loader",
    "Document {repo} startup sequence",
    "Speed up {repo} cold start by 30%",
]
JIRA_SUMMARIES = [
    "{proj} login throws 500 on rotated key",
    "{proj} dashboard load > 4s on slow 3G",
    "{proj} pricing page typo",
    "{proj} migrate auth to OIDC",
    "{proj} data export missing rows",
    "{proj} accessibility pass for forms",
]
CONF_TITLES = [
    "{space} runbook: {topic}",
    "{space} ADR-{n}: {topic}",
    "{space} onboarding: {topic}",
    "{space} retro: {topic}",
]
CONF_TOPICS = [
    "incident response", "deploy windows", "feature flags", "data retention",
    "secret rotation", "code review checklist", "release governance", "design tokens",
]


def _rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def make_gh(n: int = 5000, seed: int = 0) -> pd.DataFrame:
    rng = _rng(seed)
    rows = []
    for i in range(n):
        repo = rng.choice(REPOS)
        title = rng.choice(GH_TITLES).format(repo=repo)
        body = f"This change touches {repo}. Reviewed by {rng.choice(ASSIGNEES)}."
        labels = "|".join(rng.choice(LABELS, size=int(rng.integers(1, 3)), replace=False))
        rows.append(dict(
            pr_id=f"GH-{i:05d}",
            repo=repo,
            title=title,
            body=body,
            state=rng.choice(GH_STATES, p=[0.35, 0.4, 0.25]),
            labels=labels,
        ))
    return pd.DataFrame(rows)


def make_jira(n: int = 5000, seed: int = 1) -> pd.DataFrame:
    rng = _rng(seed)
    rows = []
    for i in range(n):
        proj = rng.choice(PROJECTS)
        summary = rng.choice(JIRA_SUMMARIES).format(proj=proj)
        rows.append(dict(
            issue_key=f"{proj}-{int(rng.integers(100, 9999)):04d}",
            summary=summary,
            status=rng.choice(JIRA_STATUSES, p=[0.3, 0.35, 0.05, 0.3]),
            assignee=rng.choice(ASSIGNEES),
            project=proj,
        ))
    return pd.DataFrame(rows)


def make_confluence(n: int = 3000, seed: int = 2) -> pd.DataFrame:
    rng = _rng(seed)
    rows = []
    for i in range(n):
        space = rng.choice(SPACES)
        topic = rng.choice(CONF_TOPICS)
        title = rng.choice(CONF_TITLES).format(space=space, n=int(rng.integers(1, 200)), topic=topic)
        body = f"This page covers {topic} for the {space} team. Last reviewed by {rng.choice(ASSIGNEES)}."
        rows.append(dict(
            page_id=f"CF-{i:05d}",
            space=space,
            title=title,
            body=body,
        ))
    return pd.DataFrame(rows)


# Routing prompts: split into 4 classes
GH_PROMPTS = [
    "Open a PR in {repo} to bump the version",
    "Find merged PRs touching {repo}",
    "Show open issues in {repo}",
    "Comment on PR #{n} of {repo}",
    "List failing checks for the latest commit on {repo}",
]
JIRA_PROMPTS = [
    "Move ticket {proj}-{n} to in progress",
    "Find Jira tickets assigned to me about {topic}",
    "Create a Jira bug in project {proj} for the broken login",
    "Show all blocked tickets in {proj}",
    "Summarise recent {proj} epics",
]
CONF_PROMPTS = [
    "Find the runbook for {topic}",
    "Open the {space} onboarding page",
    "Search Confluence for ADRs about {topic}",
    "Create a new Confluence page in space {space} for the {topic} retro",
    "Show recent edits in {space}",
]
AMBIG_PROMPTS = [
    "What happened to the {topic} issue last week?",
    "Find anything about {topic}",
    "Update the team on {topic}",
    "Triage the {topic} backlog",
    "Cross-reference everything about {topic}",
]


def make_routing(n: int = 6000, seed: int = 3) -> pd.DataFrame:
    rng = _rng(seed)
    rows = []
    classes = [
        ("github", GH_PROMPTS, 0.27),
        ("jira", JIRA_PROMPTS, 0.27),
        ("confluence", CONF_PROMPTS, 0.26),
        ("ambiguous", AMBIG_PROMPTS, 0.20),
    ]
    weights = np.array([w for _, _, w in classes])
    weights = weights / weights.sum()
    labels = [c[0] for c in classes]
    for i in range(n):
        cls = rng.choice(labels, p=weights)
        templates = dict((c, t) for c, t, _ in classes)[cls]
        tpl = rng.choice(templates)
        text = tpl.format(
            repo=rng.choice(REPOS),
            proj=rng.choice(PROJECTS),
            space=rng.choice(SPACES),
            topic=rng.choice(CONF_TOPICS),
            n=int(rng.integers(10, 999)),
        )
        params = dict(
            repo=rng.choice(REPOS) if cls == "github" else None,
            project=rng.choice(PROJECTS) if cls == "jira" else None,
            space=rng.choice(SPACES) if cls == "confluence" else None,
        )
        rows.append(dict(
            req_id=f"R-{i:05d}",
            request=text,
            gold_tool=cls,
            gold_params_json=str({k: v for k, v in params.items() if v is not None}),
        ))
    return pd.DataFrame(rows)


def write_all(seed: int = 42) -> dict[str, Path]:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    out = {
        "gh":         (PROCESSED / "gh.parquet",         make_gh(seed=seed)),
        "jira":       (PROCESSED / "jira.parquet",       make_jira(seed=seed + 1)),
        "confluence": (PROCESSED / "confluence.parquet", make_confluence(seed=seed + 2)),
        "routing":    (PROCESSED / "routing.parquet",    make_routing(seed=seed + 3)),
    }
    for _, (p, df) in out.items():
        df.to_parquet(p, index=False)
    return {k: p for k, (p, _) in out.items()}


if __name__ == "__main__":
    paths = write_all()
    for name, p in paths.items():
        df = pd.read_parquet(p)
        print(f"wrote {len(df):,} {name} rows -> {p}")
