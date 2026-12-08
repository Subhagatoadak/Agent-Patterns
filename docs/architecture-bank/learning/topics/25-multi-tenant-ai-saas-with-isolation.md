# Topic 25 · Multi-tenant AI SaaS

[Course index](../README.md) · [Week 09](../weeks/week-09.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Isolation covers identity, retrieval, cache, state, model quota, telemetry and control plane. Silo/pool/bridge tenancy is a risk and cost choice. Tenant comes from verified identity not client headers.

**Architecture use case:** Host multiple enterprise customers using a shared control plane and isolated data boundaries.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/25-multi-tenant-ai-saas-with-isolation/gcp.md) · [Diagram](../../patterns/25-multi-tenant-ai-saas-with-isolation/gcp.svg) | [Blueprint](../../patterns/25-multi-tenant-ai-saas-with-isolation/aws.md) · [Diagram](../../patterns/25-multi-tenant-ai-saas-with-isolation/aws.svg) | [Blueprint](../../patterns/25-multi-tenant-ai-saas-with-isolation/azure.md) · [Diagram](../../patterns/25-multi-tenant-ai-saas-with-isolation/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/25-multi-tenant-ai-saas-with-isolation/README.md) · [Incident runbook](../../incidents/patterns/25-multi-tenant-ai-saas-with-isolation.md) · [Fault-location image](../../incidents/patterns/25-multi-tenant-ai-saas-with-isolation.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | Cognito / enterprise OIDC + IAM | Microsoft Entra ID + RBAC |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Exact cache | Memorystore (Redis / Valkey) | ElastiCache (Valkey / Redis OSS) | Azure Managed Redis |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T25-01 · Worked architecture scenario

**Question:** One tenant consumes 70% of shared tokens while 49 tenants experience slow queries; propose scalable fairness.

**Model answer:** Allocate per-tenant request/concurrency/token budgets and weighted fair queues, reserve critical capacity, throttle noisy tenant, measure p95 and cost attribution by tenant. Separate pools for workloads or hard-isolated high-risk tenants. Shared model quota may be global; partition or reserve capacity realistically. Cache/index scoped by tenant and entitlement; isolate failures with cell architecture.

### T25-02 · Principal / staff-level design

**Question:** Build 500-tenant SaaS, 10 high-regulation customers, 490 lower-risk; compare silo/pool/bridge.

**Model answer:** Pool lower-risk where robust logical enforcement, quotas and negative tests suffice. Silo high-risk data/runtime/keys/possibly accounts; bridge shared policy/control and dedicated data planes. Evaluate identity, residency, blast radius, upgrades, observability, backup/deletion and economics; establish tenant placement and migration. Every derived store/cache uses same signed scope and local reauthorization. Avoid relying on app filter alone. No universal answer; document requirements and ADR.

### T25-03 · Tricky interview question

**Question:** Separate namespaces in Kubernetes guarantee tenant isolation?

**Model answer:** No. Namespaces alone not a security boundary; network policies, RBAC, workload identity, secrets, resource quotas, runtime isolation and data-plane permissions matter. High-risk tenants may require dedicated clusters/accounts.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T25-04 · P0 incident interview — Tenant isolation breaks in shared control plane

**Question:** You own this architecture. Symptom: Client-supplied tenant override, authorization canary returns other-tenant object. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Tenant derived from request header rather than trusted claim, missing policy at downstream service.

- **Impact / blast radius:** Potentially multiple tenants and downstream stores.
- **Diagnose safely:** Trace authenticated issuer/audience and tenant claim, authorization decisions, query namespace and cache key.
- **Contain / immediate mitigation:** Deny affected route; isolate tenant boundaries, revoke broad access and escalate privacy/security.
- **Recovery and fallback:** Assess actual access, repair identity propagation, verify all negative tests and rotate credentials where exposed. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Signed tenant context and local policy enforcement, resource-level policies, isolated data plane for high-risk tenants.
- **Architectural alternative:** Single-tenant cells or bridge isolation model.
- **Verification challenge:** Try forged tenant header and cross-tenant object ID at every boundary; prove denial.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T25-05 · P1 incident interview — Noisy-neighbor tenant starves shared AI capacity

**Question:** You own this architecture. Symptom: One tenant consumes disproportionate tokens/queue, p95 rises for others. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Shared FIFO and model quota; absent tenant budgets and fair admission.

- **Impact / blast radius:** Other tenants in shared quota or worker pool.
- **Diagnose safely:** Break down tokens, requests, queue age, concurrency, cache usage per tenant and pool.
- **Contain / immediate mitigation:** Throttle offending tenant under policy, reserve critical capacity and stop admission if needed.
- **Recovery and fallback:** Restore fairness, process queued work within SLA, reconcile chargeback. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-tenant quotas, weighted fair queues, bulkheads and token-cost limits.
- **Architectural alternative:** Dedicated capacity or silo for high-throughput tenants.
- **Verification challenge:** Flood one synthetic tenant; measure unaffected tenant SLO.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T25-06 · P0 incident interview — Cache and retrieval namespaces disagree with tenant ownership

**Question:** You own this architecture. Symptom: DB deny but cache hit or vector index retrieves old tenant content. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Inconsistent cache/index namespace or ACL version after entitlement change.

- **Impact / blast radius:** Cached results may leak data despite secure primary storage.
- **Diagnose safely:** Compare source-of-truth tenant policy, cache/index key, authorization timestamp and result lineage.
- **Contain / immediate mitigation:** Disable derived read paths for affected namespace; preserve evidence.
- **Recovery and fallback:** Invalidate scoped caches, rebuild/verify derived indices and access checks before restoring. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Shared identity/ACL contract across stores, versioned keys and deletion/revocation tests.
- **Architectural alternative:** Tenant-specific physical cache/index or no response cache.
- **Verification challenge:** Revoke user entitlement with cache warm and index lagged; prove no access.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Warm cache and index per tenant, forge header, revoke entitlement and flood one tenant; verify isolation and fairness.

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
