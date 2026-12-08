# Topic 20 · Orchestrator-worker

[Course index](../README.md) · [Week 07](../weeks/week-07.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

A parent decomposes tasks into typed DAG; parallel independent work, bounded scheduling and deterministic reducer. Required/optional dependencies and task idempotency define failure semantics.

**Architecture use case:** Divide complex research or processing into bounded parallel subtasks.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/20-hierarchical-orchestrator-worker/gcp.md) · [Diagram](../../patterns/20-hierarchical-orchestrator-worker/gcp.svg) | [Blueprint](../../patterns/20-hierarchical-orchestrator-worker/aws.md) · [Diagram](../../patterns/20-hierarchical-orchestrator-worker/aws.svg) | [Blueprint](../../patterns/20-hierarchical-orchestrator-worker/azure.md) · [Diagram](../../patterns/20-hierarchical-orchestrator-worker/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/20-hierarchical-orchestrator-worker/README.md) · [Incident runbook](../../incidents/patterns/20-hierarchical-orchestrator-worker.md) · [Fault-location image](../../incidents/patterns/20-hierarchical-orchestrator-worker.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Durable queue | Pub/Sub subscription | SQS | Service Bus queue |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Merge / deterministic reducer | Cloud Run reducer | ECS/Lambda reducer | Container Apps / Functions reducer |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T20-01 · Worked architecture scenario

**Question:** A workflow has three parallel workers 1.2, 2.4, 3.1 s, dispatch 0.2 and merge 0.4; compare sequential vs parallel ideal durations.

**Model answer:** Sequential≈1.2+2.4+3.1+0.2+0.4=7.3s; parallel≈3.1+0.2+0.4=3.7s, ignoring queue/tail/retry. Parallel increases concurrency, quota and cost bursts. Apply fanout limit, deadline, stable subtask IDs, typed result and required/optional branches. If optional worker fails, labeled partial; required fail means abstain or retry safe subset within budget.

### T20-02 · Principal / staff-level design

**Question:** Planner fanouts 100 tasks for one request, 200 concurrent parent runs. How prevent queue/model saturation and inconsistency?

**Model answer:** Bound DAG size per intent; global and per-tenant concurrency, token and queue admission, fair scheduling, work dedupe and cancellation. Token budget at dispatch, reserve reducer capacity, reject impossible plan early. Worker scoped identity, immutable input version, idempotent result ledger, deterministic merge/quality gate. Avoid uncontrolled swarm; fixed graph/serial route when throughput > latency priority.

### T20-03 · Tricky interview question

**Question:** Is fan-out always faster?

**Model answer:** No. Parallel overhead, shared dependency limits, queue wait, tail amplification, and merge can make it slower and more expensive. Use critical-path measurements and bound fan-out.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T20-04 · P1 incident interview — Worker fanout overwhelms queue and quota

**Question:** You own this architecture. Symptom: Fanout grows, queue age and model calls spike; duplicate subtask IDs. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Planner creates unbounded tasks, retries expand branches or no admission.

- **Impact / blast radius:** Orchestrator tasks and shared worker/model pools.
- **Diagnose safely:** Trace DAG size, unique work IDs, queue age, model quota and retry tree.
- **Contain / immediate mitigation:** Cap fanout/concurrency; reject further expansion, prioritize required subtasks.
- **Recovery and fallback:** Drain bounded tasks; merge only verified unique results; mark partial status. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Typed DAG, max nodes, quotas, deadline and idempotent work IDs.
- **Architectural alternative:** Sequential or fixed graph execution.
- **Verification challenge:** Submit oversized decomposition and verify capped tasks.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T20-05 · P2 incident interview — One specialist worker fails or times out

**Question:** You own this architecture. Symptom: Repeated worker error, missing shard, critical-path deadline exceeded. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Slow external dependency, worker revision error or queue timeout.

- **Impact / blast radius:** Subtask or whole task depending required dependencies.
- **Diagnose safely:** Inspect subtask ID, worker health, deadline, dependency trace and retryability.
- **Contain / immediate mitigation:** Stop repeated worker retries, cancel unrelated work if overall deadline expired.
- **Recovery and fallback:** Use approved alternate worker or return partial result with missing dependency; reconcile status. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-worker circuit breakers and explicit required/optional dependencies.
- **Architectural alternative:** Single specialist or fixed sequential execution.
- **Verification challenge:** Fail optional vs required worker; verify correct partial or terminal status.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T20-06 · P1 incident interview — Reducer merges inconsistent and duplicated outputs

**Question:** You own this architecture. Symptom: Conflicting versions, duplicated findings or wrong aggregate units. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No result contract, dedupe keys, source versions or join validation.

- **Impact / blast radius:** Combined final task; downstream decision quality.
- **Diagnose safely:** Compare task IDs, schema, source/version, units and expected output manifest.
- **Contain / immediate mitigation:** Block final answer if critical merge inconsistency; preserve valid results.
- **Recovery and fallback:** Reconcile duplicate tasks, validate normalized schema and rerun reducer. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deterministic reducer, manifest, conflict rules and evidence-based evaluation.
- **Architectural alternative:** Human synthesis for high-stakes research.
- **Verification challenge:** Deliver duplicate and conflicting worker results; require deterministic resolution.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Burst parent runs, delay optional and required workers; verify cancellation and no duplicate merge.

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
