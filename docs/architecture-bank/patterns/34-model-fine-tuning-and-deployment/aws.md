# 34 · Model fine-tuning and deployment — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![Model fine-tuning and deployment on Amazon Web Services](aws.svg)

## Scenario and design objective

Adapt models using curated data only after prompting and retrieval baselines.

Version consented dataset, train/validation/test split, base weights and hyperparameters; compare against unmodified model, deploy signed artifact through canary.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| Object store | S3 | DATA |
| Data catalog and lineage | Glue Data Catalog / DataZone | CONTROL |
| Training / fine-tuning | SageMaker AI training / supported Bedrock customization | AI |
| Versioned artifacts | ECR + S3 | DATA |
| Evaluator / verifier | ECS/Lambda + approved Bedrock model | CONTROL |
| Human approval | Approval app + Step Functions task token | CONTROL |
| Versioned contract/agent registry | Aurora / DynamoDB + ECR | CONTROL |
| Managed model API | Amazon Bedrock model invocation | AI |
| Owned inference runtime | EKS GPU node groups + vLLM / Triton | AI |
| Telemetry and alarms | CloudWatch / X-Ray + OpenTelemetry | EVIDENCE |
| Evidence archive | S3 Object Lock + CloudTrail | EVIDENCE |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. S3 → Glue Data Catalog / DataZone → SageMaker AI training / supported Bedrock customization.
2. SageMaker AI training / supported Bedrock customization → ECR + S3 → ECS/Lambda + approved Bedrock model.
3. ECS/Lambda + approved Bedrock model → Approval app + Step Functions task token → Aurora / DynamoDB + ECR.
4. Aurora / DynamoDB + ECR → Amazon Bedrock model invocation.
5. Aurora / DynamoDB + ECR → EKS GPU node groups + vLLM / Triton.
6. Amazon Bedrock model invocation → CloudWatch / X-Ray + OpenTelemetry.
7. EKS GPU node groups + vLLM / Triton → CloudWatch / X-Ray + OpenTelemetry.
8. ECS/Lambda + approved Bedrock model → S3 Object Lock + CloudTrail.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Training leakage, memorization, catastrophic forgetting, licensing and incompatibility; red-team memorization and rollback to baseline.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** RAG for changing facts; few-shot prompt for behavior; distillation/LoRA for specialized serving if supported.

## Capacity and cost

Measure quality vs baseline, train/eval gap, safety regressions, per-token serving cost. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W01 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/)
- [W02 — Architecting production generative AI applications](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/preprod-architecting.html)
- [W10 — Enterprise agentic AI architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/govern-architect-agentic-ai/enterprise-architecture.html)
- [W11 — Multi-tenant generative AI platform](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/multi-tenant-generative-ai-platform-scenario.html)
- [W12 — Multi-tenant generative AI gateway and cost tracking](https://docs.aws.amazon.com/solutions/multi-tenant-generative-ai-gateway-with-cost-and-usage-tracking-on-aws/)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
