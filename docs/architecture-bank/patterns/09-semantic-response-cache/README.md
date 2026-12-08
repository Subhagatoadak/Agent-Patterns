# 09 · Semantic response cache

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Caching and latency optimization  
**Use case:** Reuse equivalent informational questions based on a similarity decision.

## Architecture intent

Search inside same authorization and knowledge version namespace; calibrate similarity threshold with negative examples and freshness checks.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → API ingress → Application runtime → Embedding model → Semantic response cache.
2. Semantic response cache → Application runtime.
3. Application runtime → Managed model API → Content / output validation → Application runtime.
4. Application runtime → Telemetry and alarms.
5. Application runtime → Result notification → User / client.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Semantic response cache | Memorystore + application ANN store | ElastiCache vector search (supported configuration) | Azure Managed Redis vector search / AI Search |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

## Gap analysis and failure modes

False matches and sensitive disclosure; reject cache candidates with policy mismatch; bypass on ambiguous or volatile questions.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Exact cache for sensitive data; cache retrieved document IDs rather than final generated text.

## NFR and verification plan

- Semantic precision at threshold, false-hit rate, cache coverage, cost reduction, p95.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/09-semantic-response-cache.md)
- [Incident location and blast-radius image](../../incidents/patterns/09-semantic-response-cache.svg)
