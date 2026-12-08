# 14 · Multimodal document RAG

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Retrieval and knowledge graphs  
**Use case:** Retrieve figures, tables, scanned reports and text with page-level provenance.

## Architecture intent

Store regions/bounding boxes and page images, OCR text, modality-specific embeddings and provenance; fetch only authorized original crops.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. Object store → Document parsing → Indexing worker → Embedding model → Vector search index.
2. Indexing worker → Transactional ledger.
3. User / client → Application runtime → Vector search index.
4. Vector search index → Application runtime.
5. Application runtime → Object store.
6. Application runtime → Managed model API → Content / output validation → User / client.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Document parsing | Document AI + Cloud Run | Textract + Lambda / ECS | Azure AI Document Intelligence + Functions |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |

## Gap analysis and failure modes

OCR inaccuracies, image injection, model input limits and misread tables; validate numerics using structured extraction.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Separate OCR and text RAG for simple docs; native multimodal model for short files when privacy permits.

## NFR and verification plan

- OCR confidence, table accuracy, modality recall, citation region accuracy, cost/page.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/14-multimodal-document-rag.md)
- [Incident location and blast-radius image](../../incidents/patterns/14-multimodal-document-rag.svg)
