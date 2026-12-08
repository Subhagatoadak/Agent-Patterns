# Week 04 · RAG, hybrid ranking and multimodal evidence

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Chunking, ANN, lexical ranking, reranking, OCR and verifiable generation. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 11 — Baseline vector RAG](../topics/11-baseline-vector-rag.md) · [Architecture](../../patterns/11-baseline-vector-rag/README.md) · [Incidents](../../incidents/patterns/11-baseline-vector-rag.md)
- [Topic 12 — Hybrid RAG with reranking](../topics/12-hybrid-rag-with-reranking.md) · [Architecture](../../patterns/12-hybrid-rag-with-reranking/README.md) · [Incidents](../../incidents/patterns/12-hybrid-rag-with-reranking.md)
- [Topic 14 — Multimodal document RAG](../topics/14-multimodal-document-rag.md) · [Architecture](../../patterns/14-multimodal-document-rag/README.md) · [Incidents](../../incidents/patterns/14-multimodal-document-rag.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W04-01 · Integrated senior/principal design case

**Question:** Design RAG over 8M chunks, 1,536 float32 dims, 1.7× index/metadata overhead, 2 copies, p95 target 2s and mixed exact IDs/chart queries. Explain sizing and quality.

**Model answer:** Raw vectors 49.152GB; estimate 167.1168GB including stated factors. Actual engine costs/replicas/index build and filtered ANN QPS must be benchmarked. Source objects/version/ACL, chunk and OCR coordinates/table schema, hybrid lexical/vector for identifiers, bounded reranking and context, strict citation/grounding validator. Route charts to authorized image crops/structured values; evaluate modality recall, numeric accuracy and cross-tenant negative tests. Deadline stage budget and authorized fallback lexical/extractive or abstain. Compare all cloud vector/search options using representative benchmark.

### W04-02 · Tricky cross-question

**Question:** Retriever recall@k high but hallucination persists; change to bigger model first?

**Model answer:** No. Isolate retrieval, rerank/packing, context truncation, injection, generation and citation support. Improve failing stage, apply evidence minimum/deterministic numeric checks; model substitution only measured conformance.

## Deliverable and scoring

Create labeled evaluation set, estimate embedding index storage, draw ingestion/query flows and test citation/ACL.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- [B10 — Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.
- [B04 — Petrov, Alex. Database Internals. O’Reilly.](https://www.oreilly.com/library/view/database-internals/9781492040330/) — Storage engines, indexing, transactions and distributed consistency.

### Video series, recordings and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V07 — AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- [V13 — Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Primary docs and papers

- [R08 — Lewis et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) — Foundational RAG paper; not a production deployment guide.
- [R04 — Google Cloud generative AI architecture guides](https://docs.cloud.google.com/architecture/genai-overview) — Provider GenAI reference architectures.
- [R05 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/) — GenAI workload review.
- [R06 — Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) — Architecture and AI reference designs.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-04)
