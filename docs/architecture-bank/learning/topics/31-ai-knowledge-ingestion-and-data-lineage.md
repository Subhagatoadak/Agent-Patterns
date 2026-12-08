# Topic 31 · Governed knowledge ingestion and lineage

[Course index](../README.md) · [Week 05](../weeks/week-05.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Source documents and ACLs are authoritative; parse, chunk, embed and graph extraction produce versioned derived entries. Manifest, provenance, tombstones, staging/promotion and reconciliation define freshness and data rights.

**Architecture use case:** Build authoritative governed indexes from diverse sources.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/gcp.md) · [Diagram](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/gcp.svg) | [Blueprint](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/aws.md) · [Diagram](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/aws.svg) | [Blueprint](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/azure.md) · [Diagram](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/README.md) · [Incident runbook](../../incidents/patterns/31-ai-knowledge-ingestion-and-data-lineage.md) · [Fault-location image](../../incidents/patterns/31-ai-knowledge-ingestion-and-data-lineage.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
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

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T31-01 · Worked architecture scenario

**Question:** 100k documents/day, 20 chunks each, embedding worker 80 chunks/s; is pipeline adequate?

**Model answer:** 2M chunks/day ≈23.15/s average; worker 80/s average suggests headroom but peaks, model TPM, parser/index limits, retries and SLA matter. A burst ingest 2M at 80/s with no new events takes approximately 6.94h. Use sharded queue, stage generations, quality and ACL tests; avoid publish incomplete manifest. Measure latency by stage and bottleneck.

### T31-02 · Principal / staff-level design

**Question:** Source policy changes while graph, vector and lexical index are partially written; how ensure consistent authorized output?

**Model answer:** Version canonical doc and policy, authoritative permission at query, fail closed on stale entitlement; tombstone and scoped invalidation across all derived stores. Stage index generation, validate schema/counts/ACL/quality and only promote compatible manifest; idempotent operation keys and outbox/CDC. Graph edges carry source evidence and validity. Reconcile and review retention/deletion; no cross-store distributed transaction assumed. Simpler single index alternative may reduce fragmentation.

### T31-03 · Tricky interview question

**Question:** Successful 200 from embedding/index API means ingestion complete?

**Model answer:** No. It may acknowledge request or batch, not all indexed records and correct permissions. Verify committed IDs/generation, source count, queryability, quality and deletion propagation.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T31-04 · P2 incident interview — Malformed source or sensitive malware enters ingestion

**Question:** You own this architecture. Symptom: Parser crash, anomaly scan, rejected file or secret classification. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unsupported input, unsafe parser or absent file/security checks.

- **Impact / blast radius:** Processing workers and source-specific index; security exposure risk.
- **Diagnose safely:** Inspect approved metadata, checksum, file classification, parser sandbox/error and DLQ, not raw malicious payload.
- **Contain / immediate mitigation:** Quarantine source; disable affected parser path; stop promotion to index.
- **Recovery and fallback:** Reprocess trusted sanitized file using approved parser; review impacted derived records. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Input size/type/malware checks, parser sandbox, trusted source policy and quarantine.
- **Architectural alternative:** Manual document review or managed parser for accepted formats.
- **Verification challenge:** Submit synthetic malformed file and sensitive marker; prove no index promotion.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T31-05 · P1 incident interview — Lineage breaks between chunks/edges and source versions

**Question:** You own this architecture. Symptom: Missing source/version IDs, orphan chunk/edge or lineage gap. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Pipeline transformation dropped metadata or separate writes without transaction.

- **Impact / blast radius:** Search citations and audit; inability to prove source or delete derived records.
- **Diagnose safely:** Compare source manifest, index counts, lineage IDs and sample citations; check tombstone linkage.
- **Contain / immediate mitigation:** Block promotion of orphaned records and stale generation.
- **Recovery and fallback:** Regenerate metadata and derived entries from authoritative source; reconcile. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Stable IDs, versioned transform manifest, required lineage fields and validation gates.
- **Architectural alternative:** Simpler single index with explicit metadata if graph unneeded.
- **Verification challenge:** Remove source ID from staged record; require promotion failure.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T31-06 · P1 incident interview — Index job ledger disagrees with object/vector/graph commit

**Question:** You own this architecture. Symptom: Job SUCCESS yet incomplete index counts; source-to-index reconciliation fails. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Distributed writes without atomic boundary; crash between stage and publish.

- **Impact / blast radius:** Partial pipeline records and stale query generation.
- **Diagnose safely:** Check processing operation key, generation manifest, source count, status and failed stage IDs.
- **Contain / immediate mitigation:** Prevent incomplete generation publication; stop duplicate processing of completed writes.
- **Recovery and fallback:** Replay missing stages with stable IDs and reconcile each derived store. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Staging manifest, outbox/checkpoints, idempotent upserts and atomic generation switch.
- **Architectural alternative:** Separate independently promoted indices with explicit query compatibility policy.
- **Verification challenge:** Crash after vector write before graph commit; prove inconsistent generation not served.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Crash between vector and graph writes, revoke ACL while queue delayed, prove no stale unauthorized result and manifest gate.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B11 — Robinson, Ian, Webber, Jim & Eifrem, Emil. Graph Databases (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/graph-databases-2nd/9781491930885/) — Graph modeling, relationship patterns and database choices.
- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V07 — AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- [V13 — Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- [V20 — Microsoft — Build Smarter Agents with Azure AI Search](https://learn.microsoft.com/en-us/shows/azure-essentials-show/build-smarter-agents-with-azure-ai-search) — Agentic retrieval.

### Technical documentation / papers

- [R09 — Edge et al. From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) — Graph-based retrieval/summarization approach.
- [R27 — Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- [R28 — AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- [R29 — Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

[Week 05 full bibliography](../BIBLIOGRAPHY.md#week-05) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
