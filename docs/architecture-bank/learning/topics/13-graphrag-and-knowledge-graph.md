# Topic 13 · GraphRAG and knowledge graphs

[Course index](../README.md) · [Week 05](../weeks/week-05.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

A typed graph encodes entities, edges, provenance and valid time; GraphRAG combines retrieval of seed entities/evidence with bounded graph traversal. A knowledge graph is not automatically factual: extracted links require validation. Distinguish graph database transactional semantics from vector indexes.

**Architecture use case:** Answer relationship questions using entity resolution and graph traversal.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/13-graphrag-and-knowledge-graph/gcp.md) · [Diagram](../../patterns/13-graphrag-and-knowledge-graph/gcp.svg) | [Blueprint](../../patterns/13-graphrag-and-knowledge-graph/aws.md) · [Diagram](../../patterns/13-graphrag-and-knowledge-graph/aws.svg) | [Blueprint](../../patterns/13-graphrag-and-knowledge-graph/azure.md) · [Diagram](../../patterns/13-graphrag-and-knowledge-graph/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/13-graphrag-and-knowledge-graph/README.md) · [Incident runbook](../../incidents/patterns/13-graphrag-and-knowledge-graph.md) · [Fault-location image](../../incidents/patterns/13-graphrag-and-knowledge-graph.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Document parsing | Document AI + Cloud Run | Textract + Lambda / ECS | Azure AI Document Intelligence + Functions |
| Indexing worker | Cloud Run jobs / Dataflow | ECS tasks / Lambda | Container Apps jobs / Functions |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T13-01 · Worked architecture scenario

**Question:** Seed entity has average 12 neighbors and you allow 4 hops. Worst-case expansion without dedup or pruning? How bound it?

**Model answer:** 12+144+1,728+20,736=22,620 candidate edges/nodes at depths 1–4 under simplified tree assumption. Real graph has hubs/cycles. Limit edge types, depth, per-hop fanout, visited IDs, query timeout and total evidence budget. Enforce ACL on every vertex and edge, not only seed. Return verified partial paths or abstain; use relational joins for simple facts.

### T13-02 · Principal / staff-level design

**Question:** Entity C appears under two names across independent domains; one cross-domain path queries restricted info. How design entity resolution and evidence?

**Model answer:** Tenant-scoped canonical IDs, alias candidates with confidence and source, no automatic global merge. Validate ontology, merge decisions, version/time and evidence; maintain reversible mapping and local graph ACL. Bound traversal and avoid inferring hidden association from denied intermediate edges. Federate only authorized domain with minimal evidence and record coverage. Compare graph vs relational data model; choose based on access paths and consistency.

### T13-03 · Tricky interview question

**Question:** If graph returns a 3-hop path, is the conclusion true?

**Model answer:** Not necessarily. Edges may be inferred, stale, wrong, unsupported, or temporal context incompatible. Cite underlying document/record evidence; validate path validity/time and authorization. Distinguish asserted fact from inferred relationship.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T13-04 · P1 incident interview — Graph traversal fan-out explodes

**Question:** You own this architecture. Symptom: High node expansion, query timeout, CPU/memory spike. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unbounded hops, high-degree hubs, wildcard edges or generated query.

- **Impact / blast radius:** Graph query pool, other tenant queries share capacity.
- **Diagnose safely:** Inspect traversal plan, expansion count by hop, edge label and partition; compare high-degree seeds.
- **Contain / immediate mitigation:** Cancel affected read query if safe; enforce depth, path count and result limits.
- **Recovery and fallback:** Run constrained traversal with approved edge types; validate evidence sufficiency. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bound hops/fanout, read-only query templates, query cost budgets and precomputed neighborhoods.
- **Architectural alternative:** Relational joins or hybrid text retrieval for simple relationships.
- **Verification challenge:** Query a high-degree synthetic hub and verify bounded runtime and expansion.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T13-05 · P0 incident interview — Graph edge crosses tenant boundary

**Question:** You own this architecture. Symptom: Traversal returns hidden node/edge or leaked association. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Global entity merge, ACL filter applied only to seed not intermediate nodes.

- **Impact / blast radius:** Unauthorized path between otherwise isolated entities.
- **Diagnose safely:** Trace path and every vertex/edge entitlement, source version and merge logs.
- **Contain / immediate mitigation:** Disable affected graph partition and path query; preserve evidence and assess exposure.
- **Recovery and fallback:** Split/repair entities, regenerate authorized edges, test negative paths across all hops. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Tenant-scoped entity IDs and ACL on every traversal step; evidence-bound edge lifecycle.
- **Architectural alternative:** Isolated graph per tenant or relational graph tables with row isolation.
- **Verification challenge:** Create allowed seed linked to forbidden intermediate entity; prove no path leak.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T13-06 · P1 incident interview — LLM extraction creates false relationships

**Question:** You own this architecture. Symptom: Entity/edge precision drops, contradictory paths or unsupported relation. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Entity resolution merge error, hallucinated edge or absent source provenance.

- **Impact / blast radius:** Affected ontology/graph paths; downstream factual answers unreliable.
- **Diagnose safely:** Compare edge source/document offset, confidence, extraction version and competing entity IDs.
- **Contain / immediate mitigation:** Quarantine affected graph generation; substitute verified read-only source evidence.
- **Recovery and fallback:** Review and correct entities/edges, rebuild affected subgraph, verify path and citations. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Schema-constrained extraction, confidence gates and human review for critical edges.
- **Architectural alternative:** Use typed relational facts and manual ontology curation.
- **Verification challenge:** Inject ambiguous name and unsupported edge; verify reject/quarantine.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Build tiny typed graph with one ambiguous entity, hub and forbidden edge; test path evidence, precision and traversal limits.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B11 — Robinson, Ian, Webber, Jim & Eifrem, Emil. Graph Databases (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/graph-databases-2nd/9781491930885/) — Graph modeling, relationship patterns and database choices.
- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V07 — AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- [V13 — Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- [V20 — Microsoft — Build Smarter Agents with Azure AI Search](https://learn.microsoft.com/en-us/shows/azure-essentials-show/build-smarter-agents-with-azure-ai-search) — Agentic retrieval.

### Technical documentation / papers

- [R09 — Edge et al. From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) — Graph-based retrieval/summarization approach.
- [R27 — Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- [R28 — AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- [R29 — Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

[Week 05 full bibliography](../BIBLIOGRAPHY.md#week-05) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
