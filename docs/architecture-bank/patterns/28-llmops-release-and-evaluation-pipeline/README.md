# 28 · LLMOps release and evaluation pipeline

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Enterprise platform & operations  
**Use case:** Promote prompts, models, retrieval indexes and agents through controlled stages.

## Architecture intent

Version model, prompt, dataset, tool and index together; offline golden sets + adversarial cases; shadow/canary and rollback on predeclared thresholds.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. Delivery pipeline → Versioned artifacts → Training / fine-tuning.
2. Training / fine-tuning → Versioned artifacts.
3. Versioned artifacts → Evaluator / verifier.
4. Evaluator / verifier → Human approval.
5. Human approval → Versioned contract/agent registry.
6. Versioned contract/agent registry → Application runtime.
7. Application runtime → Telemetry and alarms.
8. Telemetry and alarms → Analytics lake / warehouse.
9. Evaluator / verifier → Evidence archive.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| Delivery pipeline | Cloud Build / Cloud Deploy / GitHub Actions | CodeBuild / CodePipeline / GitHub Actions | Azure Pipelines / GitHub Actions |
| Versioned artifacts | Artifact Registry + Cloud Storage | ECR + S3 | Container Registry + Blob Storage |
| Training / fine-tuning | Vertex AI custom training / supported tuning | SageMaker AI training / supported Bedrock customization | Azure ML jobs / supported Foundry fine-tuning |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Human approval | Cloud Run approval app + Workflows callback | Approval app + Step Functions task token | Approval app + Durable Functions external event |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

## Gap analysis and failure modes

Benchmark leakage, prompt regression, evaluation nondeterminism, schema drift; pin seeds where possible and compare distributions.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Prompt-only release without tuning; managed model evaluation; blue/green where canary cannot isolate data effects.

## NFR and verification plan

- Regression delta, policy test pass, rollout error budget, rollback time, quality/cost.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/28-llmops-release-and-evaluation-pipeline.md)
- [Incident location and blast-radius image](../../incidents/patterns/28-llmops-release-and-evaluation-pipeline.svg)
