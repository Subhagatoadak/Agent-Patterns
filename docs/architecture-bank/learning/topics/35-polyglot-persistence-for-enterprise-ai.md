# Topic 35 · Polyglot persistence

[Course index](../README.md) · [Week 06](../weeks/week-06.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Different stores solve different access patterns; source-of-truth transaction vs derived cache/index/graph/object. Additional store increases operational complexity and consistency/deletion burden. Design outbox and reconciliation rather than dual-write wishful thinking.

**Architecture use case:** Use relational, document, object, cache, vector and graph stores for distinct responsibilities.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/35-polyglot-persistence-for-enterprise-ai/gcp.md) · [Diagram](../../patterns/35-polyglot-persistence-for-enterprise-ai/gcp.svg) | [Blueprint](../../patterns/35-polyglot-persistence-for-enterprise-ai/aws.md) · [Diagram](../../patterns/35-polyglot-persistence-for-enterprise-ai/aws.svg) | [Blueprint](../../patterns/35-polyglot-persistence-for-enterprise-ai/azure.md) · [Diagram](../../patterns/35-polyglot-persistence-for-enterprise-ai/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/35-polyglot-persistence-for-enterprise-ai/README.md) · [Incident runbook](../../incidents/patterns/35-polyglot-persistence-for-enterprise-ai.md) · [Fault-location image](../../incidents/patterns/35-polyglot-persistence-for-enterprise-ai.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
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

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T35-01 · Worked architecture scenario

**Question:** 1,000 concurrent requests each uses 3 DB queries; database pool has 100 connections; requests each hold connection 80ms per query. What consider?

**Model answer:** Throughput bound by actual pool use and query concurrency; if each query holds 0.08 s, ideal pool 100/0.08=1,250 queries/s, approximately 416 req/s for 3 sequential queries, ignoring waits/transaction/CPU. If service holds connections across LLM calls, actual capacity collapses. Release connections before model inference, cap pool per replica and aggregate, monitor waits/locks/CPU; read replicas/derived search only when consistency allows.

### T35-02 · Principal / staff-level design

**Question:** Design deletion and restore for SQL source + object + cache + graph/vector + NoSQL memory, audit retention exception.

**Model answer:** Assign canonical ID/version, data owner and authority, transactional outbox, tombstone and query-time entitlement; propagate deletion/correction scoped cache, index/edge/doc entries, reconcile manifest and negative access. Backup restore must not resurrect deleted rights; apply tombstones and eligibility before serve. Legal retention exception and approved evidence distinct from raw data. Minimize copies; PostgreSQL+pgvector/full-text may suffice. Test restore, outage and consistency semantics.

### T35-03 · Tricky interview question

**Question:** CAP theorem says choose any two of consistency availability partition tolerance always?

**Model answer:** Misleading. Under network partition, a distributed system must trade certain consistency and availability guarantees for operations. Normal operation involves latency/consistency and different definitions. Specify actual failure/transaction semantics and business invariants, not slogan.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T35-04 · P1 incident interview — Authoritative record and derived storage diverge

**Question:** You own this architecture. Symptom: Reconciliation gaps, old versions in derived stores, contradictory results. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dual writes or crash between DB and message publish, missing outbox.

- **Impact / blast radius:** Affected business records, cache/index/graph responses.
- **Diagnose safely:** Compare relational commit/version, outbox/CDC watermark, derived IDs and write results.
- **Contain / immediate mitigation:** Stop unsafe derived reads or use verified authority; do not overwrite source with stale index.
- **Recovery and fallback:** Replay missing outbox/CDC events, rebuild generation and reconcile. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Source-of-truth rules, transactional outbox, versioned idempotent derived writes.
- **Architectural alternative:** Single PostgreSQL+pgvector for moderate workload and simpler consistency.
- **Verification challenge:** Crash after DB commit before event publish; prove recovery from outbox.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T35-05 · P0 incident interview — Deletion or revocation fails across polyglot stores

**Question:** You own this architecture. Symptom: Source deletion succeeds but cache/vector/graph still accessible. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Independent TTL/retention and missing cross-store tombstone manifest.

- **Impact / blast radius:** Personal or restricted knowledge remains retrievable.
- **Diagnose safely:** Trace record ID and policy version across all stores and verify negative query under revoked identity.
- **Contain / immediate mitigation:** Deny affected namespace/generation, bypass caches; involve privacy/security if exposure.
- **Recovery and fallback:** Propagate correction/tombstone, reconcile all stores and approved backup/log exceptions. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Authoritative access check, deletion orchestration manifest, versioned cache/index and ownership.
- **Architectural alternative:** Consolidate stores or minimize derived copies.
- **Verification challenge:** Delete key from SQL, delay index event, test no unauthorized hit anywhere.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T35-06 · P1 incident interview — PostgreSQL connection pool exhausted by AI concurrency

**Question:** You own this architecture. Symptom: Connection timeout, max sessions reached, long idle transactions. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Per-request new DB connection, worker fanout or long transaction; no pool cap.

- **Impact / blast radius:** Transactional state and retrieval paths sharing DB.
- **Diagnose safely:** Inspect connection count/active waits, pool usage, lock/read query duration; redact sensitive query text.
- **Contain / immediate mitigation:** Limit admission/worker concurrency, close leaked idle connections via approved procedure; avoid terminating critical writer blindly.
- **Recovery and fallback:** Tune pool/queries, verify transactions and capacity; restore traffic gradually. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Connection pooling, bounded async concurrency, transaction deadlines, isolated pool for workers.
- **Architectural alternative:** Read replica or dedicated vector service if load warrants.
- **Verification challenge:** Load test fanout with limited pool; ensure queue and graceful rejection.
- **Risk / governance:** Unbounded consumption. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Simulate DB commit before outbox publish, connection pool pressure and deletion lag; verify source authority and reconciliation.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B04 — Petrov, Alex. Database Internals. O’Reilly.](https://www.oreilly.com/library/view/database-internals/9781492040330/) — Storage engines, indexing, transactions and distributed consistency.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V05 — AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V18 — CMU 15-445/645 Intro to Database Systems — official schedule](https://15445.courses.cs.cmu.edu/fall2026/schedule.html) — Database internals, indexing, transactions and lecture materials.

### Technical documentation / papers

- [R24 — PostgreSQL monitoring statistics documentation](https://www.postgresql.org/docs/current/monitoring-stats.html) — Connections, wait events and activity.
- [R27 — Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- [R28 — AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- [R29 — Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

[Week 06 full bibliography](../BIBLIOGRAPHY.md#week-06) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
