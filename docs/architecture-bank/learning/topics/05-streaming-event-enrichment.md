# Topic 05 · Streaming event enrichment

[Course index](../README.md) · [Week 02](../weeks/week-02.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Stream log and event-time processing support out-of-order/replay, windowing, checkpoints and partitioning. AI per raw event can be prohibitively expensive; aggregate or route uncertain events only.

**Architecture use case:** Enrich high-volume operational events with AI labels or anomaly explanations.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/05-streaming-event-enrichment/gcp.md) · [Diagram](../../patterns/05-streaming-event-enrichment/gcp.svg) | [Blueprint](../../patterns/05-streaming-event-enrichment/aws.md) · [Diagram](../../patterns/05-streaming-event-enrichment/aws.svg) | [Blueprint](../../patterns/05-streaming-event-enrichment/azure.md) · [Diagram](../../patterns/05-streaming-event-enrichment/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/05-streaming-event-enrichment/README.md) · [Incident runbook](../../incidents/patterns/05-streaming-event-enrichment.md) · [Fault-location image](../../incidents/patterns/05-streaming-event-enrichment.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Streaming log | Pub/Sub / Managed Service for Apache Kafka | Kinesis Data Streams / MSK | Event Hubs |
| Stream processor | Dataflow | Managed Service for Apache Flink | Azure Stream Analytics / Flink |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T05-01 · Worked architecture scenario

**Question:** 50k events/min arrive; 2% uncertain need model, each 800 input tokens. Compute input TPM and effect if every event calls model.

**Model answer:** 1,000 model calls/min×800=800k input TPM; all events 40M TPM (50x). Output, retries and bursts extra. Buffer uncertain stream, cap concurrency, prefilter deterministic labels and monitor lag. Window/aggregate if accuracy allows; when model unavailable publish explicit provisional labels and retain source for backfill.

### T05-02 · Principal / staff-level design

**Question:** Compare event-time vs processing-time for a compliance dashboard with late data and versioned AI outputs.

**Model answer:** Event-time windows reflect source occurrence; use watermark and allowed lateness, timestamp validation and late correction/versioned aggregates. Processing-time is simpler but can misrepresent historical period. Durable checkpoints and idempotent sink by event ID/source version; handle state reprocessing. For audit use deterministic metrics and separate LLM explanations. Recompute impacted windows on approved replay, not overwrite history blindly.

### T05-03 · Tricky interview question

**Question:** Does 'exactly once' stream processing guarantee exactly one Bedrock/Gemini/Foundry invocation?

**Model answer:** No. Guarantees typically apply within engine/supported source/sink contracts. External model calls can duplicate and cost more after crash; idempotent output ledger and budget handle side effects.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T05-04 · P1 incident interview — Event lateness and out-of-order enrichment

**Question:** You own this architecture. Symptom: Late arrivals exceed watermark, duplicate labels, window revisions. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Uneven partitions, clock skew, stream retry or incorrect timestamp selection.

- **Impact / blast radius:** Affected windows/keys; incorrect aggregated reports.
- **Diagnose safely:** Compare source event-time vs ingest-time, partition offset, watermark lag and checkpoint state.
- **Contain / immediate mitigation:** Pause final publication for affected window; mark reports provisional.
- **Recovery and fallback:** Replay from checkpoint, recompute affected windows, version corrected outputs. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Event-time processing, bounded lateness, deterministic aggregation and event IDs.
- **Architectural alternative:** Batch recomputation for nonurgent reporting.
- **Verification challenge:** Inject delayed/duplicate events across partitions and compare expected aggregates.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T05-05 · P1 incident interview — Per-event inference causes cost and quota runaway

**Question:** You own this architecture. Symptom: Token rate and cost increase faster than unique events; queue lag. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unfiltered every-event calls, retries or large context from unbounded window.

- **Impact / blast radius:** All stream-enrichment consumers and budget pool.
- **Diagnose safely:** Count model invocations per source ID, token distribution, batch size, retry rate and budget.
- **Contain / immediate mitigation:** Disable optional enrichment, use rules and rate limits; preserve raw stream.
- **Recovery and fallback:** Resume only approved sampled/aggregated calls; backfill bounded cohorts. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Pre-filter, window/batch, per-event/model budgets and usage alarms.
- **Architectural alternative:** Deterministic classifier or small specialized model.
- **Verification challenge:** Replay burst with duplicate events and assert max spend and lag thresholds.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T05-06 · P1 incident interview — Warehouse sink write failures or duplicate rows

**Question:** You own this architecture. Symptom: Sink rejects schema, duplicate event keys, rising write error. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Schema evolution, partition contention, checkpoint/commit mismatch.

- **Impact / blast radius:** Analytics partitions consuming enriched events.
- **Diagnose safely:** Check sink error class, schema registry, partition and offset/commit watermark.
- **Contain / immediate mitigation:** Stop faulty sink writes; retain source log and checkpoint.
- **Recovery and fallback:** Apply compatible schema migration, dedup keyed merge, replay affected partitions. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned schema, idempotent sink, data quality checks and reconciliation.
- **Architectural alternative:** Object-buffer batch loads rather than per-event writes.
- **Verification challenge:** Kill sink after write before checkpoint; verify replay does not duplicate row.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Inject late and reordered records, duplicate checkpoint recovery and 2× burst; compare stream and batch truth.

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
