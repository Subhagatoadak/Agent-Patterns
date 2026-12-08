# Topic 10 · Prompt-prefix/context caching

[Course index](../README.md) · [Week 03](../weeks/week-03.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Provider-side cache reuses model prefix/context computationally, not an application answer. Eligibility, TTL, billing and namespace vary by provider/model. Cache handles and prompt versions are security-relevant.

**Architecture use case:** Reuse repeated long stable instructions or documents across model calls.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/10-prompt-prefix-context-caching/gcp.md) · [Diagram](../../patterns/10-prompt-prefix-context-caching/gcp.svg) | [Blueprint](../../patterns/10-prompt-prefix-context-caching/aws.md) · [Diagram](../../patterns/10-prompt-prefix-context-caching/aws.svg) | [Blueprint](../../patterns/10-prompt-prefix-context-caching/azure.md) · [Diagram](../../patterns/10-prompt-prefix-context-caching/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/10-prompt-prefix-context-caching/README.md) · [Incident runbook](../../incidents/patterns/10-prompt-prefix-context-caching.md) · [Fault-location image](../../incidents/patterns/10-prompt-prefix-context-caching.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T10-01 · Worked architecture scenario

**Question:** Suppose shared approved prefix 8k tokens, variable question 500, 100 requests. Model offers hypothetical cached reads at 25% input cost and one full-price creation. Compare input cost equivalents ignoring output.

**Model answer:** Without cache 850k token-equivalent. With one 8k creation plus 100×(2k+500)=258k, about 69.6% lower in this simplified illustrative rate model; actual provider may count creation/write/read differently. Check eligible models/minimums/TTL and usage metadata. Cache only stable scope; if prefix rotates or hit is low, economics may flip.

### T10-02 · Principal / staff-level design

**Question:** Provider A caches explicit context handles, B implicit prompt prefix, C different billing. Design portable API without pretending parity.

**Model answer:** Registry records cache capabilities, scope, minimum token and expiration, observed usage. Adapter manages handles or eligible stable prefix; never move provider handle or raw restricted context to alternate region. Cache fingerprint includes version/policy/tenant; bypass safely on mismatch. Track cached tokens per provider, not use fake cost equality. Compare app retrieval cache and prompt compression as alternatives.

### T10-03 · Tricky interview question

**Question:** Is KV-cache/session caching equivalent to semantic response cache?

**Model answer:** No. Prefix/KV cache reduces repeated token computation, still generates new output. Semantic response cache can bypass model generation and has answer equivalence/ACL risk. Model-runtime KV has hardware capacity and session isolation implications.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T10-04 · P2 incident interview — Provider prefix-cache unexpectedly misses or expires

**Question:** You own this architecture. Symptom: Cached token count drops, expired handle/error or cost anomaly. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** TTL expiry, prefix changed, model no longer eligible or cache created in wrong scope.

- **Impact / blast radius:** Higher TTFT and input billing; not necessarily user-visible errors.
- **Diagnose safely:** Compare provider usage/cache metadata, prefix hash, eligible model, TTL and version.
- **Contain / immediate mitigation:** Bypass invalid handle; avoid repeated cache creation loops.
- **Recovery and fallback:** Recreate eligible cache once per approved scope or use uncached endpoint; reconcile actual billing. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Track model eligibility, TTL and fingerprint; compare cached read/write economics.
- **Architectural alternative:** Exact app cache or optimize prompt length.
- **Verification challenge:** Change prefix and expire handle; verify safe uncached path and accurate accounting.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T10-05 · P0 incident interview — Cached context handle leaks across users or tenant

**Question:** You own this architecture. Symptom: Handle reused in unauthorized request or cross-tenant trace. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Global handle store, wrong identity scope, insufficient lifecycle controls.

- **Impact / blast radius:** Unauthorized context disclosure or access through cache reuse.
- **Diagnose safely:** Trace cache handle owner, source ACL, current identity and provider context namespace.
- **Contain / immediate mitigation:** Revoke affected handle where supported; disable shared cache reuse; contain privacy risk.
- **Recovery and fallback:** Delete/expire handles according to provider and retention rules; validate authorized new context. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Store scope and entitlement version with handle; no raw sensitive content in shared prefix.
- **Architectural alternative:** No provider context caching for sensitive dynamic contexts.
- **Verification challenge:** Attempt handle reuse under different tenant/ACL and prove denied.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T10-06 · P1 incident interview — Model context cache pins obsolete system policy

**Question:** You own this architecture. Symptom: Policy version changed but cached-prefix fingerprint unchanged. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Cache fingerprint excludes prompt contract/policy or stale handles reused.

- **Impact / blast radius:** Affected output may violate updated policy or prompt.
- **Diagnose safely:** Compare active policy/prompt and prefix digest/handle metadata.
- **Contain / immediate mitigation:** Bypass stale prefix and disable old route; enforce policy outside model.
- **Recovery and fallback:** Regenerate approved prefix, rerun adversarial/quality tests, restore only after pass. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Cache version tied to policy and deployment; deterministic external permission checks.
- **Architectural alternative:** Uncached prompts for rapidly changing policies.
- **Verification challenge:** Update disallowed action policy while old handle valid; ensure denied.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Rotate prompt policy, simulate expired handle and scope mismatch, compare measured cached tokens and cost; no real API required.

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
