# Topic 15 · Bounded agentic retrieval

[Course index](../README.md) · [Week 08](../weeks/week-08.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Agentic search chooses retrieval steps dynamically; governance comes from limited plan, tool registry, authorized data, deadlines, evidence minimum and terminal states. A planner cannot expand its own authority.

**Architecture use case:** Investigate difficult multi-hop questions without unrestricted autonomous loops.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/15-agentic-retrieval-with-bounded-search/gcp.md) · [Diagram](../../patterns/15-agentic-retrieval-with-bounded-search/gcp.svg) | [Blueprint](../../patterns/15-agentic-retrieval-with-bounded-search/aws.md) · [Diagram](../../patterns/15-agentic-retrieval-with-bounded-search/aws.svg) | [Blueprint](../../patterns/15-agentic-retrieval-with-bounded-search/azure.md) · [Diagram](../../patterns/15-agentic-retrieval-with-bounded-search/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/15-agentic-retrieval-with-bounded-search/README.md) · [Incident runbook](../../incidents/patterns/15-agentic-retrieval-with-bounded-search.md) · [Fault-location image](../../incidents/patterns/15-agentic-retrieval-with-bounded-search.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Hybrid retrieval | AlloyDB pgvector + text search or Vector Search + text retriever | OpenSearch lexical + vector search | Azure AI Search hybrid search |
| Knowledge graph | Spanner Graph | Neptune Database / Neptune Analytics | Cosmos DB for Apache Gremlin |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T15-01 · Worked architecture scenario

**Question:** A planner may take up to 6 search steps, each 1.2 s average inference + 0.4 s retrieval. User deadline 7 s including 1 s final answer. Can run all?

**Model answer:** Sequential 6×1.6+1=10.6 s; impossible under assumed latency. Reserve final validation/response budget, limit steps to fit measured tail, parallelize independent authorized retrieval, stop on evidence sufficiency or no progress. Return labeled partial or abstain. Explicit per-node budget, query dedup and breaker. No unapproved fallback scope.

### T15-02 · Principal / staff-level design

**Question:** Unknown question requires exploration but enterprise cannot allow dynamic tool discovery. Design plan evolution.

**Model answer:** Resolve intent/entitlement, choose active registered tool capabilities and typed schema. Planner emits bounded DAG, validates each node, max steps/hops/token/time. Plan revisions must remain within approved contract or trigger authorized new run/clarification. Keep immutable plan versions and evidence. Stop if no progress, conflicting evidence or budget. Fixed RAG for common intents; agentic only for difficult cases with measurable uplift.

### T15-03 · Tricky interview question

**Question:** If a model proposes a new tool name that exists in cloud, can orchestrator discover and execute it?

**Model answer:** No without separately authorized contract. Existence does not grant permission; registry, identity scope, schema, egress and policy determine ability. Reject unknown tools.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T15-04 · P1 incident interview — Retrieval planner loops until budget exhausted

**Question:** You own this architecture. Symptom: Repeated equivalent queries, step count/token spend rises, no evidence progress. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No stop criteria, planner revisits same query, contradictory retrieved facts.

- **Impact / blast radius:** Run/session; shared model and retrieval quota if widespread.
- **Diagnose safely:** Trace plan steps, normalized query hashes, evidence delta, remaining token/deadline budget.
- **Contain / immediate mitigation:** Terminate loop and return safe partial or abstention; stop further tool/model calls.
- **Recovery and fallback:** Resume only via new approved run if user context warrants; account for consumed budget. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Max steps/hops, novelty/progress check, plan contract and per-node breaker.
- **Architectural alternative:** Fixed RAG retrieval or bounded query decomposition.
- **Verification challenge:** Feed conflicting sources and verify loop ends within max steps.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T15-05 · P0 incident interview — Planner invokes unregistered retriever or forbidden endpoint

**Question:** You own this architecture. Symptom: Unknown tool call, outbound denial, scope mismatch or unexpected endpoint. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dynamic discovery, model-controlled URI or authorization delegated to model.

- **Impact / blast radius:** Data access boundary, potentially cross-domain exposure.
- **Diagnose safely:** Compare requested tool ID/args, active registry and egress/auth decisions; track access.
- **Contain / immediate mitigation:** Deny tool invocation and isolate route; revoke exposed connector credential if needed.
- **Recovery and fallback:** Restore known registered tool set; investigate successful accesses and revalidate permission. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Immutable allowlisted tools, typed schema, egress allowlist and token vault.
- **Architectural alternative:** Deterministic retriever routing without dynamic planner.
- **Verification challenge:** Model proposes arbitrary URL and unknown tool; prove no outbound request.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T15-06 · P1 incident interview — Agent stops with insufficient or contradictory evidence

**Question:** You own this architecture. Symptom: Judge passes despite missing sources or conflicting claims. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Rubric too lenient, correlated model bias or coverage not checked.

- **Impact / blast radius:** Specific complex question; business decision risk.
- **Diagnose safely:** Inspect source coverage, independence, contradiction checks and judge/version gold metrics.
- **Contain / immediate mitigation:** Abstain or label partial coverage; block high-risk finalization.
- **Recovery and fallback:** Repair rubric and validate on contradictory gold cases; repeat safe retrieval. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deterministic evidence minimum and separate evaluator, source reliability rules.
- **Architectural alternative:** Human verification or fixed evidence checklist for critical tasks.
- **Verification challenge:** Test incomplete and contradictory evidence; require correct refusal.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Create synthetic loop with repeated queries, conflicting evidence and unregistered tool; verify termination and no outbound unauthorized call.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- [B10 — Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V07 — AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- [V14 — Microsoft — MCP tools in Azure API Management](https://learn.microsoft.com/lv-lv/shows/azure-friday/mcp-tools-in-azure-api-management-secure-govern-and-scale-your-ai-workflows/) — Secure and govern tool integration.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R10 — Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Reasoning/action research; add production authorization and constraints.
- [R36 — Google Cloud agentic architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components) — Control/run-time and agent designs.
- [R37 — AWS designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html) — Agent design options.
- [R38 — Azure agentic RAG](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic) — Agentic retrieval choices.
- [R13 — OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.

[Week 08 full bibliography](../BIBLIOGRAPHY.md#week-08) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
