# Business Requirements — MCP DevProd Suite

## 1. Problem Statement
Engineers waste real wall-clock time switching between **GitHub** (PRs, issues), **Jira** (tickets), and **Confluence** (docs). Each tool has its own API, auth model, and search interface. Leadership wants an MCP-style suite that exposes one **natural-language router** in front of these systems, executes the right call, and writes an **auditable record** of every tool call so SRE and security can trace what happened.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Engineering Manager | Faster context switching | -25% mean time-to-resolve for cross-tool questions |
| SRE | Auditability of automated actions | 100% of tool calls have a complete audit row |
| Security | Least-privilege automation | OAuth scopes per tool; no broad PATs |
| Dev Productivity | One front door for engineers | Single endpoint, one prompt |
| Engineering Director | Less dashboard fatigue | Daily active usage > 50% of engineers |

## 3. Business Objectives
1. Achieve **>= 92% top-1 routing accuracy** across {GitHub, Jira, Confluence, ambiguous}.
2. Keep **per-call latency < 100 ms** (router + tool stub).
3. Every call produces an **audit row**: actor, request, tool, params, result-hash, timestamp.
4. Support a **dry-run** mode for write-side actions (open issue, create page).

## 4. KPIs
| KPI | Definition | Target | Baseline |
|-----|-----------|--------|----------|
| Routing accuracy | Top-1 across 4 tools | >= 92% | 71% (keyword) |
| Top-2 accuracy | Either of top-2 routes is correct | >= 98% | 88% |
| Mean latency | router + tool stub | < 100 ms | 90 ms |
| Audit completeness | rows / calls | 100% | n/a |

## 5. Scope
**In scope:** routing + execution stubs for GitHub, Jira, Confluence; audit log; dry-run mode.
**Out of scope:** OAuth dance UX (delegated to SSO); Slack/Teams integration (next milestone).

## 6. Constraints & Assumptions
- **Vendor-neutral LLM** behind any hosted endpoint.
- **PII:** synthetic only in this repo.
- **Compute:** notebook fallback runs CPU-only (Dataiku-compatible).

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Wrong tool picked -> wrong write | Low | High | Dry-run gate; abstention class |
| Audit log gap on crash | Low | High | Write audit before tool call begins |
| Vendor lock-in | Medium | Medium | Adapter pattern over MCP |
| Drift in tool taxonomies | Medium | Medium | Monthly retrain on fresh examples |

## 8. Timeline
- **Week 1** — synthetic GH/Jira/Confluence generator + EDA
- **Week 2** — router LR + mock data layer
- **Week 3** — FastAPI suite + audit-log persistence
- **Week 4** — Next.js console + ship
