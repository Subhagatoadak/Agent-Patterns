# Topic 16 · Federated knowledge forest

[Course index](../README.md) · [Week 05](../weeks/week-05.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Multiple domain-owned graphs/indices remain isolated. A federation broker routes by approved domain; local retrieval enforces entitlement, merges minimal evidence with source provenance. Distributed governance is more than a single global vector database.

**Architecture use case:** Search isolated knowledge domains without centralizing raw data.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/16-federated-retrieval-and-knowledge-forest/gcp.md) · [Diagram](../../patterns/16-federated-retrieval-and-knowledge-forest/gcp.svg) | [Blueprint](../../patterns/16-federated-retrieval-and-knowledge-forest/aws.md) · [Diagram](../../patterns/16-federated-retrieval-and-knowledge-forest/aws.svg) | [Blueprint](../../patterns/16-federated-retrieval-and-knowledge-forest/azure.md) · [Diagram](../../patterns/16-federated-retrieval-and-knowledge-forest/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/16-federated-retrieval-and-knowledge-forest/README.md) · [Incident runbook](../../incidents/patterns/16-federated-retrieval-and-knowledge-forest.md) · [Fault-location image](../../incidents/patterns/16-federated-retrieval-and-knowledge-forest.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Tenant-aware retrieval fan-out | Cloud Run federated query workers | ECS federated query workers | Container Apps federated query workers |
| Hybrid retrieval | AlloyDB pgvector + text search or Vector Search + text retriever | OpenSearch lexical + vector search | Azure AI Search hybrid search |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Merge / deterministic reducer | Cloud Run reducer | ECS/Lambda reducer | Container Apps / Functions reducer |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T16-01 · Worked architecture scenario

**Question:** Three domains answer in 0.5s, 1.2s, 4s, deadline 2.5s and merge/generation reserve 0.8s. How respond?

**Model answer:** Parallel fetch budget max 1.7s; first two may finish, third times out. Return authorized partial result only if task contract allows and disclose missing domain/type; for critical completeness abstain/queue. Local domain breaker and per-domain timeouts. Never route around denied domain or export raw restricted data. Validate coverage and independent identity.

### T16-02 · Principal / staff-level design

**Question:** Federation must handle independently updated facts and tenant-specific residency. Compare architecture choices.

**Model answer:** Maintain local authority and version/valid-time metadata; per-domain query authorization and region allowlist. Merge rank-normalized results with citations, conflict/coverage policy; strong global snapshot cannot be assumed. For high-criticality decision query designated authority or coordinated snapshot; centralizing raw documents may violate requirements. Use metadata-only central catalog, isolated cells and asynchronous authorized summaries. Account egress, network latency and operational burden.

### T16-03 · Tricky interview question

**Question:** If all domains trust enterprise SSO, is cross-domain data access automatically authorized?

**Model answer:** No. Authentication establishes identity; each domain's resource permissions, purpose and region policy still apply. Use narrow audience-bound delegation and local authorization.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T16-04 · P1 incident interview — One knowledge domain unavailable during federated query

**Question:** You own this architecture. Symptom: Timeout isolated to one endpoint; coverage below expected domain set. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Network outage, local quota or identity issue.

- **Impact / blast radius:** Cross-domain query incomplete; other domains remain healthy.
- **Diagnose safely:** Check per-domain trace, auth/health, latency and coverage metadata; distinguish denied from unavailable.
- **Contain / immediate mitigation:** Stop waiting at domain deadline; do not query unauthorized replacement.
- **Recovery and fallback:** Return labeled partial answer if acceptable; retry missing domain only under active authorization. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Domain circuit breaker, deadline budget, coverage contract, independent cells.
- **Architectural alternative:** Central index only if sovereignty/ACL permit.
- **Verification challenge:** Disconnect one domain; prove separate cells healthy and missing domain disclosed.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T16-05 · P0 incident interview — Federated query leaks unauthorized domain or raw data

**Question:** You own this architecture. Symptom: Unauthorized domain accessed or raw text transmitted outside approved scope. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Transitive trust, delegation token broad, mistaken allowlist or route fallback.

- **Impact / blast radius:** One or multiple autonomous domains; residency/privacy breach.
- **Diagnose safely:** Inspect signed principal, domain allowlist, data transfer metadata and gateway evidence.
- **Contain / immediate mitigation:** Disable federation route, revoke broad token and isolate egress; escalate incident.
- **Recovery and fallback:** Confirm exposure scope, restore narrowly scoped delegation and local authorization. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Local reauthorization, purpose/region policy, minimal evidence transfer and allowlisted domains.
- **Architectural alternative:** Keep all retrieval local; authorized aggregation of non-sensitive metadata only.
- **Verification challenge:** Send forged domain ID and unauthorized cross-region route; prove blocked.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T16-06 · P1 incident interview — Federated ranks incomparable and wrong domain dominates

**Question:** You own this architecture. Symptom: Dominant domain despite lower relevance; contradictory coverage or duplicate facts. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Different scoring scales, ingestion recency or merge without source reliability.

- **Impact / blast radius:** Answer quality across federated sources.
- **Diagnose safely:** Compare per-domain candidates, rank distributions, source version and duplicate entity IDs.
- **Contain / immediate mitigation:** Use verified per-domain results with transparent coverage; disable global ranking until calibrated.
- **Recovery and fallback:** Calibrate fusion and provenance-aware dedup; validate multilingual/domain queries. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** RRF/normalized ranks with domain-specific constraints; preserve provenance.
- **Architectural alternative:** Separate domain summaries and explicit user selection.
- **Verification challenge:** Provide identical facts and conflicting versions across domains; verify dedup and source disclosure.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Simulate three domains with timeouts, denied and conflicting evidence; prove no denied retrieval and explicit partial coverage.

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
