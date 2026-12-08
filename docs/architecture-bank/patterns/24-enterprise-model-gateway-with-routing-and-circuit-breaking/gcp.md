# 24 · Enterprise model gateway with routing and circuit breaking — Google Cloud

[Pattern overview](README.md) · [SVG file](gcp.svg) · [Knowledge bank](../../README.md)

![Enterprise model gateway with routing and circuit breaking on Google Cloud](gcp.svg)

## Scenario and design objective

Centralize policy, usage accounting and model failover across teams.

Use provider adapter, model capability/region allowlist, per-tenant token bucket and deadlines; circuit breaker; failover only compatible authorized models.

## Component inventory

| Logical responsibility | Selected Google Cloud option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Cloud Load Balancing + Cloud Armor | INGRESS |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | INGRESS |
| Application runtime | Cloud Run | PROCESS |
| Policy decision service | Cloud Run policy service (OPA / custom) | CONTROL |
| Exact cache | Memorystore (Redis / Valkey) | DATA |
| Managed model API | Gemini on Google Cloud AI platform | AI |
| Secondary model endpoint | Second eligible Gemini/model deployment | AI |
| Content / output validation | Model safety filters + application validator | CONTROL |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | DATA |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Cloud Load Balancing + Cloud Armor → Identity Platform / enterprise OIDC + IAM → Cloud Run.
2. Cloud Run → Cloud Run policy service (OPA / custom).
3. Cloud Run → Memorystore (Redis / Valkey).
4. Cloud Run → Gemini on Google Cloud AI platform.
5. Cloud Run → Second eligible Gemini/model deployment.
6. Gemini on Google Cloud AI platform → Model safety filters + application validator.
7. Second eligible Gemini/model deployment → Model safety filters + application validator.
8. Model safety filters + application validator → Web / mobile client.
9. Cloud Run → Cloud SQL PostgreSQL / AlloyDB.
10. Cloud Run → Cloud Logging / Monitoring / Trace + OpenTelemetry.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM service accounts / Workload Identity Federation; private service connectivity and Cloud DNS; Cloud Logging/Monitoring.

## Gaps, blast radius and operational response

429 or 5xx cascade, quota exhaustion, gateway bottleneck, incompatible fallback; no retry of partial streams or unsafe operations.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Direct endpoint for isolated single-model apps; managed AI gateway where policy and networking match.

## Capacity and cost

Measure availability, error rate per provider, P95, fallback ratio, token accounting reconciliation. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [G09 — Agentic AI architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components)
- [G10 — GKE inference networking](https://docs.cloud.google.com/architecture/networking-for-ai-inference-gke)
- [G11 — GKE inference best practices](https://docs.cloud.google.com/kubernetes-engine/docs/best-practices/machine-learning/inference)
- [G12 — Deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
