# 10 · Prompt-prefix / context caching — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Prompt-prefix / context caching on Amazon Web Services](aws.svg)

## Scenario and design objective

Reuse repeated long stable instructions or documents across model calls.

Track provider cache handles or eligible stable prefix fingerprints; separate tenant/session scopes; model-specific minimums, TTL and billing vary.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| Application runtime | ECS Fargate | PROCESS |
| Policy decision service | ECS/Lambda policy service (OPA / custom) | CONTROL |
| Managed model API | Amazon Bedrock model invocation | AI |
| Exact cache | ElastiCache (Valkey / Redis OSS) | DATA |
| Telemetry and alarms | CloudWatch / X-Ray + OpenTelemetry | EVIDENCE |
| Result notification | SNS / API Gateway WebSocket | EVENT |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → ECS Fargate → ECS/Lambda policy service (OPA / custom) → Amazon Bedrock model invocation.
2. ECS Fargate → ElastiCache (Valkey / Redis OSS).
3. ECS Fargate → CloudWatch / X-Ray + OpenTelemetry.
4. ECS Fargate → SNS / API Gateway WebSocket → Web / mobile client.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Cache misses after prompt/version changes, expired handles, privacy risks; invalidate or bypass safely, compare billing telemetry.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** App response cache is different; self-hosted KV/prefix caching is runtime-local and has separate isolation constraints.

## Capacity and cost

Measure cached input tokens, creation/read cost, hit ratio, TTFT, expired-cache error rate. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W05 — Bedrock prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html)
- [W06 — ElastiCache semantic caching architecture](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/semantic-caching-architecture.html)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
