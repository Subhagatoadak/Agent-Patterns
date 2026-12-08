# Week 05 · GraphRAG, federated knowledge forests and ingestion lineage

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Graph vs vector vs relational storage, entity resolution, source authority, domain isolation and revocation. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 13 — GraphRAG and knowledge graph](../topics/13-graphrag-and-knowledge-graph.md) · [Architecture](../../patterns/13-graphrag-and-knowledge-graph/README.md) · [Incidents](../../incidents/patterns/13-graphrag-and-knowledge-graph.md)
- [Topic 16 — Federated retrieval and knowledge forest](../topics/16-federated-retrieval-and-knowledge-forest.md) · [Architecture](../../patterns/16-federated-retrieval-and-knowledge-forest/README.md) · [Incidents](../../incidents/patterns/16-federated-retrieval-and-knowledge-forest.md)
- [Topic 31 — AI knowledge ingestion and data lineage](../topics/31-ai-knowledge-ingestion-and-data-lineage.md) · [Architecture](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/README.md) · [Incidents](../../incidents/patterns/31-ai-knowledge-ingestion-and-data-lineage.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W05-01 · Integrated senior/principal design case

**Question:** Design a knowledge forest for three business units with 20M entities total, independent ACL and region constraints. Cross-unit questions require relationship evidence. One unit is unavailable and two have conflicting relations.

**Model answer:** Use tenant/domain-scoped ontology/entity resolution, source-bound edges with confidence/valid time, local graph traversal ACL each hop, bounded expansion and query timeout. Federated broker routes only authorized domains with scoped identity, parallel subqueries, minimal authorized evidence and source versions, fusion/dedup and conflict/coverage policy. For missing/contradictory mandatory facts abstain or route designated authority; don't export raw data to central graph by default. Graph vs relation/keyword RAG based on actual query paths. Implement ingestion outbox/generation/tombstones, reconcile and validate ACL/citation.

### W05-02 · Tricky cross-question

**Question:** A hidden entity is not returned, but a path length reveals association. Is filtering final nodes enough?

**Model answer:** No. Intermediate path and existence can disclose sensitive relationship; enforce per-vertex/edge entitlement during traversal and suppress derived aggregates/path signals as required. Test negative paths.

## Deliverable and scoring

Design ontology and versioned entity/edge provenance, bounded graph traversal, distributed retrieval and lineage.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B11 — Robinson, Ian, Webber, Jim & Eifrem, Emil. Graph Databases (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/graph-databases-2nd/9781491930885/) — Graph modeling, relationship patterns and database choices.
- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

### Video series, recordings and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V07 — AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- [V13 — Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- [V20 — Microsoft — Build Smarter Agents with Azure AI Search](https://learn.microsoft.com/en-us/shows/azure-essentials-show/build-smarter-agents-with-azure-ai-search) — Agentic retrieval.

### Primary docs and papers

- [R09 — Edge et al. From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) — Graph-based retrieval/summarization approach.
- [R27 — Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- [R28 — AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- [R29 — Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-05)
