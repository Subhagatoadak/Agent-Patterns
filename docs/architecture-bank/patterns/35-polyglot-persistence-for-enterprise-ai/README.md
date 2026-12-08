# 35 · Polyglot persistence for enterprise AI

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Databases and knowledge management  
**Use case:** Use relational, document, object, cache, vector and graph stores for distinct responsibilities.

## Architecture intent

Relational authority for transactions; object for immutable inputs; derived vector/graph indexes with versioned IDs; no distributed transaction across derived indexes.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → Application runtime → Transactional ledger.
2. Application runtime → Document / state store.
3. Application runtime → Object store.
4. Application runtime → Exact cache.
5. Transactional ledger → Change data capture → Indexing worker.
6. Object store → Indexing worker.
7. Indexing worker → Vector search index.
8. Indexing worker → Knowledge graph.
9. Application runtime → Vector search index.
10. Application runtime → Knowledge graph.
11. Application runtime → Managed model API → Content / output validation → User / client.
12. Application runtime → Evidence archive.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Document / state store | Firestore | DynamoDB | Cosmos DB for NoSQL |
| Object store | Cloud Storage | S3 | Blob Storage |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Change data capture | Datastream / transactional outbox relay | DMS / outbox relay | Debezium / outbox relay + Event Hubs |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

## Gap analysis and failure modes

Dual-write divergence, duplicate records, stale cache and deletion gaps; outbox/CDC, idempotency, reconciliation, source-of-truth rules.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Single PostgreSQL + pgvector for moderate workloads; introduce separate graph/document stores only for access patterns.

## NFR and verification plan

- Cross-store reconciliation lag, backup restore test, referential consistency, per-store latency, deletion verification.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/35-polyglot-persistence-for-enterprise-ai.md)
- [Incident location and blast-radius image](../../incidents/patterns/35-polyglot-persistence-for-enterprise-ai.svg)
