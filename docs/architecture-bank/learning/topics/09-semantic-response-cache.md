# Topic 09 · Semantic response cache

[Course index](../README.md) · [Week 03](../weeks/week-03.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Similarity is candidate selection, not equivalence or permission. Calibrate false-hit risk using hard constraints and labeled negatives; eligibility differs by domain.

**Architecture use case:** Reuse equivalent informational questions based on a similarity decision.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/09-semantic-response-cache/gcp.md) · [Diagram](../../patterns/09-semantic-response-cache/gcp.svg) | [Blueprint](../../patterns/09-semantic-response-cache/aws.md) · [Diagram](../../patterns/09-semantic-response-cache/aws.svg) | [Blueprint](../../patterns/09-semantic-response-cache/azure.md) · [Diagram](../../patterns/09-semantic-response-cache/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/09-semantic-response-cache/README.md) · [Incident runbook](../../incidents/patterns/09-semantic-response-cache.md) · [Fault-location image](../../incidents/patterns/09-semantic-response-cache.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Embedding model | Google Cloud embedding endpoint | Bedrock embedding model | Azure OpenAI embeddings |
| Semantic response cache | Memorystore + application ANN store | ElastiCache vector search (supported configuration) | Azure Managed Redis vector search / AI Search |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T09-01 · Worked architecture scenario

**Question:** Semantic cache hits 40% at threshold 0.88; of 1,000 candidate hits 50 wrong. Product wants 80% hits. What do you optimize?

**Model answer:** Observed hit precision=95%; 5% false hit among hits is unacceptable for high-risk queries regardless of coverage. Estimate harm per false hit, stratify by dates, IDs, units and entitlement. Use hard filters, threshold calibration and compare exact baseline. If no safe precision threshold, bypass; cap stale TTL, verify policy each hit.

### T09-02 · Principal / staff-level design

**Question:** How evaluate semantic caching as both quality and economic optimization under distribution shift?

**Model answer:** Build representative gold positives/negatives, label semantic equivalence plus business constraints, measure precision/coverage across tenants and query classes, cost per verified answer. Canary with holdout and shadow fresh answer comparison. Version embeddings, policy and corpus; monitor drift and false hits, circuit-break cache. Compare retrieval cache vs response cache. Do not normalize away numbers/time or PII in unsafe ways.

### T09-03 · Tricky interview question

**Question:** Does cosine similarity 0.98 mean 98% probability of same answer?

**Model answer:** No. Similarity is not calibrated probability. Near-neighbor prompts can differ by one digit, region, current date, or ACL. Test false-hit rate, and require exact constraints.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T09-04 · P1 incident interview — False semantic cache hit for near-but-different query

**Question:** You own this architecture. Symptom: High hit rate but precision drops; numbers/date/product variant mismatch. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Threshold too permissive, embedding drift or no deterministic eligibility filter.

- **Impact / blast radius:** Incorrect responses to semantically similar questions.
- **Diagnose safely:** Evaluate hit pairs on gold negatives; compare exact constraints, model and corpus versions.
- **Contain / immediate mitigation:** Disable semantic hits in affected domain, fall back exact cache or fresh generation.
- **Recovery and fallback:** Recalibrate threshold per domain; invalidate incompatible cached vectors. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Use similarity plus hard filters for product/time/entitlement; measure false hits.
- **Architectural alternative:** Exact cache only for transactional or high-risk requests.
- **Verification challenge:** Use near-neighbor contrast pairs (different invoice/year); verify correct miss.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T09-05 · P0 incident interview — Semantic retrieval bypasses entitlement filters

**Question:** You own this architecture. Symptom: Unauthorized semantically similar answer appears in cache hit. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** ANN search across shared namespace before auth filter or candidate fallback bypass.

- **Impact / blast radius:** Potential other-tenant data exposure.
- **Diagnose safely:** Inspect query filters, ANN partitions, chosen candidate provenance and current rights.
- **Contain / immediate mitigation:** Disable semantic cache, contain affected tenant namespaces, escalate exposure assessment.
- **Recovery and fallback:** Reindex/partition with ACL-safe filtering; verify all negative access tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Enforce role/tenant filter at query and response gate; version scope, no untrusted client tenant header.
- **Architectural alternative:** Tenant-specific exact caches or no response caching.
- **Verification challenge:** Generate near-identical prompts across distinct tenant permissions; accept zero cross-tenant matches.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T09-06 · P2 incident interview — Embedding model rotation corrupts semantic cache

**Question:** You own this architecture. Symptom: Similarity scores distribution shifts, dimension mismatch or sudden misses. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Mixed embedding versions or incompatible preprocessing.

- **Impact / blast radius:** All hits within mixed-version cache index.
- **Diagnose safely:** Compare vector dimension/model/version and score distribution; check ingestion generation.
- **Contain / immediate mitigation:** Bypass affected index and stop mixed writes.
- **Recovery and fallback:** Create new namespace, re-embed approved entries or expire cache; switch atomically. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned vectors/preprocessing and migration gates with recall/precision tests.
- **Architectural alternative:** Exact cache during embedding migration.
- **Verification challenge:** Mix embedding versions in test and assert incompatible index reads rejected.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Create contrast pairs with SKU, date and entitlement changes; select threshold by precision and coverage; test embedding migration.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V21 — AWS — Amazon Bedrock: Scaling Generative AI Applications](https://aws.amazon.com/video/watch/4e9bab90da9/) — Scaling inference and provider capacity.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R30 — Azure Managed Redis semantic cache tutorial](https://learn.microsoft.com/en-us/azure/redis/tutorial-semantic-cache) — Semantic caching implementation; evaluate isolation and precision.
- [R31 — AWS Bedrock prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html) — Provider cache eligibility and semantics.
- [R32 — Google model context caching](https://docs.cloud.google.com/gemini/platform/models/capabilities/context-caching) — Provider context cache semantics.

[Week 03 full bibliography](../BIBLIOGRAPHY.md#week-03) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
