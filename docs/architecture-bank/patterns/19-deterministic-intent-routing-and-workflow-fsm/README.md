# 19 · Deterministic intent routing and workflow FSM

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Agent orchestration and controlled execution  
**Use case:** Govern a domain-specific multi-agent application with fixed contracts.

## Architecture intent

Lock intent, resolve active version, validate typed node input/output, enforce per-node timeout and budget; checkpoint state and reject ad hoc discovery.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → API ingress → Identity and authorization → Application runtime.
2. Application runtime → Versioned contract/agent registry.
3. Application runtime → Policy decision service → Durable workflow.
4. Durable workflow → Registered tool adapter.
5. Durable workflow → Managed model API.
6. Registered tool adapter → Evaluator / verifier.
7. Managed model API → Evaluator / verifier.
8. Evaluator / verifier → Content / output validation → User / client.
9. Durable workflow → Transactional ledger.
10. Durable workflow → Evidence archive.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | Cognito / enterprise OIDC + IAM | Microsoft Entra ID + RBAC |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

## Gap analysis and failure modes

Unknown intent, registry drift, partial side effects, bad schema, authorization revocation; fail closed or request clarification.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Router-only for single-node tasks; bounded planner for unknown decompositions after policy approval.

## NFR and verification plan

- Intent accuracy, schema failures, plan divergence, latency by node, cost per successful intent, kill-switch test.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/19-deterministic-intent-routing-and-workflow-fsm.md)
- [Incident location and blast-radius image](../../incidents/patterns/19-deterministic-intent-routing-and-workflow-fsm.svg)
