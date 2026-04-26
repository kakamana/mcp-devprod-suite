# Methodology — MCP DevProd Suite

Two layers:
1. **Router** — picks one of {`github`, `jira`, `confluence`, `ambiguous`} from a natural-language request.
2. **Tool adapters** — execute the routed call against the (synthetic or real) backend, return result + write audit row.

> **Production stack:** MCP servers per tool + any hosted endpoint (e.g. GPT-4o-mini, Mistral-Large, Llama-3-Instruct).
> **Notebook stack (Dataiku-compatible):** sklearn Logistic Regression router + mock backends.

---

## 1. Router

We treat tool selection as a 4-class supervised problem.

**Features:**
- Bag-of-keywords flags for tool-specific vocab (`pr`, `issue`, `merge`, `ticket`, `epic`, `page`, `space`).
- Length, presence of `#NNN` (issue ref), presence of `PROJ-NNN` (Jira key), presence of URL fragments.
- TF-IDF over the request text (top 2000 1-2grams).

**Model:** `LogisticRegression(C=1.0, class_weight="balanced", multi_class="multinomial")` over `[hand-crafted | TF-IDF]` concatenated.

**Decision rule:**

$$ \hat{y} = \arg\max_c \; P(c \mid x), \quad \text{abstain if } \max_c P(c \mid x) < 0.55. $$

The abstention class lets the UI surface "I am not sure which tool — please pick one" rather than silently misrouting.

## 2. Tool adapters

| Tool | Mock action | Production action |
|---|---|---|
| `github` | search `gh` table by title fuzzy match | `POST /search/issues` |
| `jira` | search `jira` table by summary contains | `POST /rest/api/3/search` |
| `confluence` | search `confluence` table by title contains | `GET /wiki/rest/api/content/search` |

Each adapter returns a normalised `dict` with `tool`, `params`, `result`, `audit_id`.

## 3. Audit log

For every call we write:

```python
{"audit_id": str(uuid4()), "ts": ts_iso, "request": natural_language,
 "tool": chosen_tool, "params": resolved_params, "result_hash": sha1(result),
 "router_proba": float, "dry_run": bool}
```

Audit is **written before tool execution** so a crash mid-call still produces a row.

## 4. Evaluation
| Component | Metric |
|---|---|
| Router | Top-1 accuracy, top-2 accuracy, macro-F1 |
| Adapters | Mean latency, success rate |
| End-to-end | Audit-log completeness, abstention rate |

## 5. References
- *Model Context Protocol* — open spec for tool-using agent servers.
- Bishop, *Pattern Recognition and Machine Learning*, ch. 4 (logistic regression).
- Sproat & Jaitly, *Text-classification with sparse + dense features*, 2017.
