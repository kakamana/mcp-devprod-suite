# Feasibility Study — MCP DevProd Suite

## 1. Data feasibility

### Synthetic GitHub / Jira / Confluence
- **Generator:** `src/mcp_devprod/data.py` produces three tables totalling ~13,000 rows:
  - GitHub: ~5,000 PR/issue rows (`pr_id, repo, title, body, state, labels`)
  - Jira: ~5,000 tickets (`issue_key, summary, status, assignee, project`)
  - Confluence: ~3,000 pages (`page_id, space, title, body`)
- **Routing labels:** ~6,000 natural-language requests with the gold tool label, generated alongside.

### Real-data analogues
- GitHub REST/GraphQL exports
- Jira Cloud REST API
- Confluence Cloud REST API

## 2. Technical feasibility
- **Router algorithm:** sklearn LogisticRegression on hand-crafted features (notebook); calibrated XGBoost (production).
- **Routing taxonomy:** 4 classes — `github`, `jira`, `confluence`, `ambiguous`.
- **Compute:** notebook fits in seconds on CPU.
- **Serving:** FastAPI; tool-call routing in request scope; audit log persisted via in-memory list (synth) or sqlite (production).

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| 1 small container (FastAPI) | ~$8 |
| Hosted endpoint @ ~10k calls/mo | ~$25 |
| Storage (audit log) | ~$5 |
| **Total** | **~$40 / mo** |

**Value:** 5 minutes saved per engineer per day at 50 engineers and $80/hr blended → ~$1.7k/wk.

## 4. Operational feasibility
- **Refresh:** synthetic data regenerates in seconds.
- **Monitoring:** routing-accuracy histograms, audit-log completeness, p95 latency.
- **Human-in-the-loop:** dry-run gate for write actions.

## 5. Ethical / legal feasibility
- **Audit log** mandatory.
- **Least-privilege scopes** — production deploys per-tool OAuth.
- **PII:** none in synthetic corpus.

## 6. Recommendation
**Go.** The router is a small, fast model; the value/cost ratio is excellent.
