# 21 · Durable approval and saga workflow

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Agent orchestration and controlled execution  
**Use case:** Approve model-proposed external actions and compensate reversible steps.

## Architecture intent

Bind approval to exact action digest, target, requester and expiry; record approved immutable plan; idempotent action; compensation only where supported.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → Application runtime → Durable workflow.
2. Durable workflow → Managed model API.
3. Managed model API → Policy decision service → Human approval.
4. Human approval → Durable workflow.
5. Durable workflow → Registered tool adapter.
6. Registered tool adapter → Transactional ledger.
7. Durable workflow → Evidence archive.
8. Durable workflow → Result notification → User / client.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Human approval | Cloud Run approval app + Workflows callback | Approval app + Step Functions task token | Approval app + Durable Functions external event |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

## Gap analysis and failure modes

Approval stale or spoofed, partial external effects, uncertain commit, compensation failure; stop and reconcile rather than blind retry.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Read-only copilot when irreversible actions cannot be controlled; standard workflow instead of LLM if steps are known.

## NFR and verification plan

- Approval wait time, expired approvals, duplicate effects, compensation success, audit completeness.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/21-durable-approval-and-saga-workflow.md)
- [Incident location and blast-radius image](../../incidents/patterns/21-durable-approval-and-saga-workflow.svg)
