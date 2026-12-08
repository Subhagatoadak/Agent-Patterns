# 17 · Governed text-to-SQL and BI — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Governed text-to-SQL and BI on Amazon Web Services](aws.svg)

## Scenario and design objective

Generate constrained analytical queries over business data.

Use allowlisted schema/semantic metrics; parse AST, permit read-only queries, apply mandatory row/column policy and quotas, validate result before narrative.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | API Gateway + AWS WAF (CloudFront where applicable) | INGRESS |
| Application runtime | ECS Fargate | PROCESS |
| Data catalog and lineage | Glue Data Catalog / DataZone | CONTROL |
| Managed model API | Amazon Bedrock model invocation | AI |
| Policy decision service | ECS/Lambda policy service (OPA / custom) | CONTROL |
| Registered tool adapter | Private ECS/Lambda adapter | PROCESS |
| Analytics lake / warehouse | S3 + Glue / Athena / Redshift | DATA |
| Evaluator / verifier | ECS/Lambda + approved Bedrock model | CONTROL |
| Content / output validation | Bedrock Guardrails + schema validator | CONTROL |
| Evidence archive | S3 Object Lock + CloudTrail | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → API Gateway + AWS WAF (CloudFront where applicable) → ECS Fargate → Glue Data Catalog / DataZone.
2. ECS Fargate → Amazon Bedrock model invocation.
3. Amazon Bedrock model invocation → ECS/Lambda policy service (OPA / custom) → Private ECS/Lambda adapter → S3 + Glue / Athena / Redshift.
4. Private ECS/Lambda adapter → ECS/Lambda + approved Bedrock model → Bedrock Guardrails + schema validator → Web / mobile client.
5. ECS Fargate → S3 Object Lock + CloudTrail.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Unsafe SQL, expensive scans, joins leaking data and fabricated metrics; DB identity cannot write; dry-run and limit execution.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Typed intent + parameterized SQL for common KPIs; BI semantic layer; never execute unrestricted model text.

## Capacity and cost

Measure sQL execution accuracy, semantic correctness, denied SQL, bytes scanned, row leakage test, p95. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W07 — Bedrock knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)
- [W08 — Bedrock knowledge base with Neptune Analytics graph](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html)
- [W13 — AWS retrieval options: custom retrievers](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-custom-retrievers.html)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
