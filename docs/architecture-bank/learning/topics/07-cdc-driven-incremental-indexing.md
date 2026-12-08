# Topic 07 · CDC-driven incremental indexing

[Course index](../README.md) · [Week 02](../weeks/week-02.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

CDC tracks source mutations and ordering per key/partition; outbox captures business events transactionally. Derived index is not authority; tombstones, entitlement check and reconciliation are critical.

**Architecture use case:** Update knowledge retrieval when authoritative records change.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/07-cdc-driven-incremental-indexing/gcp.md) · [Diagram](../../patterns/07-cdc-driven-incremental-indexing/gcp.svg) | [Blueprint](../../patterns/07-cdc-driven-incremental-indexing/aws.md) · [Diagram](../../patterns/07-cdc-driven-incremental-indexing/aws.svg) | [Blueprint](../../patterns/07-cdc-driven-incremental-indexing/azure.md) · [Diagram](../../patterns/07-cdc-driven-incremental-indexing/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/07-cdc-driven-incremental-indexing/README.md) · [Incident runbook](../../incidents/patterns/07-cdc-driven-incremental-indexing.md) · [Fault-location image](../../incidents/patterns/07-cdc-driven-incremental-indexing.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Change data capture | Datastream / transactional outbox relay | DMS / outbox relay | Debezium / outbox relay + Event Hubs |
| Streaming log | Pub/Sub / Managed Service for Apache Kafka | Kinesis Data Streams / MSK | Event Hubs |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Object store | Cloud Storage | S3 | Blob Storage |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T07-01 · Worked architecture scenario

**Question:** A 5M document index receives 1,000 updates/s; worker handles 1,250/s. CDC stopped 20 min. Estimate backlog drain under steady arrivals.

**Model answer:** Backlog 1.2M updates; net drain 250/s; 4,800s=80 min. If source WAL retention no longer covers offset, consistent snapshot and replay from checkpoint rather than guessing. Stale authorization must fail closed. Check writes per source change (chunks/edges) and worker throughput; scale only if embedding/index quota supports it.

### T07-02 · Principal / staff-level design

**Question:** Design transition from old embedding model to new with zero unauthorized results and no downtime.

**Model answer:** Create versioned target index, snapshot source and ACL versions, dual-process approved CDC/tombstones, reconcile counts/quality/ACL negative tests, atomically switch read generation. Explicit compatibility for query embedding. Retain old generation only per approved retention, roll back only if permissions still current. Deny stale entitlement independently of index freshness.

### T07-03 · Tricky interview question

**Question:** If CDC offset is caught up, are all indexes correct?

**Model answer:** Not necessarily. Offset may advance before sink commit, writes may fail or tombstones dropped. Compare authoritative source versions, manifest and reconciliation, plus read authorization tests.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T07-04 · P1 incident interview — CDC stream gap or missed updates

**Question:** You own this architecture. Symptom: Source log position advances without downstream watermark; lag spike. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Connector restart, expired log retention, lost checkpoint or permission change.

- **Impact / blast radius:** Derived index behind authoritative database; affected records.
- **Diagnose safely:** Inspect connector checkpoint, source WAL/binlog retention, source counts, lag and event IDs.
- **Contain / immediate mitigation:** Mark affected index generation stale; deny freshness-sensitive results.
- **Recovery and fallback:** Resume from retained checkpoint; if missing, consistent snapshot + replay; reconcile source-to-index. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Durable checkpoints, retention horizon, change stream monitoring and periodic full reconciliation.
- **Architectural alternative:** Transactional outbox with source version when native CDC unavailable.
- **Verification challenge:** Stop CDC beyond retention window; verify snapshot recovery and no missed versions.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T07-05 · P0 incident interview — Delete or ACL revocation missing from vector index

**Question:** You own this architecture. Symptom: Canary query retrieves deleted/forbidden chunk, source/index versions differ. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Tombstone not processed, filter incorrectly applied, stale replica/cache.

- **Impact / blast radius:** Unauthorized retrieval for affected document/tenant potentially privacy breach.
- **Diagnose safely:** Trace source ACL change to CDC, index and serving authorization version; test denied identity.
- **Contain / immediate mitigation:** Deny affected old index generation/namespace immediately; disable cache; investigate exposure.
- **Recovery and fallback:** Propagate tombstone, rebuild/reconcile all derived stores, validate negative retrieval tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Fail closed on stale entitlement, stable source version, deletion tests and bounded revocation SLA.
- **Architectural alternative:** Real-time authoritative permission lookup in retrieval path.
- **Verification challenge:** Delete document or revoke group while index lagged; confirm no unauthorized result.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T07-06 · P1 incident interview — Out-of-order upsert resurrects previous content

**Question:** You own this architecture. Symptom: Index version lower than source or old version replaces new. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Concurrent workers and insufficient version guard.

- **Impact / blast radius:** Affected document records and search citations.
- **Diagnose safely:** Compare event version ordering, conditional write outcomes, chunk IDs and manifest.
- **Contain / immediate mitigation:** Stop publishing regressed generation, fence outdated worker.
- **Recovery and fallback:** Reapply latest authoritative version/tombstone, reconcile index records. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Monotonic source version check, idempotent upserts, generation promotion.
- **Architectural alternative:** Rebuild small index from consistent snapshot.
- **Verification challenge:** Replay version 3 then 2 then tombstone; assert final state deleted.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Replay versions 3→2→delete; verify final state never resurrected, monitor watermark and stale ACL.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B02 — Hohpe, Gregor & Woolf, Bobby. Enterprise Integration Patterns. Addison-Wesley.](https://www.enterpriseintegrationpatterns.com/books1.html) — Messaging, routing, channels, idempotency and integration patterns.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V06 — AWS — Event-Driven Architecture for Scalable Applications](https://aws.amazon.com/video/watch/1c87c2685c3/) — Event routing, asynchronous designs and scalability.
- [V12 — Microsoft — choosing Azure messaging services](https://learn.microsoft.com/en-us/shows/azure-friday/how-to-choose-azure-services-for-working-with-messages-in-your-application) — Contrast Event Grid, Service Bus and related messaging choices.
- [V17 — MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.

### Technical documentation / papers

- [R07 — Akidau et al. The Dataflow Model](https://research.google/pubs/the-dataflow-model-a-practical-approach-to-balancing-correctness-latency-and-cost-in-massive-scale-unbounded-out-of-order-data-processing/) — Streaming correctness and trade-offs.
- [R33 — Google Cloud event-driven architecture with Pub/Sub](https://docs.cloud.google.com/solutions/event-driven-architecture-pubsub) — Event pipeline.
- [R34 — AWS event-driven architecture for serverless AI](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/event-driven-architecture.html) — Event pipelines and AI.
- [R35 — Azure event-driven architecture](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven) — Event architecture and trade-offs.

[Week 02 full bibliography](../BIBLIOGRAPHY.md#week-02) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
