# 06 · Scheduled batch inference

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Event-driven & asynchronous workloads  
**Use case:** Nightly summarization of millions of records without stressing online endpoint quotas.

## Architecture intent

Snapshot source and manifest; shard, checkpoint and record per-item progress; prefer provider-supported batch inference where suitable.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. Schedule → Durable workflow → Analytics lake / warehouse.
2. Durable workflow → Durable queue → Indexing worker → Managed model API.
3. Indexing worker → Object store.
4. Indexing worker → Transactional ledger.
5. Indexing worker → Dead-letter destination.
6. Durable workflow → Telemetry and alarms.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| Schedule | Cloud Scheduler | EventBridge Scheduler | Functions timer |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Object store | Cloud Storage | S3 | Blob Storage |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

## Gap analysis and failure modes

Partial failures, excessive retries, dataset drift; re-run failed shards only and reconcile expected results.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Managed offline batch API for compatible models; stream incremental updates instead of full rescans.

## NFR and verification plan

- Batch window duration, item completion %, throughput, token cost/item, missing rows.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/06-scheduled-batch-inference.md)
- [Incident location and blast-radius image](../../incidents/patterns/06-scheduled-batch-inference.svg)
