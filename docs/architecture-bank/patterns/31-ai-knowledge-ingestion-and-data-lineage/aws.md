# 31 · AI knowledge ingestion and data lineage — Amazon Web Services

[Pattern overview](README.md) · [SVG file](aws.svg) · [Knowledge bank](../../README.md)

![AI knowledge ingestion and data lineage on Amazon Web Services](aws.svg)

## Scenario and design objective

Build authoritative governed indexes from diverse sources.

Record original immutable reference, content hash, chunker/version, embedding model, source ACL, lineage and revocation metadata; stage/promote index generation.

## Component inventory

| Logical responsibility | Selected Amazon Web Services option(s) | Plane |
|---|---|---|
| Object store | S3 | DATA |
| Event router | EventBridge | EVENT |
| Durable queue | SQS | EVENT |
| Document parsing | Textract + Lambda / ECS | PROCESS |
| Indexing worker | ECS tasks / Lambda | PROCESS |
| Transactional ledger | RDS PostgreSQL / Aurora PostgreSQL | DATA |
| Embedding model | Bedrock embedding model | AI |
| Vector search index | OpenSearch Service / Serverless vector index | DATA |
| Knowledge graph | Neptune Database / Neptune Analytics | DATA |
| Data catalog and lineage | Glue Data Catalog / DataZone | CONTROL |
| Evidence archive | S3 Object Lock + CloudTrail | EVIDENCE |
| Dead-letter destination | SQS dead-letter queue | EVENT |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. S3 → EventBridge → SQS → Textract + Lambda / ECS → ECS tasks / Lambda.
2. ECS tasks / Lambda → RDS PostgreSQL / Aurora PostgreSQL.
3. ECS tasks / Lambda → Bedrock embedding model → OpenSearch Service / Serverless vector index.
4. ECS tasks / Lambda → Neptune Database / Neptune Analytics.
5. ECS tasks / Lambda → Glue Data Catalog / DataZone.
6. ECS tasks / Lambda → S3 Object Lock + CloudTrail.
7. ECS tasks / Lambda → SQS dead-letter queue.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM roles / STS; VPC endpoints, private DNS and scoped security groups; CloudWatch/X-Ray.

## Gaps, blast radius and operational response

Malformed sources, secret exposure, invalid ACL inheritance, index drift; quarantine, permission-aware indexing and deletion propagation.

| Gap to resolve | Blast radius / action |
|---|---|
| Model access, quota and region not pinned | Provider failures can block this path. Set per-dependency deadlines, budgets and authorized fallback; refuse if no safe fallback. |
| Application security and data authorization not implemented by diagram | A tenant or user boundary can be violated. Deny by default; enforce access against authoritative identity and data permissions. |
| Partial state transition or dependency outage | A single request, tenant, queue or index may be affected; test replay, compensations, restoration or degraded read-only mode as appropriate. |
| Schema/metadata and lifecycle omitted | Versioned outputs and retention can diverge. Implement migration, reconciliation, deletion propagation and audit evidence. |
| Untested architecture | No throughput, security, compliance or availability guarantee. Demonstrate via load, resilience, red-team and recovery exercises. |

**Architecture-specific alternative:** Start with document search; add graph only if ontology and entity quality support it; bulk import for initial corpus.

## Capacity and cost

Measure freshness, lineage coverage, ACL correctness, extraction success, reindex time. For online requests, concurrency ≈ requests/s × mean service time (seconds); input and output token quotas must both fit. For asynchronous work, compute backlog drain only while processing capacity exceeds arrival rate. Include model calls, retries, storage, indexing, network and logging; do not use illustrative numbers as a price quote. See [capacity worksheet](../../operations/CAPACITY.md).

## Threat and compliance review

Apply [framework crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), [security review](../../governance/THREAT-MODEL.md), and [gap register](../../templates/GAP-REGISTER.md). Map applicability by use case and jurisdiction; this is not a compliance certification.

## Official references

- [W07 — Bedrock knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)
- [W08 — Bedrock knowledge base with Neptune Analytics graph](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html)
- [W13 — AWS retrieval options: custom retrievers](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/rag-custom-retrievers.html)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
