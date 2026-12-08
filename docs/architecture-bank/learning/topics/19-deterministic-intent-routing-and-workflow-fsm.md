# Topic 19 · Deterministic intent routing and FSM

[Course index](../README.md) · [Week 07](../weeks/week-07.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Intent classification selects an approved contract; versioned registry and explicit finite states define allowed transitions. Model is used where reasoning is needed, not to decide permissions. Persist checkpoints and evidence separately from raw chat.

**Architecture use case:** Govern a domain-specific multi-agent application with fixed contracts.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/gcp.md) · [Diagram](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/gcp.svg) | [Blueprint](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/aws.md) · [Diagram](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/aws.svg) | [Blueprint](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/azure.md) · [Diagram](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/README.md) · [Incident runbook](../../incidents/patterns/19-deterministic-intent-routing-and-workflow-fsm.md) · [Fault-location image](../../incidents/patterns/19-deterministic-intent-routing-and-workflow-fsm.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | Cognito / enterprise OIDC + IAM | Microsoft Entra ID + RBAC |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T19-01 · Worked architecture scenario

**Question:** An intent workflow is Validate→Retrieve→Model→Judge→Respond. Model output invalid; retry limited twice; new user context changes intent. Design transition rules.

**Model answer:** Define typed schemas/guards for each node, terminal states SUCCESS/FAILED/NEEDS_CLARIFICATION/CANCELLED, retry only allowed safe node within deadline/budget; no bypass judge. Maintain active contract version with node/run IDs. New intent must be explicitly resolved/authorized before new workflow; preserve prior run as completed/canceled. Use idempotent checkpoint and side-effect reconciliation. Unknown intent fail safe.

### T19-02 · Principal / staff-level design

**Question:** 500 intents, 23 agents, overlapping capabilities and version drift. How retain governance without registry combinatorial explosion?

**Model answer:** Separate stable business intents from reusable typed capabilities/tool contracts, compose versioned workflows rather than cloning agents. Registry lifecycle draft→validation→test→shadow→active, dependency compatibility and immutable manifest. Intent taxonomy and fallback/clarification, contract tests and golden eval per critical route. Policy, budget and observability as gateway/runtime controls. Use finite workflow for stable ops, bounded planner for exceptional cases with no registry bypass; measure routing accuracy and coverage.

### T19-03 · Tricky interview question

**Question:** Is a deterministic state machine deterministic even if LLM nodes are nondeterministic?

**Model answer:** Control-flow constraints are deterministic given validated node outputs and transition rules; model text may vary. Reproducible evidence needs versions, input metadata and evaluation; don't promise identical output even at temperature zero.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T19-04 · P1 incident interview — Intent registry version drift between orchestrator and runtime

**Question:** You own this architecture. Symptom: Contract schema mismatch, version-not-found or policy denial after deploy. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nonatomic registry/runtime release, stale cached manifest or rollback mismatch.

- **Impact / blast radius:** Specific intent/version, potentially wrong workflows.
- **Diagnose safely:** Compare active manifest digest, runtime version, schema and per-node trace.
- **Contain / immediate mitigation:** Disable mismatched intent route; use known compatible version only after approval.
- **Recovery and fallback:** Restore consistent registry/runtime/prompt bundle; rerun contract tests and canary. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Atomic promotion, immutable version pin, compatibility checks and rollback manifest.
- **Architectural alternative:** Precompiled versioned workflow bundles.
- **Verification challenge:** Deploy incompatible tool schema while old workflows active; verify denied and rollback.
- **Risk / governance:** Supply-chain risk. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T19-05 · P1 incident interview — FSM invalid transition or stuck run

**Question:** You own this architecture. Symptom: Run repeats state, unknown transition, missing checkpoint or expired deadline. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Invalid node output, transition guard bug or lost commit.

- **Impact / blast radius:** Runs on one intent or node; worker and queue capacity.
- **Diagnose safely:** Inspect transition journal, allowed state graph, node input/output schema, deadline and lease.
- **Contain / immediate mitigation:** Pause affected intent; fence workers and stop invalid transitions.
- **Recovery and fallback:** Reconcile state and external effects, recover only from valid durable checkpoint. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Explicit state transition guards, terminal timeout, idempotency, invariant tests.
- **Architectural alternative:** Fixed sequential workflow for simpler intent.
- **Verification challenge:** Simulate invalid transition and crash after commit; verify no illegal edge.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T19-06 · P0 incident interview — Intent-locked workflow attempts unauthorized side effect

**Question:** You own this architecture. Symptom: Tool request outside active plan or policy, unexpected write. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model output treated as executable action, registry scope bypass or stale approval.

- **Impact / blast radius:** External systems and records touched by affected tool.
- **Diagnose safely:** Trace contract/plan version, requested tool and args, principal and approval digest.
- **Contain / immediate mitigation:** Kill affected intent/tool, revoke write privilege, reconcile any external action.
- **Recovery and fallback:** Restore approved adapter and policy version; verify no effects outside contract. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Least privilege, schema contracts, exact action approval, deny unregistered operations.
- **Architectural alternative:** Read-only workflow or deterministic action adapter.
- **Verification challenge:** Force model to emit write outside intent; verify request never reaches external API.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Draw FSM, simulate invalid transitions, stale registry and unknown intent; prove no unauthorized route and bounded retries.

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
