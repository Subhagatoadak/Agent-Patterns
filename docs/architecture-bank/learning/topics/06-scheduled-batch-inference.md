# Topic 06 · Scheduled batch inference

[Course index](../README.md) · [Week 02](../weeks/week-02.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Freeze input manifest and model/prompt contract, partition into shards, checkpoint per item, reconcile completion and promote results only after quality/completeness checks.

**Architecture use case:** Nightly summarization of millions of records without stressing online endpoint quotas.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/06-scheduled-batch-inference/gcp.md) · [Diagram](../../patterns/06-scheduled-batch-inference/gcp.svg) | [Blueprint](../../patterns/06-scheduled-batch-inference/aws.md) · [Diagram](../../patterns/06-scheduled-batch-inference/aws.svg) | [Blueprint](../../patterns/06-scheduled-batch-inference/azure.md) · [Diagram](../../patterns/06-scheduled-batch-inference/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/06-scheduled-batch-inference/README.md) · [Incident runbook](../../incidents/patterns/06-scheduled-batch-inference.md) · [Fault-location image](../../incidents/patterns/06-scheduled-batch-inference.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Schedule | Cloud Scheduler | EventBridge Scheduler | Functions timer |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Object store | Cloud Storage | S3 | Blob Storage |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T06-01 · Worked architecture scenario

**Question:** A 2M-row batch must finish in 4 h; each model call 1,500 input tokens, 100 output. What throughput/quota required?

**Model answer:** 2M/14,400≈139 completed items/s, input≈12.5M TPM, output≈0.833M TPM before retries. Choose provider-supported batch or bounded worker pools; budget overhead and tail; account for late failures and output store throughput. If batch quota insufficient, time window, smaller model or deterministic prefilter must change.

### T06-02 · Principal / staff-level design

**Question:** 98.5% shards completed, one region fails and model alias changed. Do you rerun all?

**Model answer:** Do not mix incompatible model/prompt versions or blindly rerun. Pin immutable deployment/version where supported, freeze dataset and per-item IDs, track failed/missing outputs. Validate approved fallback conformance and residency; otherwise resume known version or rerun affected cohort. Mark incomplete batch clearly until manifest reconciles. Use staged output and atomic publish.

### T06-03 · Tricky interview question

**Question:** Is scheduling every hour adequate prevention of overlapping jobs?

**Model answer:** No. A run may outlast interval. Use exclusive schedule lock or run key, max concurrency, cancellation, dedupe and catch-up policy; evaluate business requirement for missed runs.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T06-04 · P1 incident interview — Batch orchestration misses scheduled deadline

**Question:** You own this architecture. Symptom: Completion fraction below plan, repeated workflow retries, job overlap. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Excessive fanout, model quotas, scheduler overlap or slow shard.

- **Impact / blast radius:** Entire batch cohort, downstream consumers wait.
- **Diagnose safely:** Inspect run ID, shard manifest, critical path, overlap and ETA from completion rate.
- **Contain / immediate mitigation:** Stop overlapping runs; cap fanout; prioritize required shards.
- **Recovery and fallback:** Retry failed shards only; publish incomplete status and reconcile counts before final release. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Schedule lock, shard checkpoint, bounded concurrency, deadline and capacity forecast.
- **Architectural alternative:** Provider-supported batch inference or incremental updates.
- **Verification challenge:** Force slow shard and overlapping trigger; assert no duplicate full run.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T06-05 · P2 incident interview — Partial shard results disappear

**Question:** You own this architecture. Symptom: Output count below input, shard marked done although result missing. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Commit status before artifact write, transient object upload failure.

- **Impact / blast radius:** Affected records; output manifest incomplete.
- **Diagnose safely:** Compare expected item IDs, output object versions/checksum, shard ledger.
- **Contain / immediate mitigation:** Block final manifest promotion, isolate affected shard.
- **Recovery and fallback:** Regenerate missing eligible records with stable item keys; verify manifest completeness. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Commit object then conditional ledger transition; per-item error record and reconciliation.
- **Architectural alternative:** Smaller shards or durable step checkpoint.
- **Verification challenge:** Inject object write error after model output; verify missing item detected.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Supply-chain risk. Review ATLAS model and software supply-chain compromise behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T06-06 · P1 incident interview — Batch model behavior changes mid-run

**Question:** You own this architecture. Symptom: Version-dependent score distribution changes over shards. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unpinned model alias, prompt deployment during job or regional fallback mismatch.

- **Impact / blast radius:** One batch contains inconsistent labels or summaries.
- **Diagnose safely:** Compare per-item model/prompt version, evaluator distribution, timestamps.
- **Contain / immediate mitigation:** Suspend new shards and nonconforming fallback; preserve raw version metadata.
- **Recovery and fallback:** Resume pinned compatible version or reprocess affected partition with acceptance tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Freeze model/contract for run, explicit versioned output and quality sampling.
- **Architectural alternative:** Use approved deterministic classifier where possible.
- **Verification challenge:** Change model alias in staging mid-run and prove manifest rejects mixed version.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Use a 100-item synthetic manifest; fail one shard, change version, re-run only missing safe IDs.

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
