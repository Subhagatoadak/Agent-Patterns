# Topic 03 · Event-triggered file processing

[Course index](../README.md) · [Week 02](../weeks/week-02.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Events describe something occurred; queue delivers work; object generation/version and source checksum identify business input. At-least-once delivery is normal; exactly-once business effect needs application idempotency.

**Architecture use case:** Summarize or classify an uploaded PDF or image asynchronously.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/03-event-triggered-file-processing/gcp.md) · [Diagram](../../patterns/03-event-triggered-file-processing/gcp.svg) | [Blueprint](../../patterns/03-event-triggered-file-processing/aws.md) · [Diagram](../../patterns/03-event-triggered-file-processing/aws.svg) | [Blueprint](../../patterns/03-event-triggered-file-processing/azure.md) · [Diagram](../../patterns/03-event-triggered-file-processing/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/03-event-triggered-file-processing/README.md) · [Incident runbook](../../incidents/patterns/03-event-triggered-file-processing.md) · [Fault-location image](../../incidents/patterns/03-event-triggered-file-processing.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Event router | Eventarc | EventBridge | Event Grid |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Event handler | Cloud Run functions | Lambda | Azure Functions |
| Document parsing | Document AI + Cloud Run | Textract + Lambda / ECS | Azure AI Document Intelligence + Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T03-01 · Worked architecture scenario

**Question:** A PDF upload emits the same event three times, and first worker crashes after generating summary but before acknowledging. Design deduplication.

**Model answer:** Use operation key tenant+object ID+generation+pipeline version. Atomically claim ledger; stage result with stable key; conditional commit status after result integrity check; ack after durable outcome. Crash may still duplicate model cost when provider call outcome uncertain; avoid duplicate published result or write. Use lease/fencing and reconciliation, classify transient vs permanent parser failures, DLQ poison file. Queue additional events if quota constrained.

### T03-02 · Principal / staff-level design

**Question:** File is replaced and access revoked while old events remain in backlog; how guarantee safe retrieval and freshness?

**Model answer:** Use monotonically versioned source; each worker checks current authoritative version and eligibility, applies tombstones, never lets old version promote, segregates stage generation. Deny stale permission until validation, invalidate cache/index, reconcile manifest. Avoid race using version conditional commit or source snapshot at publication. Replay only approved source versions; retention rules control copies.

### T03-03 · Tricky interview question

**Question:** Does FIFO or exactly-once queue delivery imply exactly-once model call or database write?

**Model answer:** No. Delivery scope and downstream effects differ. External calls can commit before ack; use business operation idempotency, transaction/outbox where possible, reconciliation if outcome unknown.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T03-04 · P1 incident interview — Duplicate file events produce duplicate jobs

**Question:** You own this architecture. Symptom: Same object generation has multiple job IDs or repeated invoice/summary. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** At-least-once event delivery, retries after ack failure, missing unique operation key.

- **Impact / blast radius:** Affected object versions; duplicate model spend and output writes.
- **Diagnose safely:** Correlate event ID, object generation/checksum, job ledger and result commit timestamps.
- **Contain / immediate mitigation:** Pause duplicate workers for affected source; enforce unique operation key and skip committed outputs.
- **Recovery and fallback:** Reconcile canonical result, retain one committed version, account for possible duplicate model costs. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Transactional job claim, version-aware event idempotency, acknowledgment after durable state.
- **Architectural alternative:** Workflow engine with durable checkpoints; batch manifest for predictable feeds.
- **Verification challenge:** Replay identical event after successful model call and before ack; verify one commit.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T03-05 · P2 incident interview — Poison or unsupported PDF causes retry loop

**Question:** You own this architecture. Symptom: Parsing crashes or OOM; same message attempts increasing; DLQ grows. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Malformed file, decompression bomb, password protection or unsupported format.

- **Impact / blast radius:** Single document or entire queue if workers congested.
- **Diagnose safely:** Inspect file metadata, size, checksum and parser error code in isolated sandbox; check attempts and queue lag.
- **Contain / immediate mitigation:** Quarantine specific object; cap retries and concurrency; avoid parsing attacker file unsandboxed.
- **Recovery and fallback:** Review document, regenerate trusted file or route to approved alternate parser; replay only after fix. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** File type/size/page caps, sandbox, timeout, retry classification and DLQ alarms.
- **Architectural alternative:** Manual review or managed document parser with supported formats.
- **Verification challenge:** Submit corrupt and oversized synthetic documents; verify quarantine and unrelated throughput.
- **Risk / governance:** Prompt injection; data/model poisoning; Unbounded consumption. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T03-06 · P2 incident interview — Dead-letter messages accumulate unnoticed

**Question:** You own this architecture. Symptom: Nonzero DLQ plus expected vs committed file count divergence. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Missing alarm, permanent schema mismatch or exhausted retry budget.

- **Impact / blast radius:** Files in failed partition; downstream knowledge or reports stale.
- **Diagnose safely:** Inspect DLQ metadata, first/last failures, schema version and owning source; do not indiscriminately redrive.
- **Contain / immediate mitigation:** Stop broken producer/version; keep failed messages isolated and preserve event IDs.
- **Recovery and fallback:** Fix parser/schema, dry-run a sample, replay bounded authorized cohort and reconcile input/output manifest. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** DLQ ownership, age thresholds, replay approval, poison classification and reconciliation.
- **Architectural alternative:** Separate queue per feed to reduce blast radius.
- **Verification challenge:** Inject incompatible schema and verify DLQ page + approved replay procedure.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Simulate duplicate events, crash-after-write-before-ack, malformed file and old-version replay. Verify one committed result and quarantine.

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
