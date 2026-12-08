# 13 · GraphRAG and knowledge graph

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Retrieval and knowledge graphs  
**Use case:** Answer relationship questions using entity resolution and graph traversal.

## Architecture intent

Extract entities/edges with evidence, validate ontology and ACLs; bounded traversal from retrieved seed entities; cite underlying document facts.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. Object store → Document parsing → Indexing worker → Knowledge graph.
2. Indexing worker → Embedding model → Vector search index.
3. User / client → Application runtime → Vector search index.
4. Application runtime → Knowledge graph.
5. Knowledge graph → Application runtime.
6. Application runtime → Managed model API → Content / output validation → User / client.
7. Indexing worker → Transactional ledger.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Document parsing | Document AI + Cloud Run | Textract + Lambda / ECS | Azure AI Document Intelligence + Functions |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |

## Gap analysis and failure modes

False edges, entity merge errors, fan-out explosion and graph leakage; constrain hops, edge types, confidence and tenant partitions.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Relational joins for simple relationships; hybrid RAG for document-only tasks; Neo4j or managed graph where required.

## NFR and verification plan

- Entity/edge precision, path correctness, recall@k, fanout depth, groundedness, graph freshness.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/13-graphrag-and-knowledge-graph.md)
- [Incident location and blast-radius image](../../incidents/patterns/13-graphrag-and-knowledge-graph.svg)
