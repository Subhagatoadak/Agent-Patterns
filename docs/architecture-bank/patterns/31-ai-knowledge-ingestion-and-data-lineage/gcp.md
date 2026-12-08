# 31 · AI knowledge ingestion and data lineage — Google Cloud

[Pattern overview](README.md) · [SVG file](gcp.svg) · [Knowledge bank](../../README.md)

![AI knowledge ingestion and data lineage on Google Cloud](gcp.svg)

## Scenario and design objective

Build authoritative governed indexes from diverse sources.

Record original immutable reference, content hash, chunker/version, embedding model, source ACL, lineage and revocation metadata; stage/promote index generation.

## Component inventory

| Logical responsibility | Selected Google Cloud option(s) | Plane |
|---|---|---|
| Object store | Cloud Storage | DATA |
| Event router | Eventarc | EVENT |
| Durable queue | Pub/Sub subscription | EVENT |
| Document parsing | Document AI + Cloud Run | PROCESS |
| Indexing worker | Cloud Run jobs / Dataflow | PROCESS |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | DATA |
| Embedding model | Google Cloud embedding endpoint | AI |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | DATA |
| Knowledge graph | Spanner Graph | DATA |
| Data catalog and lineage | Dataplex Universal Catalog | CONTROL |
| Evidence archive | Cloud Storage retention policy + audit logs | EVIDENCE |
| Dead-letter destination | Pub/Sub dead-letter topic | EVENT |

Slash-separated services are alternatives or composable options, not always all required. Confirm model/region, feature availability, quota, network mode, SKU and pricing in official docs. Names may change; select equivalent supported offerings.

## Execution contract

1. Cloud Storage → Eventarc → Pub/Sub subscription → Document AI + Cloud Run → Cloud Run jobs / Dataflow.
2. Cloud Run jobs / Dataflow → Cloud SQL PostgreSQL / AlloyDB.
3. Cloud Run jobs / Dataflow → Google Cloud embedding endpoint → Vertex AI Vector Search / equivalent Agent Platform vector search.
4. Cloud Run jobs / Dataflow → Spanner Graph.
5. Cloud Run jobs / Dataflow → Dataplex Universal Catalog.
6. Cloud Run jobs / Dataflow → Cloud Storage retention policy + audit logs.
7. Cloud Run jobs / Dataflow → Pub/Sub dead-letter topic.

Run ID, authenticated tenant/principal, trace ID, schema version, deadline, policy version and cost budget propagate across services. Validate inputs and outputs at boundaries. In diagrams, output arrows are logical; actual responses return through the authorized application. Apply the pattern-specific semantics in the overview.

## Provisioning order

1. Create a dedicated project/account/subscription boundary and approved region; configure network, private DNS, workload identities, encryption keys and quotas.
2. Provision authoritative data stores; establish schema, backup/restore, access control and TTL/retention. Provision derived index/queue/cache only when shown; configure dead-letter or recovery handling where applicable.
3. Reserve or request model capacity, choose exact models by capability and policy, deploy app/worker and connection policies, and version contracts.
4. Instrument distributed traces, redacted logs, cost counters and alarms; require synthetic authorization and dependency-failure tests.
5. Deploy through IaC review in non-production, seed representative data, load test against SLOs, release gradually and retain rollback.

**Provider baseline:** IAM service accounts / Workload Identity Federation; private service connectivity and Cloud DNS; Cloud Logging/Monitoring.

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

- [G02 — RAG using AlloyDB](https://docs.cloud.google.com/architecture/rag-capable-gen-ai-app-using-vertex-ai)
- [G04 — GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner)
- [G06 — Event-driven architecture with Pub/Sub](https://docs.cloud.google.com/solutions/event-driven-architecture-pubsub)

See [source catalog](../../sources/README.md) for all cloud/framework references. Original teaching diagram; not vendor artwork.
