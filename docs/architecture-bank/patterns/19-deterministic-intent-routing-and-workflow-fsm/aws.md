# 19 · Deterministic intent routing and workflow FSM — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Deterministic intent routing and workflow FSM on Amazon Web Services](aws.svg)

## Scenario and design objective

Govern a domain-specific multi-agent application with fixed contracts.

Lock intent, resolve active version, validate typed node input/output, enforce per-node timeout and budget; checkpoint state and reject ad hoc discovery.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| User / client | Web / mobile client | CLIENT |
| API ingress | API Gateway + AWS WAF (CloudFront where applicable) | INGRESS |
| Identity and authorization | Cognito / enterprise OIDC + IAM | INGRESS |
| Application runtime | ECS Fargate | PROCESS |
| Versioned contract/agent registry | Aurora / DynamoDB + ECR | CONTROL |
| Policy decision service | ECS/Lambda policy service (OPA / custom) | CONTROL |
| Durable workflow | Step Functions Standard | PROCESS |
| Registered tool adapter | Private ECS/Lambda adapter | PROCESS |
| Managed model API | Amazon Bedrock model invocation | AI |
| Evaluator / verifier | ECS/Lambda + approved Bedrock model | CONTROL |
| Content / output validation | Bedrock Guardrails + schema validator | CONTROL |
| Transactional ledger | RDS PostgreSQL / Aurora PostgreSQL | DATA |
| Evidence archive | S3 Object Lock + CloudTrail | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Web / mobile client → API Gateway + AWS WAF (CloudFront where applicable) → Cognito / enterprise OIDC + IAM → ECS Fargate.
2. ECS Fargate → Aurora / DynamoDB + ECR.
3. ECS Fargate → ECS/Lambda policy service (OPA / custom) → Step Functions Standard.
4. Step Functions Standard → Private ECS/Lambda adapter.
5. Step Functions Standard → Amazon Bedrock model invocation.
6. Private ECS/Lambda adapter → ECS/Lambda + approved Bedrock model.
7. Amazon Bedrock model invocation → ECS/Lambda + approved Bedrock model.
8. ECS/Lambda + approved Bedrock model → Bedrock Guardrails + schema validator → Web / mobile client.
9. Step Functions Standard → RDS PostgreSQL / Aurora PostgreSQL.
10. Step Functions Standard → S3 Object Lock + CloudTrail.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Unknown intent, registry drift, partial side effects, bad schema, authorization revocation; fail closed or request clarification.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Router-only for single-node tasks; bounded planner for unknown decompositions after policy approval.

## Capacity and cost

Measure intent accuracy, schema failures, plan divergence, latency by node, cost per successful intent, kill-switch test. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W09 — Designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html)
- [W10 — Enterprise agentic AI architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/govern-architect-agentic-ai/enterprise-architecture.html)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
