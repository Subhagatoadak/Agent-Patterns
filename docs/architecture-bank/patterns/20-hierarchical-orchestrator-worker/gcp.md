# 20 · Hierarchical orchestrator-worker — Google Cloud

[Pattern overview](README.md) · [SVG file](gcp.svg) · [Knowledge bank](../../README.md)

![Hierarchical orchestrator-worker on Google Cloud](gcp.svg)

## Scenario and design objective

Divide complex research or processing into bounded parallel subtasks.

Planner emits typed DAG with dependencies; dispatch named workers with scoped identity; reducer evaluates partial results before answer.

## Component inventory

| Logical responsibility | Selected Google Cloud option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| Application runtime | Cloud Run | PROCESS |
| Durable workflow | Workflows | PROCESS |
| Durable queue | Pub/Sub subscription | EVENT |
| Registered tool adapter | Private Cloud Run service | PROCESS |
| Managed model API | Gemini on Google Cloud AI platform | AI |
| Merge / deterministic reducer | Cloud Run reducer | PROCESS |
| Evaluator / verifier | Cloud Run + approved model endpoint | CONTROL |
| Content / output validation | Model safety filters + application validator | CONTROL |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | DATA |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Cloud Run → Workflows.
2. Workflows → Pub/Sub subscription → Private Cloud Run service.
3. Workflows → Pub/Sub subscription → Cloud Run.
4. Private Cloud Run service → Gemini on Google Cloud AI platform.
5. Private Cloud Run service → Cloud Run reducer.
6. Gemini on Google Cloud AI platform → Cloud Run reducer.
7. Cloud Run reducer → Cloud Run + approved model endpoint → Model safety filters + application validator → Web / mobile client.
8. Workflows → Cloud SQL PostgreSQL / AlloyDB.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM service accounts / Workload Identity Federation; private service connectivity and Cloud DNS; Cloud Logging/Monitoring.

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

- [G09 — Agentic AI architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components)
- [G13 — Single-agent ADK and Cloud Run](https://docs.cloud.google.com/architecture/single-agent-ai-system-adk-cloud-run)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
