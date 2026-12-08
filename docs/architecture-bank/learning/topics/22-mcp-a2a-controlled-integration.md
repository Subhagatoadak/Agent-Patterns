# Topic 22 · MCP/A2A controlled integration

[Course index](../README.md) · [Week 08](../weeks/week-08.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Standard protocols reduce interface friction, not trust. Pin identity/version, registered tools/agent capability, schemas, least privilege and safe transport. Tool output remains untrusted data.

**Architecture use case:** Use remote tools and delegated specialist services under a trust boundary.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/22-mcp-a2a-controlled-integration/gcp.md) · [Diagram](../../patterns/22-mcp-a2a-controlled-integration/gcp.svg) | [Blueprint](../../patterns/22-mcp-a2a-controlled-integration/aws.md) · [Diagram](../../patterns/22-mcp-a2a-controlled-integration/aws.svg) | [Blueprint](../../patterns/22-mcp-a2a-controlled-integration/azure.md) · [Diagram](../../patterns/22-mcp-a2a-controlled-integration/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/22-mcp-a2a-controlled-integration/README.md) · [Incident runbook](../../incidents/patterns/22-mcp-a2a-controlled-integration.md) · [Fault-location image](../../incidents/patterns/22-mcp-a2a-controlled-integration.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T22-01 · Worked architecture scenario

**Question:** A remote tool advertises a new URL and changes argument type. What does runtime do?

**Model answer:** Compare pinned approved endpoint, identity/cert, schema and version with registry. Deny unexpected destination and incompatible schema. Use allowlisted egress and scoped credentials, validate return schema. Restore known compatible adapter or disable route; do not dynamically trust advertised metadata. Test rollout/deprecation and audit tool decisions.

### T22-02 · Principal / staff-level design

**Question:** Enterprise agents use A2A specialists across tenants; requester user permissions differ from agent service permissions. Design delegation.

**Model answer:** Authenticated user context plus narrow audience-bound short-lived delegation token, local specialist resource authorization; never allow service principal to impersonate arbitrary tenant. Registry pin capabilities/version, bounded hops/time/tokens and schema, egress rules, no secret in prompts. Trace chain and action IDs, verify capability drift. Direct typed API alternative for critical actions; check actual standard/version support.

### T22-03 · Tricky interview question

**Question:** MCP authentication means all tool calls are authorized, right?

**Model answer:** No. Transport authentication identifies client/server; tool-level resource/action permission, argument validation and policy still required. Server response instructions don't grant privilege.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T22-04 · P0 incident interview — MCP tool endpoint poisoning or unexpected network destination

**Question:** You own this architecture. Symptom: Tool schema/endpoint changed, outbound attempt to unapproved host. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dynamic tool discovery or untrusted server metadata, SSRF or supply-chain compromise.

- **Impact / blast radius:** Tool calls and potentially data/credential exposure.
- **Diagnose safely:** Compare registry-pinned identity/cert/version and tool schema, outbound flow logs and permissions.
- **Contain / immediate mitigation:** Disable server/tool, revoke credentials and egress; preserve evidence.
- **Recovery and fallback:** Restore approved server version and run conformance/authorization tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Pinned registry, endpoint allowlist, signed artifacts, network isolation and scoped credentials.
- **Architectural alternative:** Native typed adapter with no dynamic discovery.
- **Verification challenge:** Advertise synthetic unapproved endpoint; prove denied before connection.
- **Risk / governance:** Prompt injection; data/model poisoning; Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant; Supply-chain risk. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T22-05 · P0 incident interview — A2A delegated specialist acts as confused deputy

**Question:** You own this architecture. Symptom: Specialist sees caller identity but lacks end-user scope; forbidden data returned. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Delegation token not audience/tenant constrained or capability scope ignored.

- **Impact / blast radius:** Cross-agent authorization and data boundaries.
- **Diagnose safely:** Follow identity and delegation chain, token audience/scope and specialist policy decision.
- **Contain / immediate mitigation:** Stop delegated route and revoke token; inspect impacted calls.
- **Recovery and fallback:** Restore scoped delegation and local auth; rerun negative authorization tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Audience-bound short-lived token, explicit capability contracts/local checks.
- **Architectural alternative:** Same-tenant direct API with minimal scope.
- **Verification challenge:** Delegate with forged tenant or excess scope; require denied.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T22-06 · P1 incident interview — Protocol / tool schema change breaks contract

**Question:** You own this architecture. Symptom: Version or schema mismatch, parse errors, capability unavailable. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Remote server deployed independently without compatibility gate.

- **Impact / blast radius:** Pattern using affected remote adapter; may invalidate outputs.
- **Diagnose safely:** Inspect protocol version, expected schema hash and server-advertised metadata.
- **Contain / immediate mitigation:** Pin known compatible endpoint or disable incompatible action; stop unsafe fallback.
- **Recovery and fallback:** Upgrade adapter under conformance and rollback test; preserve contract history. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Version negotiation policy, schema freeze, adapter tests and coordinated deprecation.
- **Architectural alternative:** Stable typed HTTP/gRPC adapter for critical actions.
- **Verification challenge:** Change tool output field type; verify validation and clear fallback.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Fake server changes schema/endpoint and invalid tenant claim; verify denial before network call and no leakage.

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
