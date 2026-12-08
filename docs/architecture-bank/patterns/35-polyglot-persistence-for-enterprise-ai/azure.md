# 35 · Polyglot persistence for enterprise AI — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![Polyglot persistence for enterprise AI on Microsoft Azure](azure.svg)

## Scenario and design objective

Use relational, document, object, cache, vector and graph stores for distinct responsibilities.

Relational authority for transactions; object for immutable inputs; derived vector/graph indexes with versioned IDs; no distributed transaction across derived indexes.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| Application runtime | Azure Container Apps | PROCESS |
| Transactional ledger | Azure Database for PostgreSQL | DATA |
| Document / state store | Cosmos DB for NoSQL | DATA |
| Object store | Blob Storage | DATA |
| Exact cache | Azure Managed Redis | DATA |
| Change data capture | Debezium / outbox relay + Event Hubs | EVENT |
| Indexing worker | Container Apps jobs / Functions | PROCESS |
| Vector search index | Azure AI Search vector index | DATA |
| Knowledge graph | Cosmos DB for Apache Gremlin | DATA |
| Managed model API | Azure OpenAI / Foundry model deployment | AI |
| Content / output validation | Azure AI Content Safety + schema validator | CONTROL |
| Evidence archive | Immutable Blob Storage + Activity Log | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Azure Container Apps → Azure Database for PostgreSQL.
2. Azure Container Apps → Cosmos DB for NoSQL.
3. Azure Container Apps → Blob Storage.
4. Azure Container Apps → Azure Managed Redis.
5. Azure Database for PostgreSQL → Debezium / outbox relay + Event Hubs → Container Apps jobs / Functions.
6. Blob Storage → Container Apps jobs / Functions.
7. Container Apps jobs / Functions → Azure AI Search vector index.
8. Container Apps jobs / Functions → Cosmos DB for Apache Gremlin.
9. Azure Container Apps → Azure AI Search vector index.
10. Azure Container Apps → Cosmos DB for Apache Gremlin.
11. Azure Container Apps → Azure OpenAI / Foundry model deployment → Azure AI Content Safety + schema validator → Web / mobile client.
12. Azure Container Apps → Immutable Blob Storage + Activity Log.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

Dual-write divergence, duplicate records, stale cache and deletion gaps; outbox/CDC, idempotency, reconciliation, source-of-truth rules.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Single PostgreSQL + pgvector for moderate workloads; introduce separate graph/document stores only for access patterns.

## Capacity and cost

Measure cross-store reconciliation lag, backup restore test, referential consistency, per-store latency, deletion verification. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A10 — Cosmos DB for Apache Gremlin](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/)
- [A11 — Cosmos DB vector database](https://learn.microsoft.com/en-us/azure/cosmos-db/vector-database)
- [A12 — Cosmos DB knowledge graph guidance](https://learn.microsoft.com/en-us/azure/cosmos-db/gen-ai/cosmos-ai-graph)
- [A04 — Event-driven architecture style](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
