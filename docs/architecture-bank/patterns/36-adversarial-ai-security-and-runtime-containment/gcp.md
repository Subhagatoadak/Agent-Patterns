# 36 · Adversarial AI security and runtime containment — Google Cloud

[Pattern overview](README.md) · [SVG file](gcp.svg) · [Knowledge bank](../../README.md)

![Adversarial AI security and runtime containment on Google Cloud](gcp.svg)

## Scenario and design objective

Prevent untrusted input, models and tools from bypassing authorization.

Treat external content and tool outputs as data; enforce allowlisted actions and schema validation outside model; isolate sandbox, egress, credentials and approval boundaries.

## Component inventory

| Logical responsibility | Selected Google Cloud option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | Cloud Load Balancing + Cloud Armor | INGRESS |
| Application runtime | Cloud Run | PROCESS |
| Policy decision service | Cloud Run policy service (OPA / custom) | CONTROL |
| Content / output validation | Model safety filters + application validator | CONTROL |
| Managed model API | Gemini on Google Cloud AI platform | AI |
| Registered tool adapter | Private Cloud Run service | PROCESS |
| Evidence archive | Cloud Storage retention policy + audit logs | EVIDENCE |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → Cloud Load Balancing + Cloud Armor → Cloud Run → Cloud Run policy service (OPA / custom).
2. Cloud Run → Model safety filters + application validator.
3. Cloud Run → Gemini on Google Cloud AI platform.
4. Gemini on Google Cloud AI platform → Model safety filters + application validator → Cloud Run policy service (OPA / custom).
5. Cloud Run policy service (OPA / custom) → Private Cloud Run service.
6. Private Cloud Run service → Model safety filters + application validator.
7. Model safety filters + application validator → Web / mobile client.
8. Cloud Run policy service (OPA / custom) → Cloud Storage retention policy + audit logs.
9. Private Cloud Run service → Cloud Storage retention policy + audit logs.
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

Prompt injection, data exfiltration, supply-chain compromise, budget exhaustion; use red-team tests, rate and token limits, kill switch, security incident response.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Read-only architecture for sensitive workflow; deterministic extraction and validation; no unbounded tool access.

## Capacity and cost

Measure injection success rate, denied tool calls, exfiltration canaries, budget breaches, incident time to containment. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [G09 — Agentic AI architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components)
- [G12 — Deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
