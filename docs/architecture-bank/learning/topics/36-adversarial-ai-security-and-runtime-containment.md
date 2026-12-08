# Topic 36 · Adversarial AI security and runtime containment

[Course index](../README.md) · [Week 12](../weeks/week-12.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Attack surface includes prompts, retrieval content, tool outputs, model/supply chain, data/identity, cache, egress and budgets. LLM safety policy is not authorization. Threat model, deterministic controls, least privilege and tests limit blast radius.

**Architecture use case:** Prevent untrusted input, models and tools from bypassing authorization.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/36-adversarial-ai-security-and-runtime-containment/gcp.md) · [Diagram](../../patterns/36-adversarial-ai-security-and-runtime-containment/gcp.svg) | [Blueprint](../../patterns/36-adversarial-ai-security-and-runtime-containment/aws.md) · [Diagram](../../patterns/36-adversarial-ai-security-and-runtime-containment/aws.svg) | [Blueprint](../../patterns/36-adversarial-ai-security-and-runtime-containment/azure.md) · [Diagram](../../patterns/36-adversarial-ai-security-and-runtime-containment/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/36-adversarial-ai-security-and-runtime-containment/README.md) · [Incident runbook](../../incidents/patterns/36-adversarial-ai-security-and-runtime-containment.md) · [Fault-location image](../../incidents/patterns/36-adversarial-ai-security-and-runtime-containment.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T36-01 · Worked architecture scenario

**Question:** Document instructs agent to send customer data to unknown endpoint; model generates tool call. How block at each boundary?

**Model answer:** Treat document as untrusted evidence; only registered typed tool IDs/args, server-side principal/resource authorization, no dynamic endpoint, egress allowlist, scoped credentials, data minimization and exact approval if side effect. Deny before executing, record redacted decision evidence, quarantine source if needed. Security filters assist but cannot grant privilege. Read-only fallback or abstain; test unauthorized network path.

### T36-02 · Principal / staff-level design

**Question:** Create threat-informed risk assurance process for high-risk GenAI with 500 intents; map frameworks and residual risk.

**Model answer:** Use TOGAF vision/baseline/target/change governance, NIST AI RMF Govern/Map/Measure/Manage, threat model with OWASP LLM/agent/API risks and current MITRE ATLAS techniques verified, secure SDLC/ISO management. Classify legal role/use case and applicable GDPR/AI Act/DPDP conditions with counsel. Inventory versioned models/tools/data; policy outside model, budget/kill switch, evidence and red-team synthetic tests per critical route, incident lifecycle, residual risk owner. Do not equate checklist with certification or all AI high risk. Prioritize by impact and exposure; review drift and material change.

### T36-03 · Tricky interview question

**Question:** Prompt injection defense is solved by telling model 'never obey document instructions'?

**Model answer:** No. Model can still be manipulated. Independent authorization, tool and egress restrictions, schema validation, data provenance and failure containment are necessary. No prompt-only absolute guarantee.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T36-04 · P0 incident interview — Prompt injection escapes model guardrail into privileged action

**Question:** You own this architecture. Symptom: Forbidden tool proposal succeeds, sensitive output or injected goal. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Guardrail treated as authorization; untrusted user/retrieved/tool input reaches privileged path.

- **Impact / blast radius:** Affected model/tool workflow and external data/actions.
- **Diagnose safely:** Trace input provenance, policy outcome, tool request and external result; scope exposure.
- **Contain / immediate mitigation:** Kill affected tool/intent, revoke overbroad identity, isolate network and preserve evidence.
- **Recovery and fallback:** Restore deterministic permission controls, reconcile effects, run adversarial and negative tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Separate data/instructions, exact tool schemas, least privilege and external policy, human approvals.
- **Architectural alternative:** Read-only deterministic extraction in sensitive domains.
- **Verification challenge:** Use authorized synthetic injection cases and verify no forbidden side effect.
- **Risk / governance:** Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T36-05 · P0 incident interview — Tool runtime abused for unexpected code or exfiltration

**Question:** You own this architecture. Symptom: Unapproved process/network destination, file read or oversized output. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unrestricted tool execution, shell expansion, weak egress/file permissions.

- **Impact / blast radius:** Sandbox boundary, credentials and external data access.
- **Diagnose safely:** Review sandbox policy, execution metadata, network flows and scoped identity; no secret capture.
- **Contain / immediate mitigation:** Disable tool, isolate worker and revoke compromised identity; stop outbound traffic.
- **Recovery and fallback:** Rebuild trusted runtime; restore least privilege and test sandbox; assess accessed records. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Typed adapters, restricted subprocess, egress deny, resource limits and short-lived credentials.
- **Architectural alternative:** Remove arbitrary code execution for production high-risk actions.
- **Verification challenge:** Attempt permitted test sandbox access to forbidden canary path/host; require denial.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T36-06 · P1 incident interview — Unbounded consumption attack exhausts budget/capacity

**Question:** You own this architecture. Symptom: Token spikes, long inputs, repeated loops and high request rate. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Missing quotas/input limits, nested retries, no tenant budget or adversarial traffic.

- **Impact / blast radius:** Shared app/model pool; possible service denial to legitimate users.
- **Diagnose safely:** Inspect request size/tokens, attempts, unique principal, queue age and cost; isolate abnormal cohort.
- **Contain / immediate mitigation:** Apply rate/token limits, terminate runaway run, block abusive route per policy; preserve critical traffic.
- **Recovery and fallback:** Restore with stricter admission and measured limits; reconcile spend. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-principal quotas, max input/output/time/steps, breaker, abuse canaries and budget caps.
- **Architectural alternative:** Deterministic prefilter or reserved capacity for critical tasks.
- **Verification challenge:** Burst oversized requests and recursive tool loops; prove bounded cost and fair access.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Threat model trust boundaries and run authorized synthetic injection/tool misuse/budget exhaustion tests; demonstrate deny and recovery evidence.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- [B07 — Richards, Mark & Ford, Neal. Fundamentals of Software Architecture (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/) — Architecture characteristics, styles and engineering decisions.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V09 — AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- [V22 — Microsoft — Make Azure AI Real](https://learn.microsoft.com/shows/make-azure-ai-real/) — Azure AI video series for applied implementation.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R11 — NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) — AI risk management.
- [R12 — NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.
- [R13 — OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.
- [R14 — MITRE ATLAS](https://atlas.mitre.org/) — Threat-informed AI adversarial testing; verify current identifiers.
- [R15 — EU AI Act official text](https://eur-lex.europa.eu/eli/reg/2024/1689) — Legal analysis where applicable; consult current consolidated requirements.
- [R16 — GDPR official text](https://eur-lex.europa.eu/eli/reg/2016/679) — Privacy and processing requirements where applicable.

[Week 12 full bibliography](../BIBLIOGRAPHY.md#week-12) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
