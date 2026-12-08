# Topic 01 · Synchronous GenAI API

[Course index](../README.md) · [Week 01](../weeks/week-01.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Design a bounded request-response service with authentication, request IDs, schema validation, admission control and model invocation. HTTP success means the endpoint completed its contract, not that an LLM answer is factually correct. Separate total deadline from dependency deadlines, and client retries from provider retries.

**Architecture use case:** Low-latency summarization or classification with no tool execution.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/01-synchronous-genai-api/gcp.md) · [Diagram](../../patterns/01-synchronous-genai-api/gcp.svg) | [Blueprint](../../patterns/01-synchronous-genai-api/aws.md) · [Diagram](../../patterns/01-synchronous-genai-api/aws.svg) | [Blueprint](../../patterns/01-synchronous-genai-api/azure.md) · [Diagram](../../patterns/01-synchronous-genai-api/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/01-synchronous-genai-api/README.md) · [Incident runbook](../../incidents/patterns/01-synchronous-genai-api.md) · [Fault-location image](../../incidents/patterns/01-synchronous-genai-api.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T01-01 · Worked architecture scenario

**Question:** An analytics assistant receives 80 RPS, average request time 2.5 s, 1,200 input + 400 output tokens and two calls/request. Estimate peak concurrency and TPM; design admission.

**Model answer:** At steady state, concurrent requests ≈ 80×2.5=200. Input TPM=80×60×2×1,200=11.52M; output TPM=3.84M. Include retries and burst separately, then compare both provider quota dimensions and runtime concurrency. With 20 requests/replica at 70% utilization, 15 replicas is a starting estimate, not a guarantee. Limit every tenant, allocate deadline, validate structured results. If provider capacity is lower, reject/queue optional work; scaling only application replicas worsens quota. Use synchronous only for bounded tasks; async 202 for long jobs.

### T01-02 · Principal / staff-level design

**Question:** Design p95 <3 s and 99.9% success when inference p95 varies 1–5 s and a database lookup plus verifier are required. Which metric can you promise?

**Model answer:** Do not sum component p95 as a proof of end-to-end p95. Use correlated traces and measured distributions, allocate a hard deadline with reserved validation time, overlap independent work, cache only authorized inputs, bound context, shed optional work. Define success including quality/authorization; report valid response vs fast failure separately. Use approved smaller model only after conformance. If model alone exceeds target, relax SLO, queue or change product design; no physics-defying promise.

### T01-03 · Tricky interview question

**Question:** If the app returns HTTP 200 with an unsupported answer, is availability 100%?

**Model answer:** No. Define eligible successful tasks by status, authorization, schema and required evidence/quality. Track transport availability separately from semantic success. A quick refusal may be valid if the contract explicitly allows it, otherwise not.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T01-04 · P1 incident interview — Managed model API throttling (429)

**Question:** You own this architecture. Symptom: 429/RESOURCE_EXHAUSTED spikes, rising retry and token counts, stable application CPU. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Token or request quota exhausted, burst rate exceeded, shared capacity or retry storm.

- **Impact / blast radius:** Requests routed to the saturated deployment or quota pool; shared gateway can amplify impact.
- **Diagnose safely:** Group errors by provider/model/region/tenant, distinguish input vs output token rate and limit type, correlate provider request IDs and Retry-After.
- **Contain / immediate mitigation:** Stop retry amplification; enforce admission control and deadline; temporarily shed low-priority traffic.
- **Recovery and fallback:** After capacity stabilizes, gradually restore traffic; validate quota and conformance before approved fallback; reconcile duplicate charges. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-tenant token buckets, bounded exponential jitter, adaptive concurrency, separate latency and batch budgets.
- **Architectural alternative:** Reserved capacity or asynchronous queue where appropriate.
- **Verification challenge:** Inject 429 at 20% load and verify bounded attempts and no duplicate business writes.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T01-05 · P1 incident interview — Gateway 502/503 and unhealthy application

**Question:** You own this architecture. Symptom: Ingress 502/503, cold start or readiness failures, no matching app trace. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Bad deployment, TLS/backend health check, container crash, thread/connection exhaustion.

- **Impact / blast radius:** All requests routed to failing revision, zone or backend.
- **Diagnose safely:** Trace request from ingress to backend; inspect healthy targets, revision rollout, CPU/memory and readiness; confirm health endpoint not invoking LLM.
- **Contain / immediate mitigation:** Pause bad revision traffic and shed load; revert only via approved rollout procedure.
- **Recovery and fallback:** Roll back known-good revision, test private dependencies and synthetic requests, then increase traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Startup/readiness probes, connection pools, canary, autoscaling and distinct dependency health endpoints.
- **Architectural alternative:** Managed serverless service for stateless burst or containers with warm capacity.
- **Verification challenge:** Terminate a replica and simulate a failed readiness probe; ensure healthy routes stay live.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T01-06 · P0 incident interview — Malformed or unsafe model response reaches caller

**Question:** You own this architecture. Symptom: Schema validation errors, unexpected JSON fields, unsafe output reports. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model/prompt change, skipped validator or streaming bypass; untrusted output treated as executable.

- **Impact / blast radius:** Affected answers, downstream consumers and possible unsafe actions.
- **Diagnose safely:** Compare model/version and validator logs with golden schema; trace downstream action and exact output handling.
- **Contain / immediate mitigation:** Disable vulnerable action/route; do not execute model output; preserve redacted evidence.
- **Recovery and fallback:** Restore known-good schema/model, validate or reprocess safe read-only outputs; reconcile side effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Strict schema allowlist, deterministic validator, escaping and model conformance gates.
- **Architectural alternative:** Use typed templates or a constrained grammar for high-risk outputs.
- **Verification challenge:** Return malformed JSON and malicious HTML/tool payload in test; prove rejection and safe rendering.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Draw ingress, identity, runtime, model, validation and telemetry; implement fake model latency/429 and measure TTFT, success, retries and p95. Compare cloud runtimes by concurrency, timeout and networking, not brand.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V05 — AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R01 — Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- [R02 — AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- [R03 — Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- [R04 — Google Cloud generative AI architecture guides](https://docs.cloud.google.com/architecture/genai-overview) — Provider GenAI reference architectures.
- [R05 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/) — GenAI workload review.
- [R06 — Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) — Architecture and AI reference designs.
- [R20 — curl command manual](https://curl.se/docs/manpage.html) — HTTP/TLS timing and timeout flags.

[Week 01 full bibliography](../BIBLIOGRAPHY.md#week-01) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
