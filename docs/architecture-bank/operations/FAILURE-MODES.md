# GenAI architecture incident and blast-radius playbook

[Knowledge bank](../README.md) · [Threat model](../governance/THREAT-MODEL.md) · **[Detailed pattern-specific incident library](../incidents/README.md)** (114 cases; read this for component-specific containment and recovery)

| Incident / symptom | Likely boundary and blast radius | Diagnose | Mitigate / recover |
|---|---|---|---|
| Provider 429 / quota | Model endpoint or tenant; all users if unpartitioned | Token/request quota, traffic, model and region | Admission/backoff with jitter within deadline; compatible authorized fallback; raise quota after proof |
| Provider 5xx / timeout | Model dependency, cascading gateway retries | Dependency trace, status, circuit metrics | Open breaker, fail fast, controlled fallback; no blind retry of side effects |
| Gateway 502/503 | Ingress/runtime, unhealthy replicas | Backend health, TLS/DNS, readiness, worker saturation | Restore healthy revision, shed load, verify DNS/cert and probes |
| Queue age grows | Async pipeline, tenant or workload | Arrival vs completion, consumer errors, oldest age | Scale workers if quota allows; pause producer, DLQ poison event, rate limit |
| Duplicate or out-of-order event | Ledger/index / external effect | Operation key, event sequence, producer timestamp | Idempotent commits, version check, reconciliation |
| Slow RAG | Vector/lexical index or DB connections | p95 query, filter cardinality, pool, ANN recall | Limit candidate count/hops, scale index, query optimize; degrade to authorized lexical |
| Stale index / ACL | Derived stores, affected tenant/doc | Compare source watermark/tombstones, access probe | Stop serving unsafe generation; replay, rebuild and atomically switch |
| Semantic cache leak | Cache namespace, possibly tenants | Cache hit trace, key and authorization version | Disable cache, invalidate affected namespace, preserve evidence, incident/privacy review |
| Graph fan-out explosion | Graph traversal / memory, noisy neighbor | Query plan, hop count, degree and timeout | Bound edges/hops, restrict labels, precompute or relational alternative |
| Unsafe generated SQL | Tool boundary / warehouse | AST validation, identity and query audit | Block tool, enforce read-only scope, investigate accesses |
| Tool/agent loop | Orchestrator node, budget or external effect | Trace plan version, step count, tool call IDs | Kill switch, terminate run, reconcile effect, patch contract |
| Model output regression | Model/prompt version | Golden tests, version and distribution | Roll back model/prompt/registry, canary test |
| GPU OOM / cold start | GPU worker, possibly entire model pool | Memory and queue, context/batch distribution | Cap context/batch, reserve warm pool, autoscale, supported quantization |
| DB connection exhaustion | Data service, gateway and workers | Pool metrics, idle transactions, locks | Connection pooling, cap worker concurrency, cancel safe queries |
| DNS / private endpoint outage | Private model/data path | DNS resolution, routes, endpoint status | Fix private DNS or routing; do not fall back to public if forbidden |
| Secrets/identity expiration | Service principal or workload | Auth errors, key expiry and policy changes | Refresh short-lived identity, rotate through approved process, test scopes |
| Logging outage | Observability and assurance | Evidence delivery lag, buffer occupancy | Bounded local buffer where approved; fail closed for evidence-critical actions |
| Regional disruption | Regional dependencies and state | Health checks, replication lag, provider status | Route to approved region, fence writers, verify RPO, restore |
| Suspected exfiltration | Tenant, tool, model or logs | Correlate data access, outbound, identities and approvals | Contain/revoke, preserve evidence, notify incident/privacy owner and follow obligations |

## Incident response sequence

1. Determine impact, severity and affected tenant/region/intent. Establish incident owner and timeline.
2. Stop propagation: circuit breaker, kill switch, drain/hold queue, disable compromised tool/cache, or revoke principal. Preserve authorized evidence without overcollecting raw personal data.
3. Identify last good version, source of truth, pending external side effects and retryability. Never replay a write whose outcome is unknown without reconciliation.
4. Restore minimally safe service; test authorization and integrity, not only availability.
5. Reconcile job state, object versions, vector/graph indices, cache invalidation and audit trail.
6. Document root cause, impact, remediation owner and prevention test. Follow legal/contractual notification process where applicable.

## Diagnostic command examples (read-only; replace placeholders)

```bash
# Kubernetes
kubectl get pods -n <namespace> -o wide
kubectl describe pod <pod> -n <namespace>
kubectl logs <pod> -n <namespace> --since=15m
kubectl get events -n <namespace> --sort-by=.lastTimestamp

# GCP
gcloud run services describe <service> --region=<region>
gcloud pubsub subscriptions describe <subscription>

# AWS
aws ecs describe-services --cluster <cluster> --services <service>
aws sqs get-queue-attributes --queue-url <url> --attribute-names All

# Azure
az containerapp show --name <app> --resource-group <rg>
az servicebus queue show --name <queue> --namespace-name <namespace> --resource-group <rg>
```

Commands require corresponding read permissions. Never paste access tokens, personal data or secrets into troubleshooting logs. Verify installed CLI syntax, subscription/project/account and region before use.

## Tabletop exercises

- Provider returns 429 while a queue drains; calculate remaining throughput and decide if a fallback is legal and compatible.
- Tenant deletes document while an answer sits in semantic cache; map all derived stores and prove deletion/access revocation.
- Model proposes an external write and worker times out after sending it; show reconciliation path and why retry is unsafe.
- Region goes down while database replication lags; calculate RPO and identify writer fencing decision.
