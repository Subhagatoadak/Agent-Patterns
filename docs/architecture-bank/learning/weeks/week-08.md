# Week 08 · Agentic retrieval, protocol trust and evaluator design

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Bounded reasoning, MCP/A2A, tool authorization, independent verification and correlated error. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 15 — Agentic retrieval with bounded search](../topics/15-agentic-retrieval-with-bounded-search.md) · [Architecture](../../patterns/15-agentic-retrieval-with-bounded-search/README.md) · [Incidents](../../incidents/patterns/15-agentic-retrieval-with-bounded-search.md)
- [Topic 22 — MCP / A2A controlled integration](../topics/22-mcp-a2a-controlled-integration.md) · [Architecture](../../patterns/22-mcp-a2a-controlled-integration/README.md) · [Incidents](../../incidents/patterns/22-mcp-a2a-controlled-integration.md)
- [Topic 23 — Reflection, evaluator and consensus](../topics/23-reflection-evaluator-and-consensus.md) · [Architecture](../../patterns/23-reflection-evaluator-and-consensus/README.md) · [Incidents](../../incidents/patterns/23-reflection-evaluator-and-consensus.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W08-01 · Integrated senior/principal design case

**Question:** Complex research request uses bounded retrieval, MCP/A2A specialists and judge; 5 worker sources, deadline 8s, cost budget 10k tokens. A specialist advertises changed capabilities, judge approves unsupported claim. Defend system.

**Model answer:** Create immutable plan with scope/max calls, token/time allocation and required/optional sources. Pin registry endpoint/identity/schema, narrow delegated token and local entitlement; deny unexpected server metadata, egress. Parallel independent retrieval with fanout cap and evidence minimum, check provenance and causal conflict; judge false accept calibrated with independent gold facts, deterministic citation validators and max revision. If required evidence unavailable abstain, partial only disclosed. Test loops, malicious tool and correlated hallucinations. Use fixed retrieval/typed adapter for high-risk tasks.

### W08-02 · Tricky cross-question

**Question:** Do three consistent judges justify treating output as verified?

**Model answer:** No. Correlated model/source errors may agree. Require independent authoritative evidence and objective validators; measure judge false accept, not just agreement.

## Deliverable and scoring

Define plan contract, registered tool schema, scoped delegation, judge confusion matrix and adversarial tests.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- [B10 — Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.
- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.

### Video series, recordings and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V07 — AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- [V14 — Microsoft — MCP tools in Azure API Management](https://learn.microsoft.com/lv-lv/shows/azure-friday/mcp-tools-in-azure-api-management-secure-govern-and-scale-your-ai-workflows/) — Secure and govern tool integration.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Primary docs and papers

- [R10 — Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Reasoning/action research; add production authorization and constraints.
- [R36 — Google Cloud agentic architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components) — Control/run-time and agent designs.
- [R37 — AWS designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html) — Agent design options.
- [R38 — Azure agentic RAG](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic) — Agentic retrieval choices.
- [R13 — OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-08)
