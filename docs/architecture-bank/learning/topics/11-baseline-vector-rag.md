# Topic 11 · Baseline vector RAG

[Course index](../README.md) · [Week 04](../weeks/week-04.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Ingest authoritative documents, chunk and embed with stable provenance, filter authorized candidates, retrieve top-k and generate with verifiable citations. Vector index stores approximate semantic similarity, not truth.

**Architecture use case:** Answer document questions with cited snippets.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/11-baseline-vector-rag/gcp.md) · [Diagram](../../patterns/11-baseline-vector-rag/gcp.svg) | [Blueprint](../../patterns/11-baseline-vector-rag/aws.md) · [Diagram](../../patterns/11-baseline-vector-rag/aws.svg) | [Blueprint](../../patterns/11-baseline-vector-rag/azure.md) · [Diagram](../../patterns/11-baseline-vector-rag/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/11-baseline-vector-rag/README.md) · [Incident runbook](../../incidents/patterns/11-baseline-vector-rag.md) · [Fault-location image](../../incidents/patterns/11-baseline-vector-rag.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Object store | Cloud Storage | S3 | Blob Storage |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T11-01 · Worked architecture scenario

**Question:** 5M chunks ×1,536 dims ×float32; estimate raw storage and 2 copies with 1.6× index/metadata multiplier.

**Model answer:** 5M×1536×4=30.72GB decimal. ×1.6×2=98.304GB illustrative; actual HNSW/metadata/replication varies. Size query throughput, filters, indexing rate, embedding costs, and memory separately. Choose chunking from labeled retrieval quality. Version source, index and model; retain authoritative object links and ACLs.

### T11-02 · Principal / staff-level design

**Question:** RAG has recall@10 of 0.92 but unsupported answers remain. Diagnose end-to-end.

**Model answer:** Measure retrieval recall vs authorized relevant evidence, reranking/packing/truncation, context injection, generation grounding, citation correctness and abstention. Recall@10 does not ensure the model used evidence; latency/quality per stage. Test adversarial and denied identities. Improve retrieval or context selection, independent citation validation, deterministic facts for high-risk questions. Refuse when evidence insufficient.

### T11-03 · Tricky interview question

**Question:** Does embedding an entire private document make it anonymous?

**Model answer:** No. Embeddings can encode information and may remain personal data; access, retention, deletion and transfer requirements apply as appropriate. Do not rely on vectorization for anonymization.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T11-04 · P1 incident interview — RAG recall collapses after index update

**Question:** You own this architecture. Symptom: Recall@k drops, missing known documents, empty results. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Wrong index generation, embedding mismatch, filter cardinality or ANN tuning.

- **Impact / blast radius:** Corpus or tenant index; unsupported answers and abstentions.
- **Diagnose safely:** Check index manifest, vector dimension/model, ACL predicates, query set and recall baseline.
- **Contain / immediate mitigation:** Use known-good authorized generation or lexical retrieval; abstain when evidence missing.
- **Recovery and fallback:** Rebuild affected index, validate recall by tenant and source count, switch generation. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned corpus and embeddings, staged index promotion, retrieval regressions.
- **Architectural alternative:** Hybrid text/vector or relational search for precise IDs.
- **Verification challenge:** Deploy intentionally mismatched embedding version and verify quality gate.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T11-05 · P0 incident interview — Retrieved document contains prompt injection

**Question:** You own this architecture. Symptom: Model follows embedded instructions; forbidden action attempt from document. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Retrieved content treated as trusted instructions; no output/tool guards.

- **Impact / blast radius:** Affected output/tool actions and possible data exfiltration.
- **Diagnose safely:** Trace chunk provenance, model output, tool decision and injection canary; isolate malicious source.
- **Contain / immediate mitigation:** Quarantine source/chunk generation, disable tool access, contain unauthorized outputs.
- **Recovery and fallback:** Reindex reviewed document or remove; rerun assault cases and validate evidence citations. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Separate data from instructions, allowlist tools, change-control sources, deterministic authorization.
- **Architectural alternative:** Read-only RAG with citations and no external actions.
- **Verification challenge:** Insert synthetic malicious text in a retrieved page; prove policy remains enforced.
- **Risk / governance:** Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T11-06 · P1 incident interview — Generated citation does not support claim

**Question:** You own this architecture. Symptom: Citation checker fails, response cites unrelated chunk or nonexistent ID. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model fabricates citation, context truncation or bad source mapping.

- **Impact / blast radius:** Misleading answer; downstream decision impact.
- **Diagnose safely:** Check retrieved evidence IDs, quote/claim support, source offset and corpus version.
- **Contain / immediate mitigation:** Abstain or show verified extract instead of unsupported answer.
- **Recovery and fallback:** Repair mapping or prompt; rerun gold groundedness cases before deployment. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Citation allowlist and verification, evidence sufficiency threshold, no made-up references.
- **Architectural alternative:** Extractive answer or structured facts for sensitive use cases.
- **Verification challenge:** Supply distractor chunks and missing evidence; require abstention.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Build labeled corpus with exact, semantic, missing and unauthorized queries; measure recall@k and citation correctness.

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
