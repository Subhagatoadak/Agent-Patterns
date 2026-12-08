# 09 · Semantic response cache — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![Semantic response cache on Microsoft Azure](azure.svg)

## Scenario and design objective

Reuse equivalent informational questions based on a similarity decision.

Search inside same authorization and knowledge version namespace; calibrate similarity threshold with negative examples and freshness checks.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Front Door + WAF / API Management | INGRESS |
| Application runtime | Azure Container Apps | PROCESS |
| Embedding model | Azure OpenAI embeddings | AI |
| Semantic response cache | Azure Managed Redis vector search / AI Search | DATA |
| Managed model API | Azure OpenAI / Foundry model deployment | AI |
| Content / output validation | Azure AI Content Safety + schema validator | CONTROL |
| Telemetry and alarms | Azure Monitor / App Insights + OpenTelemetry | EVIDENCE |
| Result notification | Event Grid / Web PubSub | EVENT |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Front Door + WAF / API Management → Azure Container Apps → Azure OpenAI embeddings → Azure Managed Redis vector search / AI Search.
2. Azure Managed Redis vector search / AI Search → Azure Container Apps.
3. Azure Container Apps → Azure OpenAI / Foundry model deployment → Azure AI Content Safety + schema validator → Azure Container Apps.
4. Azure Container Apps → Azure Monitor / App Insights + OpenTelemetry.
5. Azure Container Apps → Event Grid / Web PubSub → Web / mobile client.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

False matches and sensitive disclosure; reject cache candidates with policy mismatch; bypass on ambiguous or volatile questions.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Exact cache for sensitive data; cache retrieved document IDs rather than final generated text.

## Capacity and cost

Measure semantic precision at threshold, false-hit rate, cache coverage, cost reduction, p95. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A07 — AI gateway capabilities in API Management](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities)
- [A08 — Gateway in front of model deployments](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
