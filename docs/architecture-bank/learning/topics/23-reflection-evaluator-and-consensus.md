# Topic 23 · Reflection, evaluator and consensus

[Course index](../README.md) · [Week 08](../weeks/week-08.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Separate model generation, independent objective validation and bounded critique/revision. Judge error rates matter; consensus is not factual evidence if models share biases or sources.

**Architecture use case:** Improve verifiable outputs using independent evaluation and bounded revision.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/23-reflection-evaluator-and-consensus/gcp.md) · [Diagram](../../patterns/23-reflection-evaluator-and-consensus/gcp.svg) | [Blueprint](../../patterns/23-reflection-evaluator-and-consensus/aws.md) · [Diagram](../../patterns/23-reflection-evaluator-and-consensus/aws.svg) | [Blueprint](../../patterns/23-reflection-evaluator-and-consensus/azure.md) · [Diagram](../../patterns/23-reflection-evaluator-and-consensus/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/23-reflection-evaluator-and-consensus/README.md) · [Incident runbook](../../incidents/patterns/23-reflection-evaluator-and-consensus.md) · [Fault-location image](../../incidents/patterns/23-reflection-evaluator-and-consensus.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Secondary model endpoint | Second eligible Gemini/model deployment | Alternate Bedrock model / regional endpoint | Alternate Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T23-01 · Worked architecture scenario

**Question:** Generator produces 80 correct out of 100; judge accepts 76 correct + 8 incorrect. Calculate acceptance precision and false accept rate among incorrect.

**Model answer:** Accepted precision 76/(76+8)=90.5%; false accept rate among 20 incorrect=8/20=40%. Judge misses 4 correct (5% false reject among correct). Do not optimize acceptance volume; use gold labels, independent objective checks and calibrated policy by risk. Bound revisions; abstain if required evidence absent.

### T23-02 · Principal / staff-level design

**Question:** Two models and judge improve pass rate but cost triples; solve optimal verification strategy.

**Model answer:** Measure incremental quality per task class and cost per correct outcome. Use deterministic checks first, route uncertain/high-risk to independent verifier and limited critique, not all tasks. Test correlated errors, evaluator drift/holdout, judge false accepts, latency and subgroup failures. Consensus requires independent evidence, not majority vote. Define stop rule and fallback human/read-only for high-impact tasks.

### T23-03 · Tricky interview question

**Question:** If 5 models independently agree, probability wrong = error probability to fifth power?

**Model answer:** Only under strong independent error assumptions which usually fail with shared training/prompt/retrieval. Measure correlated errors and verify against authoritative evidence. More models may reinforce same hallucination.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T23-04 · P1 incident interview — Evaluator falsely approves invalid output

**Question:** You own this architecture. Symptom: High judge pass rate while deterministic/gold accuracy drops. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Judge prompt/model drift, correlated generator errors or rubric leak.

- **Impact / blast radius:** Quality-critical output and downstream decisions.
- **Diagnose safely:** Compare judge false accept/reject against labeled set and objective checks; slice by task/model.
- **Contain / immediate mitigation:** Disable affected auto-accept route, require deterministic/human verification.
- **Recovery and fallback:** Recalibrate judge, add independent labels, release only after regression pass. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned evaluator, holdout gold and adversarial set, objective validators.
- **Architectural alternative:** Rule-based verification or human review for critical evidence.
- **Verification challenge:** Feed known incorrect answer persuasive explanation; require fail.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T23-05 · P1 incident interview — Reflection cycle grows without quality gain

**Question:** You own this architecture. Symptom: Repeated critique/revise loops with unchanged output quality. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No convergence, weak stop threshold or conflicting objectives.

- **Impact / blast radius:** Run latency/token budget and shared quota.
- **Diagnose safely:** Trace iteration count, score delta, remaining budget and repeated response hash.
- **Contain / immediate mitigation:** Terminate loop at bound; return best verified output or abstain.
- **Recovery and fallback:** Tune stop criteria and use fixed revision cap, validate improvements on holdout. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Max iterations and total budget, monotonic improvement check.
- **Architectural alternative:** Single-pass model plus deterministic validator.
- **Verification challenge:** Create unsatisfiable rubric; verify fixed termination and no excess call.
- **Risk / governance:** Unbounded consumption; Misinformation; validation and grounding. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T23-06 · P1 incident interview — Ensemble models agree on same hallucination

**Question:** You own this architecture. Symptom: Multi-model agreement but external evidence contradicts claim. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Shared training/source bias or correlated prompt framing; vote treated as fact.

- **Impact / blast radius:** Final answers despite apparent consensus.
- **Diagnose safely:** Check source support, shared dependencies, objective truth set and model versions.
- **Contain / immediate mitigation:** Block consensus-only acceptance for unsupported facts.
- **Recovery and fallback:** Require independent authoritative evidence and rerun gold positives/negatives. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Use diversity where measured, independent verification and abstention.
- **Architectural alternative:** Single model with strong RAG/citation checks.
- **Verification challenge:** Feed common misconception all models repeat; require independent fact check.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Build judge confusion matrix with persuasive incorrect outputs; measure precision and cost against simple deterministic baseline.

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
