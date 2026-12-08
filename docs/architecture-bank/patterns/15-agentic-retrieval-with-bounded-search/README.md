# 15 · Agentic retrieval with bounded search

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Retrieval and knowledge graphs  
**Use case:** Investigate difficult multi-hop questions without unrestricted autonomous loops.

## Architecture intent

Persist a plan contract, explicit retrieval budget, allowed tools, maximum steps and stop condition; validate evidence before synthesis.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → API ingress → Application runtime → Durable workflow.
2. Durable workflow → Policy decision service.
3. Durable workflow → Registered tool adapter.
4. Registered tool adapter → Hybrid retrieval.
5. Registered tool adapter → Knowledge graph.
6. Registered tool adapter → Durable workflow.
7. Durable workflow → Managed model API → Evaluator / verifier.
8. Evaluator / verifier → Content / output validation → User / client.
9. Durable workflow → Transactional ledger.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Hybrid retrieval | AlloyDB pgvector + text search or Vector Search + text retriever | OpenSearch lexical + vector search | Azure AI Search hybrid search |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |

## Gap analysis and failure modes

Infinite loops, prompt injection, expensive exploration and stale permissions; reject unregistered calls; return partial evidence on budget exhaustion.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Fixed hybrid RAG for simple questions; precompiled query templates for high-risk domains.

## NFR and verification plan

- Tool-call count, plan violations, evidence sufficiency, groundedness, p95 completion and cost.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/15-agentic-retrieval-with-bounded-search.md)
- [Incident location and blast-radius image](../../incidents/patterns/15-agentic-retrieval-with-bounded-search.svg)
