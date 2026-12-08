# 03 · Event-triggered file processing — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Event-triggered file processing on Amazon Web Services](aws.svg)

## Scenario and design objective

Summarize or classify an uploaded PDF or image asynchronously.

Carry object URI, generation/version, checksum and event ID; write status ledger with unique operation key before result commit.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| Object store | S3 | DATA |
| Event router | EventBridge | EVENT |
| Durable queue | SQS | EVENT |
| Event handler | Lambda | PROCESS |
| Document parsing | Textract + Lambda / ECS | PROCESS |
| Managed model API | Amazon Bedrock model invocation | AI |
| Content / output validation | Bedrock Guardrails + schema validator | CONTROL |
| Transactional ledger | RDS PostgreSQL / Aurora PostgreSQL | DATA |
| Dead-letter destination | SQS dead-letter queue | EVENT |
| Telemetry and alarms | CloudWatch / X-Ray + OpenTelemetry | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. S3 → EventBridge → SQS → Lambda → Textract + Lambda / ECS → Amazon Bedrock model invocation → Bedrock Guardrails + schema validator → S3.
2. Lambda → RDS PostgreSQL / Aurora PostgreSQL.
3. Lambda → SQS dead-letter queue.
4. Lambda → CloudWatch / X-Ray + OpenTelemetry.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

At-least-once deliveries, poison files, racing object versions, parser timeouts; quarantine and dead-letter only after bounded retries.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Use workflow engine for multi-step tasks; batch jobs for large files; avoid direct event-to-model without dedupe.

## Capacity and cost

Measure queue age, duplicate suppression, parse error rate, processing lag, DLQ size, cost/document. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W03 — Event-driven serverless AI](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/event-driven-architecture.html)
- [W04 — Multi-stage AI workflow](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/pattern-multi-stage-ai.html)
- [W01 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
