# 19 · Deterministic intent routing and workflow FSM — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![Deterministic intent routing and workflow FSM on Microsoft Azure](azure.svg)

## Scenario and design objective

Govern a domain-specific multi-agent application with fixed contracts.

Lock intent, resolve active version, validate typed node input/output, enforce per-node timeout and budget; checkpoint state and reject ad hoc discovery.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Front Door + WAF / API Management | INGRESS |
| Identity and authorization | Microsoft Entra ID + RBAC | INGRESS |
| Application runtime | Azure Container Apps | PROCESS |
| Versioned contract/agent registry | Azure PostgreSQL + Container Registry | CONTROL |
| Policy decision service | Container Apps policy service (OPA / custom) | CONTROL |
| Durable workflow | Durable Functions | PROCESS |
| Registered tool adapter | Private Container Apps adapter | PROCESS |
| Managed model API | Azure OpenAI / Foundry model deployment | AI |
| Evaluator / verifier | Container Apps + approved model deployment | CONTROL |
| Content / output validation | Azure AI Content Safety + schema validator | CONTROL |
| Transactional ledger | Azure Database for PostgreSQL | DATA |
| Evidence archive | Immutable Blob Storage + Activity Log | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Front Door + WAF / API Management → Microsoft Entra ID + RBAC → Azure Container Apps.
2. Azure Container Apps → Azure PostgreSQL + Container Registry.
3. Azure Container Apps → Container Apps policy service (OPA / custom) → Durable Functions.
4. Durable Functions → Private Container Apps adapter.
5. Durable Functions → Azure OpenAI / Foundry model deployment.
6. Private Container Apps adapter → Container Apps + approved model deployment.
7. Azure OpenAI / Foundry model deployment → Container Apps + approved model deployment.
8. Container Apps + approved model deployment → Azure AI Content Safety + schema validator → Web / mobile client.
9. Durable Functions → Azure Database for PostgreSQL.
10. Durable Functions → Immutable Blob Storage + Activity Log.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

Unknown intent, registry drift, partial side effects, bad schema, authorization revocation; fail closed or request clarification.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Router-only for single-node tasks; bounded planner for unknown decompositions after policy approval.

## Capacity and cost

Measure intent accuracy, schema failures, plan divergence, latency by node, cost per successful intent, kill-switch test. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A01 — Azure AI workload architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern)
- [A09 — Agentic RAG architecture](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
