# 27 · Self-hosted GPU inference on Kubernetes — Microsoft Azure

[Pattern overview](README.md) · [SVG file](azure.svg) · [Knowledge bank](../../README.md)

![Self-hosted GPU inference on Kubernetes on Microsoft Azure](azure.svg)

## Scenario and design objective

Serve open-weight models in owned infrastructure for control and tuning.

Pin model weights, license, image and hardware; dynamic batching, KV-cache and token-aware autoscaling; separate CPU gateway and GPU pools.

## Component inventory

| Logical responsibility | Selected Microsoft Azure option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Front Door + WAF / API Management | INGRESS |
| Inference routing | AKS ingress + inference scheduler | INGRESS |
| Owned inference runtime | AKS GPU node pools + vLLM / Triton | AI |
| Versioned artifacts | Container Registry + Blob Storage | DATA |
| Telemetry and alarms | Azure Monitor / App Insights + OpenTelemetry | EVIDENCE |
| Content / output validation | Azure AI Content Safety + schema validator | CONTROL |
| Policy decision service | Container Apps policy service (OPA / custom) | CONTROL |
| Object store | Blob Storage | DATA |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Front Door + WAF / API Management → AKS ingress + inference scheduler → AKS GPU node pools + vLLM / Triton.
2. Container Registry + Blob Storage → AKS GPU node pools + vLLM / Triton.
3. AKS GPU node pools + vLLM / Triton → Azure Monitor / App Insights + OpenTelemetry.
4. AKS GPU node pools + vLLM / Triton → Azure AI Content Safety + schema validator → Web / mobile client.
5. AKS ingress + inference scheduler → Container Apps policy service (OPA / custom).
6. AKS GPU node pools + vLLM / Triton → Blob Storage.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** Entra ID managed identities and RBAC; Private Link, VNet integration and private DNS; Azure Monitor/App Insights.

## Gaps, blast radius and operational response

OOM, cold start, eviction, GPU starvation and queue buildup; set max context, admission control, warm capacity and model rollback.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Managed APIs for variable demand; managed dedicated model endpoints for operational simplicity; quantization after quality test.

## Capacity and cost

Measure tTFT, tokens/sec/GPU, GPU memory, request queue wait, p99, cost/1k tokens. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [A01 — Azure AI workload architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern)
- [A03 — Azure AI landing zone chat architecture](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/azure-openai-baseline-landing-zone)
- [A07 — AI gateway capabilities in API Management](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities)
- [A08 — Gateway in front of model deployments](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend)
- [A14 — Multitenancy and Foundry models](https://learn.microsoft.com/azure/architecture/guide/multitenant/service/openai)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
