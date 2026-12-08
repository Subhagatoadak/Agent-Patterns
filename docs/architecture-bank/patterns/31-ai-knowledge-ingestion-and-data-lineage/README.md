# 31 · AI knowledge ingestion and data lineage

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Databases and knowledge management  
**Use case:** Build authoritative governed indexes from diverse sources.

## Architecture intent

Record original immutable reference, content hash, chunker/version, embedding model, source ACL, lineage and revocation metadata; stage/promote index generation.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. Object store → Event router → Durable queue → Document parsing → Indexing worker.
2. Indexing worker → Transactional ledger.
3. Indexing worker → Embedding model → Vector search index.
4. Indexing worker → Knowledge graph.
5. Indexing worker → Data catalog and lineage.
6. Indexing worker → Evidence archive.
7. Indexing worker → Dead-letter destination.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Event router | Eventarc | EventBridge | Event Grid |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Document parsing | Document AI + Cloud Run | Textract + Lambda / ECS | Azure AI Document Intelligence + Functions |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Data catalog and lineage | Dataplex Universal Catalog | Glue Data Catalog / DataZone | Microsoft Purview |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |

## Gap analysis and failure modes

Malformed sources, secret exposure, invalid ACL inheritance, index drift; quarantine, permission-aware indexing and deletion propagation.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Start with document search; add graph only if ontology and entity quality support it; bulk import for initial corpus.

## NFR and verification plan

- Freshness, lineage coverage, ACL correctness, extraction success, reindex time.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/31-ai-knowledge-ingestion-and-data-lineage.md)
- [Incident location and blast-radius image](../../incidents/patterns/31-ai-knowledge-ingestion-and-data-lineage.svg)
