# 32 · High-throughput compound AI system

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Enterprise platform & operations  
**Use case:** Combine retrieval, specialized models and deterministic processing under explicit latency budgets.

## Architecture intent

Separate scaling domains; parallelize independent calls; allocate deadlines across critical path; return partial results with evidence coverage when allowed.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → API ingress → Application runtime → Durable workflow.
2. Durable workflow → Hybrid retrieval.
3. Durable workflow → Registered tool adapter.
4. Durable workflow → Managed model API.
5. Hybrid retrieval → Merge / deterministic reducer.
6. Registered tool adapter → Merge / deterministic reducer.
7. Managed model API → Merge / deterministic reducer.
8. Merge / deterministic reducer → Evaluator / verifier → Content / output validation → User / client.
9. Durable workflow → Exact cache.
10. Durable workflow → Telemetry and alarms.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Hybrid retrieval | AlloyDB pgvector + text search or Vector Search + text retriever | OpenSearch lexical + vector search | Azure AI Search hybrid search |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Merge / deterministic reducer | Cloud Run reducer | ECS/Lambda reducer | Container Apps / Functions reducer |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

## Gap analysis and failure modes

Cross-service timeouts, fanout amplification, cascading retries, inconsistent versions; propagate deadlines, bulkheads and per-node circuit breakers.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Monolithic small service for early proof-of-concept; precomputed features when online generation is unnecessary.

## NFR and verification plan

- P95/P99 critical path, dependency error budgets, throughput, cache hit, cost per successful outcome.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/32-high-throughput-compound-ai-system.md)
- [Incident location and blast-radius image](../../incidents/patterns/32-high-throughput-compound-ai-system.svg)
