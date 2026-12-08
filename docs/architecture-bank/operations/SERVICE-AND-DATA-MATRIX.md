# Multi-cloud service and persistence selection matrix

[Knowledge bank](../README.md) · [Official sources](../sources/README.md)

This is a functional comparison, not a claim that offerings are exact equivalents or support every feature. Check regional availability, limits, networking, retention, model/service compatibility and prices.

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | Cognito / enterprise OIDC + IAM | Microsoft Entra ID + RBAC |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Event handler | Cloud Run functions | Lambda | Azure Functions |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Event router | Eventarc | EventBridge | Event Grid |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Streaming log | Pub/Sub / Managed Service for Apache Kafka | Kinesis Data Streams / MSK | Event Hubs |
| Stream processor | Dataflow | Managed Service for Apache Flink | Azure Stream Analytics / Flink |
| Schedule | Cloud Scheduler | EventBridge Scheduler | Functions timer |
| Object store | Cloud Storage | S3 | Blob Storage |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Document / state store | Firestore | DynamoDB | Cosmos DB for NoSQL |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Semantic response cache | Memorystore + application ANN store | ElastiCache vector search (supported configuration) | Azure Managed Redis vector search / AI Search |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Secondary model endpoint | Second eligible Gemini/model deployment | Alternate Bedrock model / regional endpoint | Alternate Foundry model deployment |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Hybrid retrieval | AlloyDB pgvector + text search or Vector Search + text retriever | OpenSearch lexical + vector search | Azure AI Search hybrid search |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Document parsing | Document AI + Cloud Run | Textract + Lambda / ECS | Azure AI Document Intelligence + Functions |
| Retrieval reranker | Cloud Run reranker / ranking endpoint | Bedrock rerank supported model / ECS | AI Search semantic ranker / custom reranker |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Keys / secret boundary | Cloud KMS + Secret Manager | KMS + Secrets Manager | Key Vault / managed HSM |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Human approval | Cloud Run approval app + Workflows callback | Approval app + Step Functions task token | Approval app + Durable Functions external event |
| Owned inference runtime | GKE GPU node pools + vLLM / Triton | EKS GPU node groups + vLLM / Triton | AKS GPU node pools + vLLM / Triton |
| Inference routing | GKE Gateway / inference scheduler | EKS ALB + inference scheduler | AKS ingress + inference scheduler |
| Training / fine-tuning | Vertex AI custom training / supported tuning | SageMaker AI training / supported Bedrock customization | Azure ML jobs / supported Foundry fine-tuning |
| Delivery pipeline | Cloud Build / Cloud Deploy / GitHub Actions | CodeBuild / CodePipeline / GitHub Actions | Azure Pipelines / GitHub Actions |
| Versioned artifacts | Artifact Registry + Cloud Storage | ECR + S3 | Container Registry + Blob Storage |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Change data capture | Datastream / transactional outbox relay | DMS / outbox relay | Debezium / outbox relay + Event Hubs |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Data catalog and lineage | Dataplex Universal Catalog | Glue Data Catalog / DataZone | Microsoft Purview |
| Private connectivity | VPC, PSC, private service access as supported | VPC endpoints / PrivateLink as supported | VNet integration, Private Link and private DNS |
| Regional standby application | Cloud Run in secondary region | ECS Fargate in secondary region | Container Apps in secondary region |
| Tenant-aware retrieval fan-out | Cloud Run federated query workers | ECS federated query workers | Container Apps federated query workers |
| Merge / deterministic reducer | Cloud Run reducer | ECS/Lambda reducer | Container Apps / Functions reducer |

## Data architecture decision matrix

| Storage type | Use when | Do not use as | Key engineering trade-off |
|---|---|---|---|
| Relational PostgreSQL | Strong transactions, normalized business records, SQL joins | Unbounded binary document storage | Index/write overhead; scale connections; read replicas and HA |
| Distributed relational | Globally distributed transaction workload and scale justify cost | Automatic answer to simple small database needs | Latency/consistency, schema and key design, cost |
| Document / key-value | High-volume key-based access, variable JSON state | Arbitrary relational analytics without evaluation | Partition key, hot partitions, index costs, consistency |
| Object store | Documents, raw events, models, immutable artifacts | Low-latency transactional row database | Object versions, lifecycle, retention, retrieval time |
| Cache | Ephemeral exact keys, session/response speed, rate limiting | Sole authoritative durable business ledger | Eviction, TTL/invalidation, ACL/tenant partition, persistence settings |
| Vector index | Semantic nearest-neighbor retrieval | Authoritative fact or access control database | Recall/latency, filtering, embedding migration, index memory, drift |
| Graph database | Multi-hop relationships, ontology, path constraints | General replacement for relational CRUD | Entity resolution, edge provenance, fanout, permission traversal |
| Search engine | Lexical, facets and hybrid retrieval | Source of record without reconciliation | Inverted index refresh, replica cost, score relevance |
| Event log | Append, replay and stream processing | Arbitrary final-state query storage | Retention, ordering per key, idempotent consumers |
| Warehouse/lakehouse | BI, offline analysis, large scans/training datasets | Latency-critical transactional request path | Storage/compute separation, governance, result caching |

## Canonical relationships and versioning

Reference schema (illustrative):
```sql
CREATE TABLE documents (
  tenant_id text NOT NULL,
  document_id uuid NOT NULL,
  version bigint NOT NULL,
  object_uri text NOT NULL,
  checksum text NOT NULL,
  classification text NOT NULL,
  policy_version bigint NOT NULL,
  PRIMARY KEY (tenant_id, document_id, version)
);
CREATE TABLE processing_jobs (
  tenant_id text NOT NULL,
  operation_key text NOT NULL,
  status text NOT NULL CHECK (status IN ('PENDING','RUNNING','SUCCEEDED','FAILED')),
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_id, operation_key)
);
```

A relational FK or application reconciliation connects derived chunks/edges to document versions. Do not use unverified user-supplied tenant IDs; enforce row-level controls and required partition predicates according to database choice. For vector dimensions, partition/index config and embedding model version use migrations; re-embed in new generation and switch atomically. For graph edges, store source, confidence, extraction method/version, policy label and validity time. Propagate deletion and ACL changes; reconcile derived stores and retain only lawful audit data.

## Knowledge graph vs vector vs knowledge forest

- Vector search approximates semantic proximity. Lexical search handles exact identifiers; graph traversal explores typed relationships.
- A graph can represent entity/relationship/evidence and ontology; false relationships can propagate. Bound traversal depth, fanout, link types and access scope.
- A knowledge forest is a design in which separate domain knowledge stores/graphs retain their own ownership, isolation and lifecycle. Federated retrieval queries authorized domains and merges evidence, rather than assuming all knowledge is a single globally shared graph.
- A single PostgreSQL deployment with pgvector and full-text search may be enough at first. Split storage when scale, data locality, consistency, access control or query workload supports the added operational burden.
- Compare managed vs self-managed with a benchmark that measures recall/precision, ACL correctness, update latency, p95 and per-tenant operating cost.
