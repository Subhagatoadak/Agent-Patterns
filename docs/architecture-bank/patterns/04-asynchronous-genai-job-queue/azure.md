# 04 · Asynchronous GenAI job queue — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![Asynchronous GenAI job queue on Microsoft Azure](azure.svg)

## Scenario and design objective

Accept a request immediately, process later, and expose job status.

Return 202 and job ID; lease jobs, heartbeat, enforce deadline and idempotent output; keep payloads in object store.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Front Door + WAF / API Management | INGRESS |
| Application runtime | Azure Container Apps | PROCESS |
| Transactional ledger | Azure Database for PostgreSQL | DATA |
| Durable queue | Service Bus queue | EVENT |
| Event handler | Azure Functions | PROCESS |
| Managed model API | Azure OpenAI / Foundry model deployment | AI |
| Content / output validation | Azure AI Content Safety + schema validator | CONTROL |
| Object store | Blob Storage | DATA |
| Dead-letter destination | Service Bus DLQ | EVENT |
| Result notification | Event Grid / Web PubSub | EVENT |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Front Door + WAF / API Management → Azure Container Apps → Azure Database for PostgreSQL.
2. Azure Container Apps → Service Bus queue → Azure Functions → Azure OpenAI / Foundry model deployment → Azure AI Content Safety + schema validator.
3. Azure AI Content Safety + schema validator → Azure Database for PostgreSQL.
4. Azure AI Content Safety + schema validator → Blob Storage.
5. Azure Functions → Service Bus DLQ.
6. Azure Functions → Event Grid / Web PubSub → Web / mobile client.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

Worker crash after model call: duplicate spend possible; dedupe result and external side effects; cap retries.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Use durable workflow for branching; synchronous request for tiny predictable jobs.

## Capacity and cost

Measure backlog age, jobs/sec, utilization, retries per job, completion latency, job success. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A04 — Event-driven architecture style](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven)
- [A05 — Service Bus Well-Architected guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-service-bus)
- [A06 — Event Grid Well-Architected guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-grid)
- [A13 — Choose stream processing technology](https://learn.microsoft.com/en-us/azure/architecture/data-guide/technology-choices/stream-processing)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
