# MCP Server Suite for Developer Productivity

> **One natural-language line, three tools, one audited action.** A Model-Context-Protocol (MCP) server suite that routes requests across GitHub, Jira and Confluence — with an auditable tool-call log and a sklearn LR fallback router for offline use.

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![Made-in-Dubai](https://img.shields.io/badge/made%20in-Dubai-c8102e)

## Why this project
- Engineering teams jump between GitHub, Jira, and Confluence dozens of times per day. Each context switch is friction.
- This suite exposes those tools through MCP-style adapters and **routes a natural-language request to the right tool**, executes it, and writes a row to an audit log so you can see exactly what was called and why.
- The **production stack uses real MCP servers** behind any hosted endpoint (e.g. GPT-4o-mini, Mistral-Large, Llama-3-Instruct). The **notebook demo** uses a sklearn Logistic-Regression router on hand-crafted features so it runs in Dataiku DSS without a GPU or API key.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology — tool-call routing](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) · [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) · [Source](./src/mcp_devprod/) · [API](./api/main.py) · [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md) — paste prompt to resume in this folder

## Headline results (target)

| Metric | Baseline (keyword router) | sklearn LR router | Target |
|---|---|---|---|
| Tool-routing accuracy (4 tools) | 71% | **92%** | +20 pts |
| Top-2 accuracy | 88% | **98%** | +10 pts |
| Mean call latency | 90 ms | **40 ms** | < 100 ms |
| Audit-log completeness | n/a | **100%** | 100% |

## Quickstart

```bash
pip install -e ".[dev]"
python -m mcp_devprod.data            # generates synthetic GH + Jira + Confluence
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python · pandas · scikit-learn · FastAPI · Pydantic · Next.js · Tailwind · TanStack Query · MCP (production)

## Author
Asad — MADS @ University of Michigan · Dubai HR
