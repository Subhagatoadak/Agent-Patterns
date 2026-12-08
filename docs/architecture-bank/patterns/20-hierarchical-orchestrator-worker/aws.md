# 20 · Hierarchical orchestrator-worker — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Hierarchical orchestrator-worker on Amazon Web Services](aws.svg)

## Scenario and design objective

Divide complex research or processing into bounded parallel subtasks.

Planner emits typed DAG with dependencies; dispatch named workers with scoped identity; reducer evaluates partial results before answer.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| Application runtime | ECS Fargate | PROCESS |
| Durable workflow | Step Functions Standard | PROCESS |
| Durable queue | SQS | EVENT |
| Registered tool adapter | Private ECS/Lambda adapter | PROCESS |
| Managed model API | Amazon Bedrock model invocation | AI |
| Merge / deterministic reducer | ECS/Lambda reducer | PROCESS |
| Evaluator / verifier | ECS/Lambda + approved Bedrock model | CONTROL |
| Content / output validation | Bedrock Guardrails + schema validator | CONTROL |
| Transactional ledger | RDS PostgreSQL / Aurora PostgreSQL | DATA |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → ECS Fargate → Step Functions Standard.
2. Step Functions Standard → SQS → Private ECS/Lambda adapter.
3. Step Functions Standard → SQS → ECS Fargate.
4. Private ECS/Lambda adapter → Amazon Bedrock model invocation.
5. Private ECS/Lambda adapter → ECS/Lambda reducer.
6. Amazon Bedrock model invocation → ECS/Lambda reducer.
7. ECS/Lambda reducer → ECS/Lambda + approved Bedrock model → Bedrock Guardrails + schema validator → Web / mobile client.
8. Step Functions Standard → RDS PostgreSQL / Aurora PostgreSQL.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Runaway fanout, worker timeout, inconsistent outputs, duplicated writes; cap concurrency, use stable work IDs.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Sequential workflow for small tasks; deterministic graph for stable processes; avoid swarms when traceability is critical.

## Capacity and cost

Measure critical-path latency, fanout count, worker utilization, merge accuracy, cost/task. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W09 — Designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html)
- [W10 — Enterprise agentic AI architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/govern-architect-agentic-ai/enterprise-architecture.html)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
