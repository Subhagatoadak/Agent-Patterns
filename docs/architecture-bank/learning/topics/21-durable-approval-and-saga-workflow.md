# Topic 21 · HITL approval and saga

[Course index](../README.md) · [Week 07](../weeks/week-07.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Workflow orchestrates steps across services; saga compensates only eligible effects rather than global distributed rollback. Approval binds exact action, actor, target, digest and expiry. Uncertain outcome is a state, not retry signal.

**Architecture use case:** Approve model-proposed external actions and compensate reversible steps.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/21-durable-approval-and-saga-workflow/gcp.md) · [Diagram](../../patterns/21-durable-approval-and-saga-workflow/gcp.svg) | [Blueprint](../../patterns/21-durable-approval-and-saga-workflow/aws.md) · [Diagram](../../patterns/21-durable-approval-and-saga-workflow/aws.svg) | [Blueprint](../../patterns/21-durable-approval-and-saga-workflow/azure.md) · [Diagram](../../patterns/21-durable-approval-and-saga-workflow/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/21-durable-approval-and-saga-workflow/README.md) · [Incident runbook](../../incidents/patterns/21-durable-approval-and-saga-workflow.md) · [Fault-location image](../../incidents/patterns/21-durable-approval-and-saga-workflow.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Human approval | Cloud Run approval app + Workflows callback | Approval app + Step Functions task token | Approval app + Durable Functions external event |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Result notification | Cloud Run webhook / Pub/Sub | SNS / API Gateway WebSocket | Event Grid / Web PubSub |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T21-01 · Worked architecture scenario

**Question:** Approver authorizes action A, model changes amount or target later; remote write times out. What do you do?

**Model answer:** Reject mutated action; new approval required. For timeout after dispatch, record UNKNOWN, look up external authoritative state by idempotency/correlation ID. Retry only proven absent and still approved; if committed, reconcile, not duplicate. Compensation only defined and authorized, not arbitrary undo. Separate read-only suggestion from external execute.

### T21-02 · Principal / staff-level design

**Question:** Cross-service transaction needs update customer record, send notification and write billing adjustment. No distributed transaction. Design saga and liability boundary.

**Model answer:** Use local transactions plus outbox; order reversible before irreversible effects; persist effect IDs and states, idempotent adapters, exact approval for irreversible writes. Compensations are business actions, may fail or be prohibited; escalate manual reconciliation. Never hold DB lock while waiting for human. Set approval timeout, access revocation, audit evidence and terminal failure; evaluate single transactional service if invariants require atomicity.

### T21-03 · Tricky interview question

**Question:** Does compensation always restore original system state?

**Model answer:** No. Other actors may observe effects, external side effects may be irreversible, concurrent changes may invalidate reverse operation. Saga guarantees are business-specific; document residual inconsistency.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T21-04 · P0 incident interview — Approval replay or stale approval authorizes altered action

**Question:** You own this architecture. Symptom: Approval reused, action args changed after review, expired digest accepted. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Approval bound to run not exact action, weak callback auth or nonce handling.

- **Impact / blast radius:** External writes/financial or operational effects.
- **Diagnose safely:** Compare actor, signed action digest, target, timestamp, expiry, callback and tool request.
- **Contain / immediate mitigation:** Disable approval/action path; reject replay, revoke exposed approval token.
- **Recovery and fallback:** Reconcile action execution and escalate; require new approval for any changed proposal. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bind exact action digest and approver identity, single-use nonce and expiry.
- **Architectural alternative:** Read-only copilot/manual execution for irreversible actions.
- **Verification challenge:** Approve one action then mutate target/amount; prove denied.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T21-05 · P0 incident interview — Timeout after external write leaves outcome unknown

**Question:** You own this architecture. Symptom: Worker timeout, no response yet external API may have committed. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Network failure after write, missing idempotency/reconciliation API.

- **Impact / blast radius:** One action; retries could multiply irreversible effects.
- **Diagnose safely:** Query external system by approved correlation/idempotency key, compare execution trace.
- **Contain / immediate mitigation:** Freeze automatic retries; quarantine uncertain action; notify owner.
- **Recovery and fallback:** Determine actual outcome; retry only if proven absent and authorized; compensate if feasible and approved. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** External idempotency key, record attempt before dispatch, reconciliation state UNKNOWN.
- **Architectural alternative:** Human-executed action or provider supporting idempotent commit.
- **Verification challenge:** Drop API response after simulated commit and verify no blind retry.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T21-06 · P1 incident interview — Saga compensation fails midway

**Question:** You own this architecture. Symptom: Compensation error, inconsistent records and workflow terminal failure. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nonreversible step, lost permission, concurrent modification or invalid reverse contract.

- **Impact / blast radius:** Business process and state consistency across integrations.
- **Diagnose safely:** Inspect saga journal, committed effects, compensatable flags and external current state.
- **Contain / immediate mitigation:** Stop further automated compensation if uncertain; isolate affected business records.
- **Recovery and fallback:** Manual reconciliation with owners; perform only approved supported reversal. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Predefine effect/compensation contracts and transactional boundaries; test business invariants.
- **Architectural alternative:** Single transactional service or manual approval before irreversible step.
- **Verification challenge:** Force failure after first successful write and failed reversal; verify escalation.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Inject lost response after simulated commit and stale approval; prove no blind retry, show reconciliation and compensation failure branch.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B02 — Hohpe, Gregor & Woolf, Bobby. Enterprise Integration Patterns. Addison-Wesley.](https://www.enterpriseintegrationpatterns.com/books1.html) — Messaging, routing, channels, idempotency and integration patterns.
- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.

### Videos, series and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V05 — AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R10 — Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Reasoning/action research; add production authorization and constraints.
- [R36 — Google Cloud agentic architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components) — Control/run-time and agent designs.
- [R37 — AWS designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html) — Agent design options.
- [R38 — Azure agentic RAG](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic) — Agentic retrieval choices.

[Week 07 full bibliography](../BIBLIOGRAPHY.md#week-07) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
