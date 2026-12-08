# Topic 12 · Hybrid RAG and reranking

[Course index](../README.md) · [Week 04](../weeks/week-04.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Lexical search handles exact terms/IDs; semantic retrieval handles related language. Fuse ranked candidates and rerank within budget; score scales need not match. Authorization filters precede candidate ranking.

**Architecture use case:** Handle exact product identifiers and semantic questions together.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/12-hybrid-rag-with-reranking/gcp.md) · [Diagram](../../patterns/12-hybrid-rag-with-reranking/gcp.svg) | [Blueprint](../../patterns/12-hybrid-rag-with-reranking/aws.md) · [Diagram](../../patterns/12-hybrid-rag-with-reranking/aws.svg) | [Blueprint](../../patterns/12-hybrid-rag-with-reranking/azure.md) · [Diagram](../../patterns/12-hybrid-rag-with-reranking/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/12-hybrid-rag-with-reranking/README.md) · [Incident runbook](../../incidents/patterns/12-hybrid-rag-with-reranking.md) · [Fault-location image](../../incidents/patterns/12-hybrid-rag-with-reranking.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Hybrid retrieval | AlloyDB pgvector + text search or Vector Search + text retriever | OpenSearch lexical + vector search | Azure AI Search hybrid search |
| Retrieval reranker | Cloud Run reranker / ranking endpoint | Bedrock rerank supported model / ECS | AI Search semantic ranker / custom reranker |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Object store | Cloud Storage | S3 | Blob Storage |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T12-01 · Worked architecture scenario

**Question:** For query X, lexical ranks doc A=1, B=3; vector ranks A=4, B=1. With RRF k=60 compare scores.

**Model answer:** A=1/61+1/64≈0.03202, B=1/63+1/61≈0.03227; B slightly higher. A hard exact-ID constraint may override fusion when query demands exact identifier. Limit top candidates, evaluate nDCG/recall and p95. Fuse only compatible authorized generations; rerank if measurable value justifies cost.

### T12-02 · Principal / staff-level design

**Question:** Hybrid index returns different versions in lexical and vector stores, reranker is slow, and one tenant has sparse access. Design robust retrieval.

**Model answer:** Versioned coordinated generations or authoritative ACL+source version gate, never fuse stale unauthorized candidates. Query class routing (exact ID vs semantic); per-stage deadlines, bounded top-N, authorized base retrieval fallback or abstain if quality bar not met. Benchmark recall/precision across filter cardinality; tail latency and cost. Single hybrid engine may simplify consistency; still test ACL behavior.

### T12-03 · Tricky interview question

**Question:** If both lexical and vector search return the same doc, is it independently corroborated?

**Model answer:** No. Both are retrieval methods for the same source; duplicate evidence isn't independent confirmation. Preserve source/version, dedup and verify factual support.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T12-04 · P1 incident interview — Hybrid fusion favors incorrect IDs

**Question:** You own this architecture. Symptom: Lower precision for SKU/account ID; exact-match result ranked below near semantic match. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Fusion weights, analyzer/tokenization or filters mismatched.

- **Impact / blast radius:** Specific exact-identifier or numeric queries fail.
- **Diagnose safely:** Compare lexical/vector candidate sets, exact field matches, RRF scores and labeled cases.
- **Contain / immediate mitigation:** Use exact-match route for ID queries; cap hybrid rollout.
- **Recovery and fallback:** Fix field analyzer/filter or fusion weights, validate by query class. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Query classifier, keyword exact fields, retrieval metrics by type.
- **Architectural alternative:** Pure lexical or relational lookup for exact IDs.
- **Verification challenge:** Test same-looking product identifiers and require exact match.
- **Risk / governance:** Supply-chain risk; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T12-05 · P1 incident interview — Reranker timeout breaks otherwise healthy RAG

**Question:** You own this architecture. Symptom: Reranker timeouts and queue wait; base retrieval healthy. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Candidate fanout too large, service throttling or poorly allocated deadline.

- **Impact / blast radius:** All requests using slow reranker; p95/p99 degrade.
- **Diagnose safely:** Measure base retrieval vs rerank durations, candidate count, endpoint errors and remaining deadline.
- **Contain / immediate mitigation:** Disable optional rerank if approved; return authorized base results if quality meets threshold or abstain.
- **Recovery and fallback:** Reduce top-N and concurrency, benchmark quality/lateness, restore gradually. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-stage latency budget, breaker, quality-aware fallback.
- **Architectural alternative:** Use simpler scoring or cached reranking for stable low-risk content.
- **Verification challenge:** Delay reranker beyond deadline and assert controlled fallback.
- **Risk / governance:** Unbounded consumption. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T12-06 · P1 incident interview — Lexical and vector indices diverge

**Question:** You own this architecture. Symptom: Same document version has differing index counts or stale lexical hit. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dual writes without reconciliation, refresh skew, failed embedding update.

- **Impact / blast radius:** Queries expose stale/missing candidate sets.
- **Diagnose safely:** Inspect source manifest, lexical/vector generations, watermark and failed item IDs.
- **Contain / immediate mitigation:** Do not fuse incompatible generations; use verified authorized index if permitted.
- **Recovery and fallback:** Reconcile and promote coordinated generation after checks. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Outbox/CDC, stable IDs, generation-aware fusion and tombstone propagation.
- **Architectural alternative:** Single hybrid engine where supported.
- **Verification challenge:** Fail one index write, verify mixed-generation results not served.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Evaluate exact IDs, paraphrases and sparse ACL; inject rerank timeout and index generation divergence.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- [B10 — Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.

### Videos, series and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V07 — AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- [V13 — Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R08 — Lewis et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) — Foundational RAG paper; not a production deployment guide.
- [R04 — Google Cloud generative AI architecture guides](https://docs.cloud.google.com/architecture/genai-overview) — Provider GenAI reference architectures.
- [R05 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/) — GenAI workload review.
- [R06 — Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) — Architecture and AI reference designs.

[Week 04 full bibliography](../BIBLIOGRAPHY.md#week-04) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
