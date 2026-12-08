# 21 · Durable approval and saga workflow — Google Cloud

[Pattern overview](README.md) · [SVG file](gcp.svg) · [Knowledge bank](../../README.md)

![Durable approval and saga workflow on Google Cloud](gcp.svg)

## Scenario and design objective

Approve model-proposed external actions and compensate reversible steps.

Bind approval to exact action digest, target, requester and expiry; record approved immutable plan; idempotent action; compensation only where supported.

## Component inventory

| Logical responsibility | Selected Google Cloud option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| Application runtime | Cloud Run | PROCESS |
| Durable workflow | Workflows | PROCESS |
| Managed model API | Gemini on Google Cloud AI platform | AI |
| Policy decision service | Cloud Run policy service (OPA / custom) | CONTROL |
| Human approval | Cloud Run approval app + Workflows callback | CONTROL |
| Registered tool adapter | Private Cloud Run service | PROCESS |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | DATA |
| Evidence archive | Cloud Storage retention policy + audit logs | EVIDENCE |
| Result notification | Cloud Run webhook / Pub/Sub | EVENT |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Cloud Run → Workflows.
2. Workflows → Gemini on Google Cloud AI platform.
3. Gemini on Google Cloud AI platform → Cloud Run policy service (OPA / custom) → Cloud Run approval app + Workflows callback.
4. Cloud Run approval app + Workflows callback → Workflows.
5. Workflows → Private Cloud Run service.
6. Private Cloud Run service → Cloud SQL PostgreSQL / AlloyDB.
7. Workflows → Cloud Storage retention policy + audit logs.
8. Workflows → Cloud Run webhook / Pub/Sub → Web / mobile client.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM service accounts / Workload Identity Federation; private service connectivity and Cloud DNS; Cloud Logging/Monitoring.

## Gaps, blast radius and operational response

Approval stale or spoofed, partial external effects, uncertain commit, compensation failure; stop and reconcile rather than blind retry.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Read-only copilot when irreversible actions cannot be controlled; standard workflow instead of LLM if steps are known.

## Capacity and cost

Measure approval wait time, expired approvals, duplicate effects, compensation success, audit completeness. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [G09 — Agentic AI architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components)
- [G13 — Single-agent ADK and Cloud Run](https://docs.cloud.google.com/architecture/single-agent-ai-system-adk-cloud-run)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
