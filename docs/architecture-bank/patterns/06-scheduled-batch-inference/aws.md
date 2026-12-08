# 06 · Scheduled batch inference — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Scheduled batch inference on Amazon Web Services](aws.svg)

## Scenario and design objective

Nightly summarization of millions of records without stressing online endpoint quotas.

Snapshot source and manifest; shard, checkpoint and record per-item progress; prefer provider-supported batch inference where suitable.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| Schedule | EventBridge Scheduler | EVENT |
| Durable workflow | Step Functions Standard | PROCESS |
| Analytics lake / warehouse | S3 + Glue / Athena / Redshift | DATA |
| Durable queue | SQS | EVENT |
| Indexing worker | ECS tasks / Lambda | PROCESS |
| Managed model API | Amazon Bedrock model invocation | AI |
| Object store | S3 | DATA |
| Transactional ledger | RDS PostgreSQL / Aurora PostgreSQL | DATA |
| Dead-letter destination | SQS dead-letter queue | EVENT |
| Telemetry and alarms | CloudWatch / X-Ray + OpenTelemetry | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. EventBridge Scheduler → Step Functions Standard → S3 + Glue / Athena / Redshift.
2. Step Functions Standard → SQS → ECS tasks / Lambda → Amazon Bedrock model invocation.
3. ECS tasks / Lambda → S3.
4. ECS tasks / Lambda → RDS PostgreSQL / Aurora PostgreSQL.
5. ECS tasks / Lambda → SQS dead-letter queue.
6. Step Functions Standard → CloudWatch / X-Ray + OpenTelemetry.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Partial failures, excessive retries, dataset drift; re-run failed shards only and reconcile expected results.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Managed offline batch API for compatible models; stream incremental updates instead of full rescans.

## Capacity and cost

Measure batch window duration, item completion %, throughput, token cost/item, missing rows. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W03 — Event-driven serverless AI](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/event-driven-architecture.html)
- [W04 — Multi-stage AI workflow](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/pattern-multi-stage-ai.html)
- [W01 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
