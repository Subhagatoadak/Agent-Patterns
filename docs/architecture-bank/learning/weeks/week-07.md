# Week 07 · Governed intent contracts, FSM, worker orchestration and saga

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Versioned registry, routing, deterministic guards, fan-out, HITL and compensation. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 19 — Deterministic intent routing and workflow FSM](../topics/19-deterministic-intent-routing-and-workflow-fsm.md) · [Architecture](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/README.md) · [Incidents](../../incidents/patterns/19-deterministic-intent-routing-and-workflow-fsm.md)
- [Topic 20 — Hierarchical orchestrator-worker](../topics/20-hierarchical-orchestrator-worker.md) · [Architecture](../../patterns/20-hierarchical-orchestrator-worker/README.md) · [Incidents](../../incidents/patterns/20-hierarchical-orchestrator-worker.md)
- [Topic 21 — Durable approval and saga workflow](../topics/21-durable-approval-and-saga-workflow.md) · [Architecture](../../patterns/21-durable-approval-and-saga-workflow/README.md) · [Incidents](../../incidents/patterns/21-durable-approval-and-saga-workflow.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W07-01 · Integrated senior/principal design case

**Question:** Design a governed 500-intent workflow system with reusable 23 capabilities, 100 RPS and max 3 model calls; some intents require human approval and external writes. Show FSM, plan changes and recovery.

**Model answer:** Separate versioned intent registry and typed capabilities, deterministic route/FSM, bounded planner for nonstable tasks with registered tools. Persist run/node/attempt and state before external effect; use exact action approval+expiry, idempotency/reconciliation UNKNOWN, saga compensation only supported and approved. Max 3 calls and token deadline, cap fanout, per-tenant fairness, judge/schema on each critical route. Version compatibility and lifecycle; no raw chat storage by default, minimally approved business evidence. Test unknown intent, invalid state, stale approval, timeout after external commit and partial worker failure. Same behavior across Workflows/Step Functions/Durable Functions or orchestrator runtime.

### W07-02 · Tricky cross-question

**Question:** During incident, can planner create a new route dynamically to bypass failed agent?

**Model answer:** No. Planner may choose only authorized registered compatible capabilities within active plan and budget. Approved fallback or explicit new intent/contract, else safe abstention/degradation. Preserve external side-effect state.

## Deliverable and scoring

Draw typed FSM/DAG, status and approval contract, budget, timeout and uncertain-side-effect reconciliation.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B02 — Hohpe, Gregor & Woolf, Bobby. Enterprise Integration Patterns. Addison-Wesley.](https://www.enterpriseintegrationpatterns.com/books1.html) — Messaging, routing, channels, idempotency and integration patterns.
- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

### Video series, recordings and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V05 — AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Primary docs and papers

- [R10 — Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Reasoning/action research; add production authorization and constraints.
- [R36 — Google Cloud agentic architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components) — Control/run-time and agent designs.
- [R37 — AWS designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html) — Agent design options.
- [R38 — Azure agentic RAG](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic) — Agentic retrieval choices.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-07)
