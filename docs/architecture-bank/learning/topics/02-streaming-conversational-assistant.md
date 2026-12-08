# Topic 02 · Streaming conversational assistant

[Course index](../README.md) · [Week 01](../weeks/week-01.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Distinguish streaming transport from model inference; SSE supports server-to-client event delivery, WebSockets support bidirectional interactions. Correlate run ID and sequence ID, persist minimal committed state separately and handle client cancellation.

**Architecture use case:** Interactive chat where time-to-first-token matters.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/02-streaming-conversational-assistant/gcp.md) · [Diagram](../../patterns/02-streaming-conversational-assistant/gcp.svg) | [Blueprint](../../patterns/02-streaming-conversational-assistant/aws.md) · [Diagram](../../patterns/02-streaming-conversational-assistant/aws.svg) | [Blueprint](../../patterns/02-streaming-conversational-assistant/azure.md) · [Diagram](../../patterns/02-streaming-conversational-assistant/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/02-streaming-conversational-assistant/README.md) · [Incident runbook](../../incidents/patterns/02-streaming-conversational-assistant.md) · [Fault-location image](../../incidents/patterns/02-streaming-conversational-assistant.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Document / state store | Firestore | DynamoDB | Cosmos DB for NoSQL |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T02-01 · Worked architecture scenario

**Question:** A 2,000-user chat has 150 concurrent streams, model TTFT 0.9s, 25 tokens/sec, 250 output tokens. Compute average generation time and connection pressure.

**Model answer:** 250/25=10 s generation plus initial delay ≈10.9 s before last token (simplified; queue/proxy/validation add time). 150 open connections are 150 in-flight streams, not 150 RPS. At steady 10.9 s average, ≈13.8 stream starts/sec. Use bounded socket lifetimes, heartbeat, cancellation propagation, upstream deadline and per-tenant connection cap. Track finalization separately; if streaming fails return explicit interrupted state, not silent rerun.

### T02-02 · Principal / staff-level design

**Question:** Compliance requires checking responses before exposure but product demands instant token streaming. Reconcile them.

**Model answer:** Risk-tier: prevalidate prompt and retrieved evidence, apply deterministic authorization outside model, stream low-risk safe segments only with bounded checks, buffer sensitive output until fully validated. Never promise every emitted token retroactively can be withdrawn. Use event terminal status, stop/cancel and redacted trace. If safety validation cannot operate incrementally, full buffering or verified structured output wins over TTFT.

### T02-03 · Tricky interview question

**Question:** Can an SSE client automatically resume a model stream by repeating POST?

**Model answer:** Not safely in general. SSE reconnect can resume transport if service persists sequence/event ID; recreating generation may duplicate spend/side effects or change answer. Use stable run ID, committed result lookup or explicitly new run; don't repeat an external action blindly.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T02-04 · P1 incident interview — SSE stream stalls or disconnects

**Question:** You own this architecture. Symptom: TTFT normal but abrupt close, proxy 499/504, missing final event. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Proxy idle timeout/buffering, no heartbeat, disconnect not propagated.

- **Impact / blast radius:** Active conversations on affected proxy/revision; partial results.
- **Diagnose safely:** Compare gateway and client trace timing; inspect response buffering, heartbeat, socket close and cancellation.
- **Contain / immediate mitigation:** Stop automatic replay of partial streaming requests; display interruption; cancel upstream inference where possible.
- **Recovery and fallback:** Reconnect using stable conversation/run ID; return committed final result where available; do not silently duplicate side effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** SSE heartbeat, explicit terminal event, cancellation propagation, max streaming duration.
- **Architectural alternative:** WebSocket for bidirectional streams or non-streaming response for high-risk tasks.
- **Verification challenge:** Disconnect client mid-stream and verify cancellation and no duplicated action.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T02-05 · P2 incident interview — Session state lost or overwritten

**Question:** You own this architecture. Symptom: Conversation forgets facts or mixes turns; version conflicts. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Concurrent requests, TTL expiry, session key collision, replay order mismatch.

- **Impact / blast radius:** One conversation or users sharing wrong session partition.
- **Diagnose safely:** Inspect session key derivation, tenant/user ACL, version/ETag and TTL; compare redacted sequence IDs.
- **Contain / immediate mitigation:** Reject ambiguous session; prevent concurrent conflicting writes; isolate suspected cross-user data.
- **Recovery and fallback:** Recover only authorized checkpoint or restart with explicit user notice. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Optimistic concurrency, tenant-aware IDs, ordered turn IDs and bounded retention.
- **Architectural alternative:** Ephemeral context and minimal business record for privacy-sensitive sessions.
- **Verification challenge:** Send concurrent turns and expire session midflight; verify conflict handling.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T02-06 · P0 incident interview — Unsafe content already emitted in partial stream

**Question:** You own this architecture. Symptom: Safety denial fires only after visible tokens, incomplete validation. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Output filtering placed after streaming; unsafe fragments escape before evaluation.

- **Impact / blast radius:** Stream recipients; downstream renderer or tool integration.
- **Diagnose safely:** Trace token timestamps versus moderation/validation and inspect app mode/config without retaining unnecessary text.
- **Contain / immediate mitigation:** Disable direct streaming for affected risk classes; stop further emission; escalate if disclosure.
- **Recovery and fallback:** Use buffered validation, revoke exposed access/credentials where necessary, assess incident scope. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Risk-tiered streaming, safe renderer, segment validation and explicit no-tool policy during unvalidated text.
- **Architectural alternative:** Buffer entire response or return structured nonstreamed answer for sensitive paths.
- **Verification challenge:** Inject unsafe partial token sequence and prove it is not delivered.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Simulate proxy timeout, client disconnect, duplicate turn and expired session. Measure cancellation propagation and replay semantics.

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
