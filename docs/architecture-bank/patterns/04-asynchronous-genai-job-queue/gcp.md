# 04 · Asynchronous GenAI job queue — Google Cloud

[Pattern overview](README.md) · [SVG file](gcp.svg) · [Knowledge bank](../../README.md)

![Asynchronous GenAI job queue on Google Cloud](gcp.svg)

## Scenario and design objective

Accept a request immediately, process later, and expose job status.

Return 202 and job ID; lease jobs, heartbeat, enforce deadline and idempotent output; keep payloads in object store.

## Component inventory

| Logical responsibility | Selected Google Cloud option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Cloud Load Balancing + Cloud Armor | INGRESS |
| Application runtime | Cloud Run | PROCESS |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | DATA |
| Durable queue | Pub/Sub subscription | EVENT |
| Event handler | Cloud Run functions | PROCESS |
| Managed model API | Gemini on Google Cloud AI platform | AI |
| Content / output validation | Model safety filters + application validator | CONTROL |
| Object store | Cloud Storage | DATA |
| Dead-letter destination | Pub/Sub dead-letter topic | EVENT |
| Result notification | Cloud Run webhook / Pub/Sub | EVENT |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Cloud Load Balancing + Cloud Armor → Cloud Run → Cloud SQL PostgreSQL / AlloyDB.
2. Cloud Run → Pub/Sub subscription → Cloud Run functions → Gemini on Google Cloud AI platform → Model safety filters + application validator.
3. Model safety filters + application validator → Cloud SQL PostgreSQL / AlloyDB.
4. Model safety filters + application validator → Cloud Storage.
5. Cloud Run functions → Pub/Sub dead-letter topic.
6. Cloud Run functions → Cloud Run webhook / Pub/Sub → Web / mobile client.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM service accounts / Workload Identity Federation; private service connectivity and Cloud DNS; Cloud Logging/Monitoring.

## Gaps, blast radius and operational response

Worker crash after model call: duplicate spend possible; dedupe result and external side effects; cap retries.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Use durable workflow for branching; synchronous request for tiny predictable jobs.

## Capacity and cost

Measure backlog age, jobs/sec, utilization, retries per job, completion latency, job success. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [G06 — Event-driven architecture with Pub/Sub](https://docs.cloud.google.com/solutions/event-driven-architecture-pubsub)
- [G07 — Eventarc event-driven architectures](https://docs.cloud.google.com/eventarc/docs/event-driven-architectures)
- [G08 — Eventarc retries](https://docs.cloud.google.com/eventarc/docs/retry-events)
- [G14 — Cloud Tasks or Pub/Sub](https://docs.cloud.google.com/tasks/docs/comp-pub-sub)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
