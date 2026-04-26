# Evaluation Plan — MCP DevProd Suite

## 1. Held-out eval set
20% stratified by `gold_tool` of the 6,000 natural-language routing requests.

## 2. Primary scorecard
| Component | Metric | Target |
|---|---|---|
| Router | Top-1 accuracy | >= 92% |
| Router | Top-2 accuracy | >= 98% |
| Router | Macro-F1 | >= 0.90 |
| Adapters | Mean latency | < 100 ms |
| End-to-end | Audit-log completeness | 100% |
| End-to-end | Abstention rate | <= 5% |

## 2.b Confusion matrix
Reported per `gold_tool` x `predicted_tool` to expose systematic mis-routes.

## 3. Subgroup analysis
- Per-tool recall (so the rare class — Confluence — is not silently starved)
- Per-prompt-length bucket (short / medium / long)

## 4. Robustness
- Inject 5% adversarial prompts (mention multiple tools) -> measure abstention lift
- Drop top-3 keyword features -> measure accuracy decay (signal generalises)

## 5. Error analysis
- Confusion matrix at threshold 0.55
- Top-10 false-negatives per class

## 6. Business impact simulation
- Baseline keyword router: 71% accuracy -> 1 in 3 requests requires manual fallback
- LR router: 92% accuracy -> 1 in 12 requests requires fallback
- At 10,000 calls/mo, savings = ~17 minutes per fallback x ~2,100 avoided fallbacks = ~595 hrs/mo

## 7. Deployment readiness checklist
- [ ] Top-1 accuracy >= 0.92
- [ ] Audit log returned by every call
- [ ] Dry-run flag honoured for write actions
- [ ] Model card published
