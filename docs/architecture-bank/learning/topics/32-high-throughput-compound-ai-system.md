# Topic 32 · Compound AI throughput

[Course index](../README.md) · [Week 11](../weeks/week-11.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Compound architecture composes retrieval, tools, model, verifier and reducer under end-to-end deadlines. Parallel branches trade latency for fan-out pressure. Measure critical path and dependency error correlations.

**Architecture use case:** Combine retrieval, specialized models and deterministic processing under explicit latency budgets.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/32-high-throughput-compound-ai-system/gcp.md) · [Diagram](../../patterns/32-high-throughput-compound-ai-system/gcp.svg) | [Blueprint](../../patterns/32-high-throughput-compound-ai-system/aws.md) · [Diagram](../../patterns/32-high-throughput-compound-ai-system/aws.svg) | [Blueprint](../../patterns/32-high-throughput-compound-ai-system/azure.md) · [Diagram](../../patterns/32-high-throughput-compound-ai-system/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/32-high-throughput-compound-ai-system/README.md) · [Incident runbook](../../incidents/patterns/32-high-throughput-compound-ai-system.md) · [Fault-location image](../../incidents/patterns/32-high-throughput-compound-ai-system.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Hybrid retrieval | AlloyDB pgvector + text search or Vector Search + text retriever | OpenSearch lexical + vector search | Azure AI Search hybrid search |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Merge / deterministic reducer | Cloud Run reducer | ECS/Lambda reducer | Container Apps / Functions reducer |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T32-01 · Worked architecture scenario

**Question:** 60 RPS, each request uses retriever, tool and 2 model calls; one tool 5s average, model 2s average. What scaling constraints?

**Model answer:** Tool in-flight 60×5=300, model calls 120/s×2=240 average in-flight, plus retrieval and reducer; actual tail and queue vary. Parallelize independent branches, cap per-dependency concurrency/attempts, reserve verification budget and use approved partial results for optional branch failure. Compute token RPM/TPM separately. Fix slow tool, precompute or queue if user deadline incompatible. Scaling app cannot increase tool quota.

### T32-02 · Principal / staff-level design

**Question:** Five required dependent services each independently 99.9% available; compute serial composite and challenge assumption.

**Model answer:** 0.999^5≈99.50%, ignoring correlated faults, retries, optional paths and quality. Each dependency must meet allocated budget or redesign using optional/degraded alternatives, cache/precompute, bulkheads and independent failure domains. Do not assume independence or multiply vendor SLAs as guarantee. Measure end-to-end success and critical path, error-budget burn, queue and per-tenant budgets.

### T32-03 · Tricky interview question

**Question:** Adding retries improves availability unconditionally?

**Model answer:** No. Retries can amplify load, exceed deadline, duplicate side effects or mask outage; global bounded attempts, jitter, breaker and semantic idempotency matter.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T32-04 · P1 incident interview — Fan-out dependency latency blows end-to-end deadline

**Question:** You own this architecture. Symptom: Critical path exceeds budget despite healthy individual average latency. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No stage deadlines, serial dependency where parallelizable, slow optional branch.

- **Impact / blast radius:** Compound requests depending on slow branch; shared downstream queues.
- **Diagnose safely:** Trace critical path and p95/p99 by stage, fanout count, deadline remaining.
- **Contain / immediate mitigation:** Cancel optional branch, open slow dependency breaker; return approved partial coverage.
- **Recovery and fallback:** Tune stage budgets/parallelism and restore after SLO test. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deadline propagation, required vs optional graph, bulkheads and cancellation.
- **Architectural alternative:** Precompute slow data or simplify pipeline.
- **Verification challenge:** Delay one optional and one mandatory dependency; verify correct partial/abort behavior.
- **Risk / governance:** Unbounded consumption. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T32-05 · P1 incident interview — Retry storm propagates between compound services

**Question:** You own this architecture. Symptom: Attempts multiply per hop, 429/5xx rise, queue age grows. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nested retries at every layer, no global retry budget or idempotency.

- **Impact / blast radius:** Gateway, retrieval, tools and shared model capacity.
- **Diagnose safely:** Trace parent/run IDs, attempt counts by layer and dependency error types.
- **Contain / immediate mitigation:** Disable redundant retries, impose global retry cap, throttle admission and circuit break.
- **Recovery and fallback:** Recover dependencies, gradually restore traffic, reconcile uncertain effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Single owner for retry policy, jitter/deadline and per-node breaker, idempotency.
- **Architectural alternative:** Async handling for slow or unreliable integrations.
- **Verification challenge:** Inject 503 at one downstream node and prove retry amplification bounded.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T32-06 · P1 incident interview — Compound outputs combine inconsistent data/model versions

**Question:** You own this architecture. Symptom: Join contains mismatched snapshot, units or schema; validation failure. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Parallel branches independently query changing source or deployment alias.

- **Impact / blast radius:** Result correctness; analytical decision risk.
- **Diagnose safely:** Compare versioned source, schema, units/timestamp and model contract for each branch.
- **Contain / immediate mitigation:** Block final answer if required branch incompatible, label partial where allowed.
- **Recovery and fallback:** Use consistent snapshot/contract or rerun only affected read branches; verify merger. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Explicit version contract at DAG dispatch, deterministic merge invariants and evidence.
- **Architectural alternative:** Single consistent query when strong consistency needed.
- **Verification challenge:** Change source version during parallel fanout; prove version mismatch detected.
- **Risk / governance:** Supply-chain risk; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Inject 503 at dependency plus slow optional branch; verify bounded retry, deadline and partial result semantics.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.

### Videos, series and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V08 — AWS — Multi-Region Disaster Recovery](https://aws.amazon.com/video/watch/c24c182eefd/) — Regional failure and recovery design.
- [V15 — Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- [V17 — MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.

### Technical documentation / papers

- [R01 — Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- [R02 — AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- [R03 — Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- [R44 — Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.
- [R12 — NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.

[Week 11 full bibliography](../BIBLIOGRAPHY.md#week-11) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
