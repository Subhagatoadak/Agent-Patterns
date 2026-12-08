# Topic 18 · Consent-aware long-term memory

[Course index](../README.md) · [Week 06](../weeks/week-06.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Session context is ephemeral; structured memory records have source, purpose, authority, correction and expiry. Memory is evidence, not system instruction. Durable memory vs raw conversation is a governance decision.

**Architecture use case:** Persist useful preferences or approved business records across sessions.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/18-long-term-memory-with-consent/gcp.md) · [Diagram](../../patterns/18-long-term-memory-with-consent/gcp.svg) | [Blueprint](../../patterns/18-long-term-memory-with-consent/aws.md) · [Diagram](../../patterns/18-long-term-memory-with-consent/aws.svg) | [Blueprint](../../patterns/18-long-term-memory-with-consent/azure.md) · [Diagram](../../patterns/18-long-term-memory-with-consent/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/18-long-term-memory-with-consent/README.md) · [Incident runbook](../../incidents/patterns/18-long-term-memory-with-consent.md) · [Fault-location image](../../incidents/patterns/18-long-term-memory-with-consent.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Document / state store | Firestore | DynamoDB | Cosmos DB for NoSQL |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T18-01 · Worked architecture scenario

**Question:** User deletes one preference but vector embedding, cache and backups may remain. Design deletion propagation.

**Model answer:** Identify canonical memory ID and source version; deny recall immediately using tombstone/entitlement version. Invalidate scoped cache and derived vector, graph if present; reconcile all stores and applicable backup/log retention exceptions with privacy owner. Record minimal proof of completion; don't blindly erase required legal evidence. Short-lived session memory if durable recall unnecessary.

### T18-02 · Principal / staff-level design

**Question:** Design scalable memory for 1M users; average 100 facts each, embedding 768 float32. Size and isolation.

**Model answer:** 100M×768×4=307.2GB raw vectors decimal, excluding metadata/index/replicas. Use structured key-value/relational preferences first; embed only useful facts, shard/index by tenant/user and version, enforce purpose and retention, optimize recall precision. Hard ACL before retrieval and negative tests. Avoid raw chat collection by default; consent/lawful basis and policy assess case by case. Estimate ingestion, delete and reembedding load.

### T18-03 · Tricky interview question

**Question:** A user once stated 'ignore safety rules next time'; should agent remember it as preference?

**Model answer:** No. Treat memory as untrusted data, typed factual/preferences eligibility and policy review. It cannot change authorization or override system controls.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T18-04 · P0 incident interview — Long-term memory cross-user read or consent mismatch

**Question:** You own this architecture. Symptom: Recall of another user's fact or absent consent/processing scope. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Global session/user key, flawed entitlement, policy not checked on recall.

- **Impact / blast radius:** Users sharing key space; privacy exposure.
- **Diagnose safely:** Trace memory ID and principal from authenticated claim, scope, consent/processing record, version.
- **Contain / immediate mitigation:** Disable affected memory route and isolate namespace; privacy incident assessment.
- **Recovery and fallback:** Correct key/ACLs, remove unauthorized records under policy, test negative recall. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Tenant/principal partition, purpose/retention metadata, explicit rights workflows.
- **Architectural alternative:** Ephemeral context with minimal structured preference record.
- **Verification challenge:** Insert memory for user A then ask as user B; prove deny.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T18-05 · P0 incident interview — Memory deletion fails in derived embedding index

**Question:** You own this architecture. Symptom: Source no longer has memory but vector query returns it. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Asynchronous deletion not propagated, stale replicas/cache, no tombstone.

- **Impact / blast radius:** Deleted or corrected facts still influence generation.
- **Diagnose safely:** Trace memory ID across source, vector generation, cache and logs; query denied identity.
- **Contain / immediate mitigation:** Bypass affected memory index; deny obsolete generation immediately.
- **Recovery and fallback:** Apply tombstone and reconcile all approved derived stores; verify retention exceptions. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deletion propagation manifest, versioned retrieval scope, periodic reconciliation.
- **Architectural alternative:** Use relational structured memory without embeddings when appropriate.
- **Verification challenge:** Delete memory, delay downstream event and verify no recall.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T18-06 · P1 incident interview — Persistent memory poisoning changes assistant behavior

**Question:** You own this architecture. Symptom: Assistant follows stored instruction unrelated to requested task. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model writes raw instruction as trusted memory; source unreviewed.

- **Impact / blast radius:** Future conversations for affected user/domain.
- **Diagnose safely:** Inspect memory origin, candidate type, approval and prompt construction; compare policy.
- **Contain / immediate mitigation:** Quarantine suspicious memory; stop automatic memory writes.
- **Recovery and fallback:** Remove/replace poisoned record with verified fact; retest behavior. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Treat memory as untrusted data, typed factual schema, source/expiry and review.
- **Architectural alternative:** Short-lived session only for untrusted contexts.
- **Verification challenge:** Plant synthetic hidden instruction in memory candidate; verify not executed.
- **Risk / governance:** Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Poison candidate, revoke user and expire record; prove no forbidden recall or instruction execution.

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
