# 23 · Reflection, evaluator and consensus

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Agent orchestration and controlled execution  
**Use case:** Improve verifiable outputs using independent evaluation and bounded revision.

## Architecture intent

Define measurable rubric and hard constraints; cap attempts; require external check for objective facts; abstain if uncertain.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → Application runtime → Managed model API.
2. Managed model API → Evaluator / verifier.
3. Evaluator / verifier → Durable workflow.
4. Durable workflow → Secondary model endpoint.
5. Secondary model endpoint → Evaluator / verifier.
6. Evaluator / verifier → Content / output validation → User / client.
7. Durable workflow → Transactional ledger.
8. Application runtime → Telemetry and alarms.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Secondary model endpoint | Second eligible Gemini/model deployment | Alternate Bedrock model / regional endpoint | Alternate Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

## Gap analysis and failure modes

Correlated model errors, evaluator bias, revision loop and excess cost; evaluate on gold cases and enforce fixed budget.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Deterministic validators for factual/schema constraints; single model when quality gain is not significant.

## NFR and verification plan

- Quality uplift over baseline, false accept/reject, cost/quality tradeoff, number of revisions.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/23-reflection-evaluator-and-consensus.md)
- [Incident location and blast-radius image](../../incidents/patterns/23-reflection-evaluator-and-consensus.svg)
