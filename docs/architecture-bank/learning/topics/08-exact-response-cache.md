# Topic 08 · Exact response cache

[Course index](../README.md) · [Week 03](../weeks/week-03.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Cache-aside for deterministic equivalent requests only; cache key is an authorization and version contract. TTL is performance policy, not entitlement policy.

**Architecture use case:** Reduce repetitive low-risk requests with identical authorized context.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/08-exact-response-cache/gcp.md) · [Diagram](../../patterns/08-exact-response-cache/gcp.svg) | [Blueprint](../../patterns/08-exact-response-cache/aws.md) · [Diagram](../../patterns/08-exact-response-cache/aws.svg) | [Blueprint](../../patterns/08-exact-response-cache/azure.md) · [Diagram](../../patterns/08-exact-response-cache/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/08-exact-response-cache/README.md) · [Incident runbook](../../incidents/patterns/08-exact-response-cache.md) · [Fault-location image](../../incidents/patterns/08-exact-response-cache.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T08-01 · Worked architecture scenario

**Question:** At 100 RPS, hit rate 70%, hit 35 ms, miss 1.8 s, one 1,000-token model call per miss. Estimate mean and input TPM.

**Model answer:** Mean ≈0.7×0.035+0.3×1.8=0.5645 s; miss RPS=30, input TPM=1.8M vs 6M uncached. p95 cannot use mean; measure distribution. Cache only after verified policy/safety, version key includes tenant/entitlement/model/prompt/context/corpus. Prevent stampede using single-flight and TTL jitter.

### T08-02 · Principal / staff-level design

**Question:** Access revoked for customer, answer remains warm and cache is replicated. Design immediate protection without global flush.

**Model answer:** Authorization check on every hit against valid current entitlement; cache namespace version changes, fail closed if cannot establish validity. Targeted scoped invalidation/tombstone, async propagation and reconciliation. Keep old entries unreadable; avoid broad shared flush. Cache low-risk source IDs instead of final answers where personalization matters.

### T08-03 · Tricky interview question

**Question:** Is a cryptographic hash of prompt enough for safe cache key?

**Model answer:** No. Same prompt can mean different tenant, authorization, source version or model/policy. Hash does not anonymize sensitive inputs by itself. Include scope/freshness/contract, and bypass when uncertain.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T08-04 · P0 incident interview — Exact cache returns another tenant's answer

**Question:** You own this architecture. Symptom: Identical prompt returns different tenant data; ACL canary fails. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Cache key excludes tenant/principal/entitlement or context version.

- **Impact / blast radius:** Potential exposure across cache namespace.
- **Diagnose safely:** Examine hashed key components, authorization decision, retrieval provenance and served result IDs; avoid raw disclosure.
- **Contain / immediate mitigation:** Disable cache and isolate namespace; preserve redacted evidence; involve security/privacy owner.
- **Recovery and fallback:** Invalidate affected keys, assess exposure, reauthorize every hit and verify isolation before restoring. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Canonical key includes tenant, entitlement, policy, context, model and prompt versions; negative tests.
- **Architectural alternative:** Bypass cache for personalized sensitive output.
- **Verification challenge:** Warm tenant A cache then query as B; prove no cross-tenant hit.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T08-05 · P1 incident interview — Cache stampede after popular key expiry

**Question:** You own this architecture. Symptom: Hit rate drops, concurrent misses on same key, 429 spike. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Aligned TTL, hot key expiry or cold cache deploy with no single-flight.

- **Impact / blast radius:** Model gateway and shared quota pool; slow unrelated requests.
- **Diagnose safely:** Inspect cache hit/miss by key hash, eviction count, concurrent in-flight requests and model quotas.
- **Contain / immediate mitigation:** Limit misses per key; queue or serve previously validated stale data only when policy allows.
- **Recovery and fallback:** Recover cache gradually; prewarm approved nonpersonalized keys and restore traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** TTL jitter, single-flight locks with timeout, backpressure and cache budgets.
- **Architectural alternative:** Precomputed static FAQs or managed rate limit.
- **Verification challenge:** Expire hot keys simultaneously in staging; ensure one bounded refresh.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T08-06 · P1 incident interview — Stale exact answer survives data or policy change

**Question:** You own this architecture. Symptom: Cache hit points to older corpus/prompt/policy, outdated factual answer. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** TTL-only invalidation or lost version event.

- **Impact / blast radius:** Affected questions and users authorized only for new data version.
- **Diagnose safely:** Compare cache entry metadata and source/current policy generation; inspect invalidation lag.
- **Contain / immediate mitigation:** Bypass affected version, invalidate namespace; do not use stale if access changed.
- **Recovery and fallback:** Recompute against latest approved data and verify version metadata. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned keys, explicit invalidation, freshness policy and negative tests.
- **Architectural alternative:** Cache retrieval document IDs rather than synthesized answer.
- **Verification challenge:** Change source version and ACL while cache warm; confirm miss or denial.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Warm identical prompt across two tenants; revoke A, expire hot key concurrently; verify deny, miss and bounded refresh.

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
