# Topic 24 · Enterprise model gateway

[Course index](../README.md) · [Week 09](../weeks/week-09.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Centralize identity, provider adapters, capability and residency policy, per-tenant quotas, breaker, deadlines, cost evidence and routing. A gateway must not turn into shared single point of failure.

**Architecture use case:** Centralize policy, usage accounting and model failover across teams.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/gcp.md) · [Diagram](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/gcp.svg) | [Blueprint](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/aws.md) · [Diagram](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/aws.svg) | [Blueprint](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/azure.md) · [Diagram](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/README.md) · [Incident runbook](../../incidents/patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking.md) · [Fault-location image](../../incidents/patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | Cognito / enterprise OIDC + IAM | Microsoft Entra ID + RBAC |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Secondary model endpoint | Second eligible Gemini/model deployment | Alternate Bedrock model / regional endpoint | Alternate Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T24-01 · Worked architecture scenario

**Question:** Primary provider 429, fallback has 40% less capacity and different model schema. What conditions allow failover?

**Model answer:** Check exact allowed region/provider and data class, capability/structured schema/model conformance, available quota, latency, cost and remaining deadline. Circuit break primary; shed or queue optional work. Route only approved compatible model, not generic default; return safe degraded answer/abstain otherwise. Track distinct invocation IDs and reconciliation; no retry of partial side effect.

### T24-02 · Principal / staff-level design

**Question:** Design multi-tenant model gateway with 300 RPS and nested SDK retries. How avoid nonlinear retry amplification?

**Model answer:** One retry owner, global attempt/token budget/deadline propagated, disable redundant nested retries. Separate pools/bulkheads by provider, tenant and workload class, breaker states and half-open probes; adaptive rate admission, fair queueing, reserved capacity. Capability registry and policy each route including fallback; high availability gateway, idempotency ledger, redacted traces and usage reconciliation. At 3 attempts per layer 3 layers can cause 27 calls; bound to explicit maximum at root. Use direct endpoint for isolated workload if gateway overhead unjustified.

### T24-03 · Tricky interview question

**Question:** Should fallback always use cheaper or faster model?

**Model answer:** No. Capability, quality, authorization, data residency and schema compatibility dominate; cost/latency are secondary within approved alternatives. If no eligible candidate, fail closed or queue.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T24-04 · P1 incident interview — Primary model latency/5xx cascades through gateway

**Question:** You own this architecture. Symptom: High timeout/5xx, p99 rises, breaker failures or fallback storm. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Provider/dependency degradation, long context or overloaded pool.

- **Impact / blast radius:** All traffic to primary deployment plus shared fallback if retries amplify.
- **Diagnose safely:** Group by deployment/region, timeout and token size; inspect breaker state and Retry-After.
- **Contain / immediate mitigation:** Open circuit, skip futile retries, shed load; fallback only compatible authorized routes.
- **Recovery and fallback:** Half-open probes and gradual ramp; validate schema/quality, cost and data residency. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-provider breaker, bulkhead, deadlines, rate limits and fallback conformance tests.
- **Architectural alternative:** Async queue or separate reserved-capacity pool.
- **Verification challenge:** Inject 50% 5xx then sustained timeout; verify bounded failover.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T24-05 · P0 incident interview — Failover routes sensitive request to unapproved provider/region

**Question:** You own this architecture. Symptom: Fallback endpoint or residency differs from active contract. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Availability prioritized over allowlist, default fallback bypasses policy.

- **Impact / blast radius:** Affected requests with restricted data; governance breach.
- **Diagnose safely:** Compare selected provider, region, capability and data classification with active route policy.
- **Contain / immediate mitigation:** Disable fallback immediately, block affected route; assess transmitted data.
- **Recovery and fallback:** Restore allowed routing table and strict policy checks, validate deny tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Capability/residency registry, policy every route including fallback, fail closed.
- **Architectural alternative:** Local-only model endpoints or approved same-region alternate.
- **Verification challenge:** Simulate model outage for local-only request; verify no prohibited fallback.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T24-06 · P1 incident interview — Cost and token accounting diverges after retry or streaming cancel

**Question:** You own this architecture. Symptom: Provider bills exceed internal counters; canceled streams missing usage. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nontransactional usage events, missing final metadata or duplicate call accounting.

- **Impact / blast radius:** Budget owners, tenant quotas and financial planning.
- **Diagnose safely:** Compare per-provider request ID and actual usage, attempts, stream final event and ledger.
- **Contain / immediate mitigation:** Restrict spend on affected routes; never claim exact per-request cost if unknown.
- **Recovery and fallback:** Reconcile provider billing/usage aggregates, record adjustments and fix accounting event. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Unique invocation IDs, separate estimated vs final usage and reconciliation.
- **Architectural alternative:** Provider billing export as authoritative monthly source.
- **Verification challenge:** Cancel stream and retry after timeout; verify distinct invocations and reconciled totals.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Inject primary 429/5xx and restricted residency request; prove approved fallback only, cost bound and no retry storm.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.

### Videos, series and courses

- [V03 — Google Skills — Professional Cloud Architect learning path](https://www.skills.google/paths/12?locale=en) — Video/course/lab path; account/subscription may be needed.
- [V09 — AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- [V14 — Microsoft — MCP tools in Azure API Management](https://learn.microsoft.com/lv-lv/shows/azure-friday/mcp-tools-in-azure-api-management-secure-govern-and-scale-your-ai-workflows/) — Secure and govern tool integration.
- [V16 — Microsoft Learn — training for solution architects](https://learn.microsoft.com/en-us/training/career-paths/solution-architect) — Provider learning path and courses.

### Technical documentation / papers

- [R01 — Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- [R02 — AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- [R03 — Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- [R42 — Azure gateway in front of Foundry model backends](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend) — Model gateway and routing.
- [R43 — AWS multi-tenant GenAI gateway](https://aws.amazon.com/solutions/multi-tenant-generative-ai-gateway-with-cost-and-usage-tracking-on-aws/) — Model gateway and cost.
- [R44 — Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.

[Week 09 full bibliography](../BIBLIOGRAPHY.md#week-09) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
