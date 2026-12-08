# 32 · High-throughput compound AI system — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![High-throughput compound AI system on Microsoft Azure](azure.svg)

## Scenario and design objective

Combine retrieval, specialized models and deterministic processing under explicit latency budgets.

Separate scaling domains; parallelize independent calls; allocate deadlines across critical path; return partial results with evidence coverage when allowed.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Front Door + WAF / API Management | INGRESS |
| Application runtime | Azure Container Apps | PROCESS |
| Durable workflow | Durable Functions | PROCESS |
| Hybrid retrieval | Azure AI Search hybrid search | DATA |
| Registered tool adapter | Private Container Apps adapter | PROCESS |
| Managed model API | Azure OpenAI / Foundry model deployment | AI |
| Merge / deterministic reducer | Container Apps / Functions reducer | PROCESS |
| Evaluator / verifier | Container Apps + approved model deployment | CONTROL |
| Content / output validation | Azure AI Content Safety + schema validator | CONTROL |
| Exact cache | Azure Managed Redis | DATA |
| Telemetry and alarms | Azure Monitor / App Insights + OpenTelemetry | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Front Door + WAF / API Management → Azure Container Apps → Durable Functions.
2. Durable Functions → Azure AI Search hybrid search.
3. Durable Functions → Private Container Apps adapter.
4. Durable Functions → Azure OpenAI / Foundry model deployment.
5. Azure AI Search hybrid search → Container Apps / Functions reducer.
6. Private Container Apps adapter → Container Apps / Functions reducer.
7. Azure OpenAI / Foundry model deployment → Container Apps / Functions reducer.
8. Container Apps / Functions reducer → Container Apps + approved model deployment → Azure AI Content Safety + schema validator → Web / mobile client.
9. Durable Functions → Azure Managed Redis.
10. Durable Functions → Azure Monitor / App Insights + OpenTelemetry.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

Cross-service timeouts, fanout amplification, cascading retries, inconsistent versions; propagate deadlines, bulkheads and per-node circuit breakers.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Monolithic small service for early proof-of-concept; precomputed features when online generation is unnecessary.

## Capacity and cost

Measure p95/P99 critical path, dependency error budgets, throughput, cache hit, cost per successful outcome. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A01 — Azure AI workload architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern)
- [A03 — Azure AI landing zone chat architecture](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/azure-openai-baseline-landing-zone)
- [A07 — AI gateway capabilities in API Management](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities)
- [A08 — Gateway in front of model deployments](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend)
- [A14 — Multitenancy and Foundry models](https://learn.microsoft.com/azure/architecture/guide/multitenant/service/openai)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
