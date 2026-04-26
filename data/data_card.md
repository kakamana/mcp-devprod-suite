# Data Card — #26 MCP DevProd Suite

## Dataset composition

| Layer | Source | Rows | Purpose |
|-------|--------|------|---------|
| GitHub PRs/issues | Synthetic (`mcp_devprod.data`) | ~5,000 | Mock GitHub backend |
| Jira tickets | Synthetic | ~5,000 | Mock Jira backend |
| Confluence pages | Synthetic | ~3,000 | Mock Confluence backend |
| Routing requests | Synthetic | ~6,000 | Train + eval the router |

## Schemas

**gh:** `pr_id, repo, title, body, state, labels`
**jira:** `issue_key, summary, status, assignee, project`
**confluence:** `page_id, space, title, body`
**routing:** `req_id, request, gold_tool, gold_params_json`

## Known biases
- Vocabulary is templated — easy for a bag-of-words router; production sees noisier prompts.
- The `ambiguous` class is intentionally over-represented (~20%) so the router learns to abstain.

## PII
None. Pure synthetic data.

## Splits
80/20 stratified by `gold_tool` for the routing table.

## Reproducing
```bash
python -m mcp_devprod.data
```
Deterministic seed = 42.

## Licensing
- Synthetic only — MIT (this repo).
