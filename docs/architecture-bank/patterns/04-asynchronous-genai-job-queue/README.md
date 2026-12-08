# 04 · Asynchronous GenAI job queue

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Event-driven & asynchronous workloads  
**Use case:** Accept a request immediately, process later, and expose job status.

## Architecture intent

Return 202 and job ID; lease jobs, heartbeat, enforce deadline and idempotent output; keep payloads in object store.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → API ingress → Application runtime → Transactional ledger.
2. Application runtime → Durable queue → Event handler → Managed model API → Content / output validation.
3. Content / output validation → Transactional ledger.
4. Content / output validation → Object store.
5. Event handler → Dead-letter destination.
6. Event handler → Result notification → User / client.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Event handler | Cloud Run functions | Lambda | Azure Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Object store | Cloud Storage | S3 | Blob Storage |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

## Gap analysis and failure modes

Worker crash after model call: duplicate spend possible; dedupe result and external side effects; cap retries.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Use durable workflow for branching; synchronous request for tiny predictable jobs.

## NFR and verification plan

- Backlog age, jobs/sec, utilization, retries per job, completion latency, job success.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/04-asynchronous-genai-job-queue.md)
- [Incident location and blast-radius image](../../incidents/patterns/04-asynchronous-genai-job-queue.svg)
