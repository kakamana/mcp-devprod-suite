# Data Sources — #26 MCP DevProd Suite

## Synthetic generators
| # | Generator | Rows | License |
|---|-----------|------|---------|
| 1 | `mcp_devprod.data.make_gh` | ~5,000 | MIT |
| 2 | `mcp_devprod.data.make_jira` | ~5,000 | MIT |
| 3 | `mcp_devprod.data.make_confluence` | ~3,000 | MIT |
| 4 | `mcp_devprod.data.make_routing` | ~6,000 | MIT |

## Real-data analogues
| Source | URL |
|--------|-----|
| GitHub REST API | https://docs.github.com/en/rest |
| Jira Cloud REST API | https://developer.atlassian.com/cloud/jira/platform/rest/v3/intro/ |
| Confluence Cloud REST API | https://developer.atlassian.com/cloud/confluence/rest/v2/intro/ |
| Model Context Protocol | https://modelcontextprotocol.io/ |

## How to download (synthetic)
```bash
python -m mcp_devprod.data
ls data/processed/
```

## Attribution
Synthetic only — no third-party citations required.
