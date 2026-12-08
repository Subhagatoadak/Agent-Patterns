# 16 · Federated retrieval and knowledge forest — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![Federated retrieval and knowledge forest on Microsoft Azure](azure.svg)

## Scenario and design objective

Search isolated knowledge domains without centralizing raw data.

Fan out only to authorized domain endpoints; return citations and minimal approved context; retain domain-specific source versions and ACLs.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Front Door + WAF / API Management | INGRESS |
| Application runtime | Azure Container Apps | PROCESS |
| Policy decision service | Container Apps policy service (OPA / custom) | CONTROL |
| Tenant-aware retrieval fan-out | Container Apps federated query workers | PROCESS |
| Hybrid retrieval | Azure AI Search hybrid search | DATA |
| Knowledge graph | Cosmos DB for Apache Gremlin | DATA |
| Merge / deterministic reducer | Container Apps / Functions reducer | PROCESS |
| Managed model API | Azure OpenAI / Foundry model deployment | AI |
| Content / output validation | Azure AI Content Safety + schema validator | CONTROL |
| Evidence archive | Immutable Blob Storage + Activity Log | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Front Door + WAF / API Management → Azure Container Apps → Container Apps policy service (OPA / custom).
2. Container Apps policy service (OPA / custom) → Container Apps federated query workers.
3. Container Apps federated query workers → Azure AI Search hybrid search.
4. Container Apps federated query workers → Cosmos DB for Apache Gremlin.
5. Azure AI Search hybrid search → Container Apps / Functions reducer.
6. Cosmos DB for Apache Gremlin → Container Apps / Functions reducer.
7. Container Apps / Functions reducer → Azure OpenAI / Foundry model deployment → Azure AI Content Safety + schema validator → Web / mobile client.
8. Container Apps federated query workers → Immutable Blob Storage + Activity Log.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

Partial results, domain outage, uneven rank scales and transitive ACL leakage; enforce permissions within each domain and merge with coverage metadata.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Central index when sovereignty and access models permit; graph federation for linked domains; avoid raw replication by default.

## Capacity and cost

Measure per-domain latency, source coverage, cross-tenant negative tests, partial-response rate. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A02 — Baseline Foundry chat architecture](https://learn.microsoft.com/azure/architecture/ai-ml/architecture/baseline-openai-e2e-chat)
- [A09 — Agentic RAG architecture](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic)
- [A10 — Cosmos DB for Apache Gremlin](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/)
- [A11 — Cosmos DB vector database](https://learn.microsoft.com/en-us/azure/cosmos-db/vector-database)
- [A12 — Cosmos DB knowledge graph guidance](https://learn.microsoft.com/en-us/azure/cosmos-db/gen-ai/cosmos-ai-graph)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
