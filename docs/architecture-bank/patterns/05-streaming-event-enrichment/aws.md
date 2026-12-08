# 05 · Streaming event enrichment — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Streaming event enrichment on Amazon Web Services](aws.svg)

## Scenario and design objective

Enrich high-volume operational events with AI labels or anomaly explanations.

Window and aggregate before invoking model; use event-time watermark, bounded batches and schema evolution; checkpoint processing.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| Streaming log | Kinesis Data Streams / MSK | EVENT |
| Stream processor | Managed Service for Apache Flink | PROCESS |
| Durable queue | SQS | EVENT |
| Application runtime | ECS Fargate | PROCESS |
| Managed model API | Amazon Bedrock model invocation | AI |
| Content / output validation | Bedrock Guardrails + schema validator | CONTROL |
| Analytics lake / warehouse | S3 + Glue / Athena / Redshift | DATA |
| Dead-letter destination | SQS dead-letter queue | EVENT |
| Telemetry and alarms | CloudWatch / X-Ray + OpenTelemetry | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Kinesis Data Streams / MSK → Managed Service for Apache Flink → SQS → ECS Fargate → Amazon Bedrock model invocation → Bedrock Guardrails + schema validator → S3 + Glue / Athena / Redshift.
2. Managed Service for Apache Flink → S3 + Glue / Athena / Redshift.
3. ECS Fargate → SQS dead-letter queue.
4. ECS Fargate → CloudWatch / X-Ray + OpenTelemetry.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Late/out-of-order data, uncontrolled model spend, backpressure; throttle and preserve raw data for replay.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Rule-based enrichment first; invoke model only for uncertain records; use nightly batch for nonurgent workloads.

## Capacity and cost

Measure consumer lag, late-event rate, event throughput, per-event cost, model quota utilization. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W03 — Event-driven serverless AI](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/event-driven-architecture.html)
- [W04 — Multi-stage AI workflow](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/pattern-multi-stage-ai.html)
- [W01 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
