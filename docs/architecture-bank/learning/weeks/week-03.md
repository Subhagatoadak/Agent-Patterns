# Week 03 · Exact, semantic and model context caching

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Authorization, semantic false hits, cache eligibility/TTL and model cost. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 08 — Exact response cache](../topics/08-exact-response-cache.md) · [Architecture](../../patterns/08-exact-response-cache/README.md) · [Incidents](../../incidents/patterns/08-exact-response-cache.md)
- [Topic 09 — Semantic response cache](../topics/09-semantic-response-cache.md) · [Architecture](../../patterns/09-semantic-response-cache/README.md) · [Incidents](../../incidents/patterns/09-semantic-response-cache.md)
- [Topic 10 — Prompt-prefix / context caching](../topics/10-prompt-prefix-context-caching.md) · [Architecture](../../patterns/10-prompt-prefix-context-caching/README.md) · [Incidents](../../incidents/patterns/10-prompt-prefix-context-caching.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W03-01 · Integrated senior/principal design case

**Question:** 100 RPS, 60% exact cache hits, semantic cache can hit 30% of remaining but 2% false hit among semantic hits. Provider prefix caching eligible on remaining misses. Design correct cache economics and safety.

**Model answer:** Exact misses 40/s; semantic candidates 12/s; 28/s fresh calls if all semantic hits accepted. Incorrect semantic result expectation 0.24/s (approximately 14.4/min) under assumed measured false-hit rate; unacceptable for sensitive tasks. Restrict semantic to low-risk calibrated scope/hard constraints and current auth; consider exact/retrieval cache only. Context prefix cache reduces computation on fresh model calls, model-specific usage/TTL; not response reuse. Key tenant/entitlement/policy/model/prompt/index/version, stampede control; measure precision/coverage/cost/latency and invalidation. Never hide facts with stale unauthorized hit.

### W03-02 · Tricky cross-question

**Question:** Source ACL updates take 10 minutes to propagate; can TTL 1 minute satisfy revocation?

**Model answer:** Not by itself. TTL expiry may regenerate using stale source/index rights. Enforce authoritative authorization/version on every hit/retrieval or fail closed until revocation reconciled. TTL is freshness convenience, not permission control.

## Deliverable and scoring

Build cache-key scope and version design; compare precision, hit/latency economics, invalidation and stampede behavior.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

### Video series, recordings and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V21 — AWS — Amazon Bedrock: Scaling Generative AI Applications](https://aws.amazon.com/video/watch/4e9bab90da9/) — Scaling inference and provider capacity.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Primary docs and papers

- [R30 — Azure Managed Redis semantic cache tutorial](https://learn.microsoft.com/en-us/azure/redis/tutorial-semantic-cache) — Semantic caching implementation; evaluate isolation and precision.
- [R31 — AWS Bedrock prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html) — Provider cache eligibility and semantics.
- [R32 — Google model context caching](https://docs.cloud.google.com/gemini/platform/models/capabilities/context-caching) — Provider context cache semantics.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-03)
