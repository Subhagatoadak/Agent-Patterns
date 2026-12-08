# 28 · LLMOps release and evaluation pipeline — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![LLMOps release and evaluation pipeline on Microsoft Azure](azure.svg)

## Scenario and design objective

Promote prompts, models, retrieval indexes and agents through controlled stages.

Version model, prompt, dataset, tool and index together; offline golden sets + adversarial cases; shadow/canary and rollback on predeclared thresholds.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| Delivery pipeline | Azure Pipelines / GitHub Actions | CONTROL |
| Versioned artifacts | Container Registry + Blob Storage | DATA |
| Training / fine-tuning | Azure ML jobs / supported Foundry fine-tuning | AI |
| Evaluator / verifier | Container Apps + approved model deployment | CONTROL |
| Human approval | Approval app + Durable Functions external event | CONTROL |
| Versioned contract/agent registry | Azure PostgreSQL + Container Registry | CONTROL |
| Application runtime | Azure Container Apps | PROCESS |
| Telemetry and alarms | Azure Monitor / App Insights + OpenTelemetry | EVIDENCE |
| Analytics lake / warehouse | ADLS + Fabric / Synapse | DATA |
| Evidence archive | Immutable Blob Storage + Activity Log | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Azure Pipelines / GitHub Actions → Container Registry + Blob Storage → Azure ML jobs / supported Foundry fine-tuning.
2. Azure ML jobs / supported Foundry fine-tuning → Container Registry + Blob Storage.
3. Container Registry + Blob Storage → Container Apps + approved model deployment.
4. Container Apps + approved model deployment → Approval app + Durable Functions external event.
5. Approval app + Durable Functions external event → Azure PostgreSQL + Container Registry.
6. Azure PostgreSQL + Container Registry → Azure Container Apps.
7. Azure Container Apps → Azure Monitor / App Insights + OpenTelemetry.
8. Azure Monitor / App Insights + OpenTelemetry → ADLS + Fabric / Synapse.
9. Container Apps + approved model deployment → Immutable Blob Storage + Activity Log.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

Benchmark leakage, prompt regression, evaluation nondeterminism, schema drift; pin seeds where possible and compare distributions.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Prompt-only release without tuning; managed model evaluation; blue/green where canary cannot isolate data effects.

## Capacity and cost

Measure regression delta, policy test pass, rollout error budget, rollback time, quality/cost. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A01 — Azure AI workload architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern)
- [A03 — Azure AI landing zone chat architecture](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/azure-openai-baseline-landing-zone)
- [A07 — AI gateway capabilities in API Management](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities)
- [A08 — Gateway in front of model deployments](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend)
- [A14 — Multitenancy and Foundry models](https://learn.microsoft.com/azure/architecture/guide/multitenant/service/openai)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
