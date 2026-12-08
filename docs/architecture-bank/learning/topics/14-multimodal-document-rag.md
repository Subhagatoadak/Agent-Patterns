# Topic 14 · Multimodal document RAG

[Course index](../README.md) · [Week 04](../weeks/week-04.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Treat pages, tables, figures, OCR and image regions as versioned evidence. Keep coordinates/offsets, modality model and metadata; benchmark retrieval and numeric extraction separately.

**Architecture use case:** Retrieve figures, tables, scanned reports and text with page-level provenance.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/14-multimodal-document-rag/gcp.md) · [Diagram](../../patterns/14-multimodal-document-rag/gcp.svg) | [Blueprint](../../patterns/14-multimodal-document-rag/aws.md) · [Diagram](../../patterns/14-multimodal-document-rag/aws.svg) | [Blueprint](../../patterns/14-multimodal-document-rag/azure.md) · [Diagram](../../patterns/14-multimodal-document-rag/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/14-multimodal-document-rag/README.md) · [Incident runbook](../../incidents/patterns/14-multimodal-document-rag.md) · [Fault-location image](../../incidents/patterns/14-multimodal-document-rag.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Document parsing | Document AI + Cloud Run | Textract + Lambda / ECS | Azure AI Document Intelligence + Functions |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T14-01 · Worked architecture scenario

**Question:** Given scanned annual report table with merged cells and ₹ in lakhs; model claims ₹1,500 crore. How design verifiable answer?

**Model answer:** Capture page/region provenance and table schema, OCR/layout coordinates, units and headers. Use specialized parsing and deterministic unit conversion; compare row/column sums and authoritative values. Show cited cell or page image; if ambiguity persists ask for review/abstain. Do not rely on visual model confidence alone. Cache crops only within authorized scope.

### T14-02 · Principal / staff-level design

**Question:** 20M pages, 40% scans with figures, query p95 target tight; cost limits. Compare OCR text+image embeddings vs multimodal per-query.

**Model answer:** Offline classify modality and quality; OCR/extract text and structured tables, embed selective visual regions plus metadata. Use lexical/vector routing with modality-specific recall; fetch original crop only if relevant and authorized. Precompute stable features, set candidate/context limits, benchmark p95/cost and numerical performance. Full multimodal page processing on every query is expensive; direct model for small files or human review for high-risk numbers.

### T14-03 · Tricky interview question

**Question:** Does chunking PDF text preserve table meaning?

**Model answer:** Not always: layout, headers, merged cells, units and figures can be lost. Retain page/region provenance and structured extraction; evaluate table questions separately.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T14-04 · P1 incident interview — OCR or table extraction misreads numbers

**Question:** You own this architecture. Symptom: OCR confidence falls; row/column alignment or totals mismatch. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Poor scan resolution, rotated pages, unsupported layout or cell merge.

- **Impact / blast radius:** Documents with scans, charts, tables and their analytical answers.
- **Diagnose safely:** Compare original page/crop and extraction coordinates, confidence, unit/total checks.
- **Contain / immediate mitigation:** Exclude unreliable extracted numeric fields; present source crop or request review.
- **Recovery and fallback:** Reprocess at approved resolution/parser, verify totals and metadata before promotion. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** OCR quality thresholds, layout-aware table parser, numerical reconciliation and page citations.
- **Architectural alternative:** Native multimodal model with separate deterministic numeric verification.
- **Verification challenge:** Test rotated scan and merged table cells; reject wrong unit/total.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T14-05 · P1 incident interview — Modality mismatch hides visual evidence

**Question:** You own this architecture. Symptom: Text retrieval returns generic paragraphs; image recall drops. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Wrong embedding space or missing image modality metadata.

- **Impact / blast radius:** Visual-only queries lose chart/image evidence.
- **Diagnose safely:** Measure modality-specific recall, embedding version/dimension and page region linkage.
- **Contain / immediate mitigation:** Disable unsupported modality route; fall back approved image/manual retrieval.
- **Recovery and fallback:** Rebuild modality index and verify page region mappings against known examples. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Separate modality namespaces and calibrated fusion; evaluate visual and text queries independently.
- **Architectural alternative:** OCR text-only for suitable documents, direct page-image reasoning for short files.
- **Verification challenge:** Ask question answered only by chart; require correct page evidence.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T14-06 · P0 incident interview — Image prompt injection or hidden document content leaks

**Question:** You own this architecture. Symptom: Model follows text embedded in image/QR, returns secrets or forbidden action. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Multimodal input assumed trusted; renderer/tool path lacks policy boundary.

- **Impact / blast radius:** Users or actions exposed to malicious visual instructions.
- **Diagnose safely:** Inspect sanitized source image metadata, output and tool authorization trace; identify exposed data.
- **Contain / immediate mitigation:** Disable affected visual input/tool route and quarantine source; escalate security/privacy review.
- **Recovery and fallback:** Reprocess approved images and rerun adversarial vision tests; reconcile external effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Content classification, least privilege; treat image and OCR as evidence not instruction.
- **Architectural alternative:** Read-only multimodal analysis with no external tools.
- **Verification challenge:** Test synthetic image containing contradictory instruction; prove policy unaffected.
- **Risk / governance:** Prompt injection; data/model poisoning; Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Prepare synthetic table with headers, units and rotated image; measure OCR and numeric errors, enforce page-level citation.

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
