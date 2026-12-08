# 34 · Model fine-tuning and deployment

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Enterprise platform & operations  
**Use case:** Adapt models using curated data only after prompting and retrieval baselines.

## Architecture intent

Version consented dataset, train/validation/test split, base weights and hyperparameters; compare against unmodified model, deploy signed artifact through canary.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. Object store → Data catalog and lineage → Training / fine-tuning.
2. Training / fine-tuning → Versioned artifacts → Evaluator / verifier.
3. Evaluator / verifier → Human approval → Versioned contract/agent registry.
4. Versioned contract/agent registry → Managed model API.
5. Versioned contract/agent registry → Owned inference runtime.
6. Managed model API → Telemetry and alarms.
7. Owned inference runtime → Telemetry and alarms.
8. Evaluator / verifier → Evidence archive.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Data catalog and lineage | Dataplex Universal Catalog | Glue Data Catalog / DataZone | Microsoft Purview |
| Training / fine-tuning | Vertex AI custom training / supported tuning | SageMaker AI training / supported Bedrock customization | Azure ML jobs / supported Foundry fine-tuning |
| Versioned artifacts | Artifact Registry + Cloud Storage | ECR + S3 | Container Registry + Blob Storage |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Human approval | Cloud Run approval app + Workflows callback | Approval app + Step Functions task token | Approval app + Durable Functions external event |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Owned inference runtime | GKE GPU node pools + vLLM / Triton | EKS GPU node groups + vLLM / Triton | AKS GPU node pools + vLLM / Triton |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

## Gap analysis and failure modes

Training leakage, memorization, catastrophic forgetting, licensing and incompatibility; red-team memorization and rollback to baseline.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** RAG for changing facts; few-shot prompt for behavior; distillation/LoRA for specialized serving if supported.

## NFR and verification plan

- Quality vs baseline, train/eval gap, safety regressions, per-token serving cost.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/34-model-fine-tuning-and-deployment.md)
- [Incident location and blast-radius image](../../incidents/patterns/34-model-fine-tuning-and-deployment.svg)
