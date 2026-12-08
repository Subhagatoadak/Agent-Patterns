# Week 06 · Databases, polyglot consistency, text-to-SQL and memory

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

DB connection pools, consistency, source-of-truth, data minimization and lifecycle. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 17 — Governed text-to-SQL and BI](../topics/17-governed-text-to-sql-and-bi.md) · [Architecture](../../patterns/17-governed-text-to-sql-and-bi/README.md) · [Incidents](../../incidents/patterns/17-governed-text-to-sql-and-bi.md)
- [Topic 18 — Long-term memory with consent](../topics/18-long-term-memory-with-consent.md) · [Architecture](../../patterns/18-long-term-memory-with-consent/README.md) · [Incidents](../../incidents/patterns/18-long-term-memory-with-consent.md)
- [Topic 35 — Polyglot persistence for enterprise AI](../topics/35-polyglot-persistence-for-enterprise-ai.md) · [Architecture](../../patterns/35-polyglot-persistence-for-enterprise-ai/README.md) · [Incidents](../../incidents/patterns/35-polyglot-persistence-for-enterprise-ai.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W06-01 · Integrated senior/principal design case

**Question:** Create data model for analytics assistant with SQL source, document state, object corpus, cache, vector/graph and long-term memory. At 200 RPS each request uses two DB ops with avg 100ms held time; pool total 100. User requests deletion and memory corrections.

**Model answer:** Steady DB query occupancy≈200×2×0.1=40 connections, ideal capacity headroom but pool/transactions/tail/locks/replicas matter. Do not hold DB across inference. Define canonical IDs/authority, row auth and typed semantic metrics, read-only/AST/cost caps, structured memory purpose/source/expiry; derived cache/vector/graph versioned and query-time ACL. Outbox/tombstone propagate deletion, backup restore applies tombstones, audit exceptions assessed. Minimize stores if PostgreSQL+pgvector/FTS suffices; managed choices across GCP/AWS/Azure benchmarked by real consistency and access patterns.

### W06-02 · Tricky cross-question

**Question:** SQL transaction committed, vector write failed. Can you rollback SQL automatically?

**Model answer:** Not automatically. Source is authoritative, derived index eventually reconciled with outbox/stable version and fail-closed stale access. Reversing business record can corrupt state; use explicit compensatable business action only if authorized.

## Deliverable and scoring

Design canonical schema, semantic metrics, read-only query guard, deletion propagation and recovery manifest.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B04 — Petrov, Alex. Database Internals. O’Reilly.](https://www.oreilly.com/library/view/database-internals/9781492040330/) — Storage engines, indexing, transactions and distributed consistency.
- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

### Video series, recordings and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V05 — AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V18 — CMU 15-445/645 Intro to Database Systems — official schedule](https://15445.courses.cs.cmu.edu/fall2026/schedule.html) — Database internals, indexing, transactions and lecture materials.

### Primary docs and papers

- [R24 — PostgreSQL monitoring statistics documentation](https://www.postgresql.org/docs/current/monitoring-stats.html) — Connections, wait events and activity.
- [R27 — Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- [R28 — AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- [R29 — Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-06)
