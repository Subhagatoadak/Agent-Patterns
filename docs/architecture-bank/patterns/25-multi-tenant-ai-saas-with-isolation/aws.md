# 25 · Multi-tenant AI SaaS with isolation — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Multi-tenant AI SaaS with isolation on Amazon Web Services](aws.svg)

## Scenario and design objective

Host multiple enterprise customers using a shared control plane and isolated data boundaries.

Derive tenant from signed identity, propagate authenticated tenant context; hard isolation for high risk, per-tenant namespaces + keys and quotas; explicit break-glass access.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | API Gateway + AWS WAF (CloudFront where applicable) | INGRESS |
| Identity and authorization | Cognito / enterprise OIDC + IAM | INGRESS |
| Application runtime | ECS Fargate | PROCESS |
| Policy decision service | ECS/Lambda policy service (OPA / custom) | CONTROL |
| Versioned contract/agent registry | Aurora / DynamoDB + ECR | CONTROL |
| Durable workflow | Step Functions Standard | PROCESS |
| Managed model API | Amazon Bedrock model invocation | AI |
| Vector search index | OpenSearch Service / Serverless vector index | DATA |
| Transactional ledger | RDS PostgreSQL / Aurora PostgreSQL | DATA |
| Exact cache | ElastiCache (Valkey / Redis OSS) | DATA |
| Evidence archive | S3 Object Lock + CloudTrail | EVIDENCE |
| Telemetry and alarms | CloudWatch / X-Ray + OpenTelemetry | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → API Gateway + AWS WAF (CloudFront where applicable) → Cognito / enterprise OIDC + IAM → ECS Fargate.
2. ECS Fargate → ECS/Lambda policy service (OPA / custom).
3. ECS Fargate → Aurora / DynamoDB + ECR.
4. ECS Fargate → Step Functions Standard.
5. Step Functions Standard → Amazon Bedrock model invocation.
6. Step Functions Standard → OpenSearch Service / Serverless vector index.
7. Step Functions Standard → RDS PostgreSQL / Aurora PostgreSQL.
8. ECS Fargate → ElastiCache (Valkey / Redis OSS).
9. Step Functions Standard → S3 Object Lock + CloudTrail.
10. ECS Fargate → CloudWatch / X-Ray + OpenTelemetry.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Confused deputy, noisy neighbor, shared cache leakage, quota starvation; negative authorization tests and isolated blast-radius drills.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Silo model for regulated tenants; pooled model for lower risk; hybrid bridge preserves tenant-specific data plane.

## Capacity and cost

Measure cross-tenant deny tests, tenant latency, quota variance, cost attribution completeness, isolation attack success. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W01 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/)
- [W02 — Architecting production generative AI applications](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/preprod-architecting.html)
- [W10 — Enterprise agentic AI architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/govern-architect-agentic-ai/enterprise-architecture.html)
- [W11 — Multi-tenant generative AI platform](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/multi-tenant-generative-ai-platform-scenario.html)
- [W12 — Multi-tenant generative AI gateway and cost tracking](https://docs.aws.amazon.com/solutions/multi-tenant-generative-ai-gateway-with-cost-and-usage-tracking-on-aws/)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
