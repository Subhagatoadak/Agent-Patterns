# Topic 26 · Private network and zero trust

[Course index](../README.md) · [Week 09](../weeks/week-09.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Zero trust is continuous authorization, least privilege, workload identity and segmentation; private IP alone doesn't establish trust. Distinguish control-plane/public endpoints, private data paths, DNS and egress.

**Architecture use case:** Run regulated internal applications without public model/data endpoints where supported.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/gcp.md) · [Diagram](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/gcp.svg) | [Blueprint](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/aws.md) · [Diagram](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/aws.svg) | [Blueprint](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/azure.md) · [Diagram](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/README.md) · [Incident runbook](../../incidents/patterns/26-private-network-and-zero-trust-ai-landing-zone.md) · [Fault-location image](../../incidents/patterns/26-private-network-and-zero-trust-ai-landing-zone.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | Cognito / enterprise OIDC + IAM | Microsoft Entra ID + RBAC |
| Private connectivity | VPC, PSC, private service access as supported | VPC endpoints / PrivateLink as supported | VNet integration, Private Link and private DNS |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Keys / secret boundary | Cloud KMS + Secret Manager | KMS + Secrets Manager | Key Vault / managed HSM |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T26-01 · Worked architecture scenario

**Question:** App resolves model endpoint public IP after private endpoint deployed; model invocation forbidden over public path. Diagnose and choose safe fallback.

**Model answer:** Check DNS from actual workload, private DNS zone link/resolution, routes and endpoint health, security rules and TLS host. Inspect authorized connectivity only; do not switch to public route to fix outage. Fail closed or use approved local endpoint/queue, repair DNS and verify private path with synthetic checks. IaC and policy guard against public fallback.

### T26-02 · Principal / staff-level design

**Question:** Design shared landing zone for three clouds with data residency and service-to-service auth.

**Model answer:** Use cloud-local VPC/VNet and private endpoints where supported, distinct ingress/egress and DNS, scoped short-lived workload identity, identity federation instead of long-lived keys, explicit trust conditions and local resource authorization. Encrypt and log minimal metadata; verify real endpoint paths and region/model policy. Independent cells reduce cross-cloud dependency. If private endpoint unavailable, approved proxy/local deployment or reject requirement, not assumed equivalence.

### T26-03 · Tricky interview question

**Question:** Traffic is encrypted TLS; can we skip network segmentation?

**Model answer:** No. TLS protects in transit under valid configuration, not authorization or compromised workload egress. Restrict identities and outbound destinations, private path where needed, validate certificates and policy.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T26-04 · P1 incident interview — Private DNS or endpoint misconfiguration makes model unreachable

**Question:** You own this architecture. Symptom: Connection timeout, DNS resolves public IP or NXDOMAIN; auth otherwise fine. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Private endpoint/DNS zone missing or linked wrong VPC/VNet, routing error.

- **Impact / blast radius:** Applications bound to private connectivity or region.
- **Diagnose safely:** From approved workload check DNS resolution, endpoint health, routes, firewall and TLS hostname; do not send secrets.
- **Contain / immediate mitigation:** Stop requests to unreachable endpoint, fail closed if public route forbidden.
- **Recovery and fallback:** Repair private DNS/route and verify through trusted workload; restore gradual traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** IaC private endpoint/DNS tests, connectivity canary and explicit egress deny.
- **Architectural alternative:** Approved private proxy or local model where supported.
- **Verification challenge:** Break DNS or deny route; ensure no prohibited public fallback.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T26-05 · P0 incident interview — Credential or encryption-key access misconfigured or exposed

**Question:** You own this architecture. Symptom: AccessDenied, secret use by unexpected principal or expired key. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Overbroad IAM, secret in logs/prompt, rotation without identity policy updates.

- **Impact / blast radius:** Protected service identities, data and possibly multiple environments.
- **Diagnose safely:** Audit identity, role binding, key version and last access metadata; avoid copying secrets.
- **Contain / immediate mitigation:** Revoke/rotate compromised credential through incident process; isolate affected service; maintain approved availability path.
- **Recovery and fallback:** Reissue scoped identity, verify encryption/decryption access and rollback integration. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Short-lived workload identity, vault references, least privilege and rotation drills.
- **Architectural alternative:** Managed identity instead of static secret.
- **Verification challenge:** Rotate test credential and attempt unauthorized key access; prove deny.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T26-06 · P0 incident interview — Unintended public egress or endpoint bypass

**Question:** You own this architecture. Symptom: Outbound network flow unknown or public model/data endpoint reachable. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Default internet route, DNS fallback, broad proxy allowlist or public service enabled.

- **Impact / blast radius:** Data residency and exfiltration risk, affected network cell.
- **Diagnose safely:** Inspect network flows, DNS, routes, egress policy and endpoint configuration; correlate request IDs.
- **Contain / immediate mitigation:** Disable unauthorized public route and isolate workload; assess transmitted data.
- **Recovery and fallback:** Establish private path, restrictive firewall/egress and scoped identity; verify negative reachability. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Private-only policy with exceptions reviewed, IaC policy tests and egress logging.
- **Architectural alternative:** Local private deployment when provider lacks compliant private endpoint.
- **Verification challenge:** Try synthetic connection to unapproved destination from runtime; prove blocked.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Simulate private DNS NXDOMAIN and wrong region endpoint; prove no public fallback and negative identity access.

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
