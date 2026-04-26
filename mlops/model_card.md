# Model Card — MCP DevProd Router

## Intended use
Pick the right tool ({GitHub, Jira, Confluence, ambiguous}) for a natural-language
developer-productivity request and execute the corresponding adapter. Never an
auto-trigger for destructive write actions without dry-run review.

## Training data
Synthetic `gh`, `jira`, `confluence`, `routing` parquet files from
`src/mcp_devprod/data.py`. No real PII.

## Model family
- **Production:** MCP server suite + any hosted endpoint (e.g. GPT-4o-mini).
- **Notebook fallback:** sklearn LogisticRegression on hand-crafted + TF-IDF features.

## Metrics (held-out test, to be filled)
| Metric | Target |
|--------|--------|
| Top-1 accuracy | >= 92% |
| Top-2 accuracy | >= 98% |
| Macro-F1 | >= 0.90 |
| Audit log completeness | 100% |

## Limitations
- Synthetic prompts are templated; real prompts add typos / multi-tool ambiguity.
- Abstention class is heuristic; production should calibrate per-tool thresholds.

## Ethical considerations
- Audit row written before tool execution.
- Dry-run mode for write actions.
- Decision-aid disclaimer in every response.

## Retraining
- Whenever the routing prompt set is regenerated.

## Ownership
- On-call DS: Asad
