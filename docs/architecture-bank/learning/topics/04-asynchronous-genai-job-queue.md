# Topic 04 · Asynchronous GenAI job queue

[Course index](../README.md) · [Week 01](../weeks/week-01.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

API accepts work with 202 and stable job ID; durable job ledger is source of truth. Separate admission, execution, result and notification. A queue holds pressure but does not create capacity.

**Architecture use case:** Accept a request immediately, process later, and expose job status.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/04-asynchronous-genai-job-queue/gcp.md) · [Diagram](../../patterns/04-asynchronous-genai-job-queue/gcp.svg) | [Blueprint](../../patterns/04-asynchronous-genai-job-queue/aws.md) · [Diagram](../../patterns/04-asynchronous-genai-job-queue/aws.svg) | [Blueprint](../../patterns/04-asynchronous-genai-job-queue/azure.md) · [Diagram](../../patterns/04-asynchronous-genai-job-queue/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/04-asynchronous-genai-job-queue/README.md) · [Incident runbook](../../incidents/patterns/04-asynchronous-genai-job-queue.md) · [Fault-location image](../../incidents/patterns/04-asynchronous-genai-job-queue.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Event handler | Cloud Run functions | Lambda | Azure Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Object store | Cloud Storage | S3 | Blob Storage |
| Dead-letter destination | Pub/Sub dead-letter topic | SQS dead-letter queue | Service Bus DLQ |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T04-01 · Worked architecture scenario

**Question:** Backlog 30,000 jobs, arrival 90/s, processing 120/s. Estimate drain and what if model throughput drops to 80/s.

**Model answer:** Net drain 30/s; 30,000/30=1,000 s (16.7 min) under stable rates. At 80/s net -10/s, backlog grows. Scale only if model quota/DB permit; pause low-priority admission, bound retries, prioritize deadline jobs. Expose status/age and reject expired work. Add worker slots or use model batch API if appropriate.

### T04-02 · Principal / staff-level design

**Question:** A request can wait hours and worker crashes after external side effect. Design state machine, safe resume and user contract.

**Model answer:** PENDING→RUNNING with lease/fencing→SUCCEEDED or FAILED/CANCELLED, UNKNOWN for uncertain external action. Persist attempt IDs and durable checkpoint, not inferred status. External system idempotency key or reconciliation; never retry UNKNOWN blindly. Cancellation semantics distinguish requested vs confirmed. Use notifications as hints; ledger remains source of truth. Durable workflows for complex long tasks.

### T04-03 · Tricky interview question

**Question:** If queue depth is zero, is service healthy?

**Model answer:** No. Producers may be broken, jobs in-flight or vanished; depth ignores age, missing input, DLQ, completion rate and ledger. Compare expected arrivals, committed outputs, oldest age and delivery attempts.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T04-04 · P1 incident interview — Queue backlog grows beyond SLA

**Question:** You own this architecture. Symptom: Oldest age increasing; processing rate below arrival; provider utilization high. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Underprovisioned worker, model quota or dependency slowdown; retry amplification.

- **Impact / blast radius:** Delayed jobs in queue or tenant partition; API accepts more than processing capacity.
- **Diagnose safely:** Compare arrival vs successful completions, age, attempts, visibility/ack, token quota and worker saturation.
- **Contain / immediate mitigation:** Apply backpressure; pause low-priority acceptance, stop futile retries; scale only if dependencies can handle load.
- **Recovery and fallback:** Drain prioritized backlog when processing rate exceeds arrival; reconcile expired jobs and notify users. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Queue age SLO, autoscaling based on lag and quota, per-tenant budgets.
- **Architectural alternative:** Scheduled batch API or admission-controlled synchronous path.
- **Verification challenge:** Simulate 2x arrivals and model capacity loss; compute drain time and verify backpressure.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T04-05 · P1 incident interview — Stuck RUNNING job or lost worker lease

**Question:** You own this architecture. Symptom: Lease expired, no heartbeat, ledger differs from result store. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Crash between processing and commit or stale worker takeover without fencing.

- **Impact / blast radius:** Affected job IDs; user sees permanent pending state.
- **Diagnose safely:** Check job ID, lease/version, result digest, attempt history and external action outcome.
- **Contain / immediate mitigation:** Fence expired worker, prevent duplicate commits; do not retry ambiguous external effects.
- **Recovery and fallback:** Reconcile committed outputs, recover safely retryable job using new lease or mark terminal failure. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Lease heartbeat, fencing token, conditional state transitions and reconciler.
- **Architectural alternative:** Durable workflow engine for long-lived jobs.
- **Verification challenge:** Kill worker after creating result before marking success; verify reconciler.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T04-06 · P2 incident interview — Completion notification missing or duplicated

**Question:** You own this architecture. Symptom: COMPLETED ledger with no webhook/SSE event or repeated notification. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nontransactional publish, callback authentication failure or client reconnect.

- **Impact / blast radius:** Users of completed jobs; actual computation may be healthy.
- **Diagnose safely:** Compare committed ledger, outbox record, callback response and notification ID.
- **Contain / immediate mitigation:** Do not rerun completed job; throttle callback retries and disable invalid endpoint.
- **Recovery and fallback:** Re-send approved notification with same event ID; status API remains source of truth. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Transactional outbox, idempotent consumer, signed webhook and status polling fallback.
- **Architectural alternative:** Polling job status rather than push for simple workloads.
- **Verification challenge:** Drop callback after success and assert stable result with no new inference.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Design status API, queue workers and fake side-effect service; crash after commit and prove no duplicate write.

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
