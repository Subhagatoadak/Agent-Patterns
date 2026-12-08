# Week 02 · Event-driven architecture, streams, batch and CDC

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Backpressure, ordering, idempotency, watermarks, capacity, source-of-truth and incremental indexing. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 03 — Event-triggered file processing](../topics/03-event-triggered-file-processing.md) · [Architecture](../../patterns/03-event-triggered-file-processing/README.md) · [Incidents](../../incidents/patterns/03-event-triggered-file-processing.md)
- [Topic 05 — Streaming event enrichment](../topics/05-streaming-event-enrichment.md) · [Architecture](../../patterns/05-streaming-event-enrichment/README.md) · [Incidents](../../incidents/patterns/05-streaming-event-enrichment.md)
- [Topic 06 — Scheduled batch inference](../topics/06-scheduled-batch-inference.md) · [Architecture](../../patterns/06-scheduled-batch-inference/README.md) · [Incidents](../../incidents/patterns/06-scheduled-batch-inference.md)
- [Topic 07 — CDC-driven incremental indexing](../topics/07-cdc-driven-incremental-indexing.md) · [Architecture](../../patterns/07-cdc-driven-incremental-indexing/README.md) · [Incidents](../../incidents/patterns/07-cdc-driven-incremental-indexing.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W02-01 · Integrated senior/principal design case

**Question:** A global file pipeline receives 800 events/s during 15-minute burst; base capacity 500/s, normal arrival 300/s. Events may duplicate, reorder, status updates and deletes must be reflected. Size backlog and design replay.

**Model answer:** Burst backlog grows 300×900=270k; normal net drain 200/s →1,350s=22.5 min if capacity stable. Separate router, queue or stream, parser and model, stable source generation/operation ID, durable ledger, ack after commit, DLQ poison without blind redrive. CDC/outbox with checkpoints, monotonic version and tombstone, query authorization fail closed; staged index publish and reconcile. Batch replay only missing authorized cohorts. Compare Pub/Sub+Eventarc, EventBridge/SQS/Kinesis, Event Grid/Service Bus/Event Hubs; delivery contracts vary, same business invariants.

### W02-02 · Tricky cross-question

**Question:** The queue says exactly once; a document's external effect happened twice. Is provider lying?

**Model answer:** Not necessarily: exactly-once delivery applies to supported scope and conditions, not arbitrary side effects. Inspect external commit, ack/lease and idempotency ledger; reconcile uncertain action and fix commit boundary.

## Deliverable and scoring

Build synthetic event pipeline with source versions, idempotency ledger, duplicate/reorder test, DLQ and replay plan.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B02 — Hohpe, Gregor & Woolf, Bobby. Enterprise Integration Patterns. Addison-Wesley.](https://www.enterpriseintegrationpatterns.com/books1.html) — Messaging, routing, channels, idempotency and integration patterns.
- [B03 — Akidau, Tyler, Chernyak, Slava & Lax, Reuven. Streaming Systems. O’Reilly.](https://www.oreilly.com/library/view/streaming-systems/9781491983867/) — Event time, watermarks, correctness, state and replay.

### Video series, recordings and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V06 — AWS — Event-Driven Architecture for Scalable Applications](https://aws.amazon.com/video/watch/1c87c2685c3/) — Event routing, asynchronous designs and scalability.
- [V12 — Microsoft — choosing Azure messaging services](https://learn.microsoft.com/en-us/shows/azure-friday/how-to-choose-azure-services-for-working-with-messages-in-your-application) — Contrast Event Grid, Service Bus and related messaging choices.
- [V17 — MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.

### Primary docs and papers

- [R07 — Akidau et al. The Dataflow Model](https://research.google/pubs/the-dataflow-model-a-practical-approach-to-balancing-correctness-latency-and-cost-in-massive-scale-unbounded-out-of-order-data-processing/) — Streaming correctness and trade-offs.
- [R33 — Google Cloud event-driven architecture with Pub/Sub](https://docs.cloud.google.com/solutions/event-driven-architecture-pubsub) — Event pipeline.
- [R34 — AWS event-driven architecture for serverless AI](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/event-driven-architecture.html) — Event pipelines and AI.
- [R35 — Azure event-driven architecture](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven) — Event architecture and trade-offs.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-02)
