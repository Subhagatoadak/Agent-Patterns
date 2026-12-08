# 15 · Agentic retrieval with bounded search — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Agentic retrieval with bounded search on Amazon Web Services](aws.svg)

## Scenario and design objective

Investigate difficult multi-hop questions without unrestricted autonomous loops.

Persist a plan contract, explicit retrieval budget, allowed tools, maximum steps and stop condition; validate evidence before synthesis.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | API Gateway + AWS WAF (CloudFront where applicable) | INGRESS |
| Application runtime | ECS Fargate | PROCESS |
| Durable workflow | Step Functions Standard | PROCESS |
| Policy decision service | ECS/Lambda policy service (OPA / custom) | CONTROL |
| Registered tool adapter | Private ECS/Lambda adapter | PROCESS |
| Hybrid retrieval | OpenSearch lexical + vector search | DATA |
| Knowledge graph | Neptune Database / Neptune Analytics | DATA |
| Managed model API | Amazon Bedrock model invocation | AI |
| Evaluator / verifier | ECS/Lambda + approved Bedrock model | CONTROL |
| Content / output validation | Bedrock Guardrails + schema validator | CONTROL |
| Transactional ledger | RDS PostgreSQL / Aurora PostgreSQL | DATA |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → API Gateway + AWS WAF (CloudFront where applicable) → ECS Fargate → Step Functions Standard.
2. Step Functions Standard → ECS/Lambda policy service (OPA / custom).
3. Step Functions Standard → Private ECS/Lambda adapter.
4. Private ECS/Lambda adapter → OpenSearch lexical + vector search.
5. Private ECS/Lambda adapter → Neptune Database / Neptune Analytics.
6. Private ECS/Lambda adapter → Step Functions Standard.
7. Step Functions Standard → Amazon Bedrock model invocation → ECS/Lambda + approved Bedrock model.
8. ECS/Lambda + approved Bedrock model → Bedrock Guardrails + schema validator → Web / mobile client.
9. Step Functions Standard → RDS PostgreSQL / Aurora PostgreSQL.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Infinite loops, prompt injection, expensive exploration and stale permissions; reject unregistered calls; return partial evidence on budget exhaustion.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Fixed hybrid RAG for simple questions; precompiled query templates for high-risk domains.

## Capacity and cost

Measure tool-call count, plan violations, evidence sufficiency, groundedness, p95 completion and cost. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W07 — Bedrock knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)
- [W08 — Bedrock knowledge base with Neptune Analytics graph](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html)
- [W13 — AWS retrieval options: custom retrievers](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-custom-retrievers.html)
- [W14 — Neptune Analytics](https://docs.aws.amazon.com/neptune-analytics/latest/userguide/what-is-neptune-analytics.html)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
