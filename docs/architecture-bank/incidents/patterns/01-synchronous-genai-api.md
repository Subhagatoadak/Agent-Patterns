# 01 · Synchronous GenAI API — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/01-synchronous-genai-api/README.md) · [GCP blueprint](../../patterns/01-synchronous-genai-api/gcp.md) · [AWS blueprint](../../patterns/01-synchronous-genai-api/aws.md) · [Azure blueprint](../../patterns/01-synchronous-genai-api/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Synchronous GenAI API incident location and blast radius](01-synchronous-genai-api.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 01-01 — Managed model API throttling (429)

**Initial severity: P1** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** Requests routed to the saturated deployment or quota pool; shared gateway can amplify impact.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | 429/RESOURCE_EXHAUSTED spikes, rising retry and token counts, stable application CPU. |
| Likely root causes | Token or request quota exhausted, burst rate exceeded, shared capacity or retry storm. These are hypotheses, not proof. |
| Diagnose and isolate | Group errors by provider/model/region/tenant, distinguish input vs output token rate and limit type, correlate provider request IDs and Retry-After. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Stop retry amplification; enforce admission control and deadline; temporarily shed low-priority traffic. |
| Mitigate and recover | After capacity stabilizes, gradually restore traffic; validate quota and conformance before approved fallback; reconcile duplicate charges. |
| Prevent recurrence | Per-tenant token buckets, bounded exponential jitter, adaptive concurrency, separate latency and batch budgets. |
| Architectural alternative | Reserved capacity or asynchronous queue where appropriate. |
| Learning / verification exercise | Inject 429 at 20% load and verify bounded attempts and no duplicate business writes. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 01-02 — Gateway 502/503 and unhealthy application

**Initial severity: P1** · **Fault location:** Application runtime  
**Cloud-specific component options:** GCP: Cloud Run · AWS: ECS Fargate · Azure: Azure Container Apps

**Blast radius:** All requests routed to failing revision, zone or backend.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Ingress 502/503, cold start or readiness failures, no matching app trace. |
| Likely root causes | Bad deployment, TLS/backend health check, container crash, thread/connection exhaustion. These are hypotheses, not proof. |
| Diagnose and isolate | Trace request from ingress to backend; inspect healthy targets, revision rollout, CPU/memory and readiness; confirm health endpoint not invoking LLM. Use the [runtime-ingress diagnosis recipe](../CLOUD-DIAGNOSTICS.md#runtime-ingress) for authorized read-only checks. |
| Immediate containment | Pause bad revision traffic and shed load; revert only via approved rollout procedure. |
| Mitigate and recover | Roll back known-good revision, test private dependencies and synthetic requests, then increase traffic. |
| Prevent recurrence | Startup/readiness probes, connection pools, canary, autoscaling and distinct dependency health endpoints. |
| Architectural alternative | Managed serverless service for stateless burst or containers with warm capacity. |
| Learning / verification exercise | Terminate a replica and simulate a failed readiness probe; ensure healthy routes stay live. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 01-03 — Malformed or unsafe model response reaches caller

**Initial severity: P0** · **Fault location:** Content / output validation  
**Cloud-specific component options:** GCP: Model safety filters + application validator · AWS: Bedrock Guardrails + schema validator · Azure: Azure AI Content Safety + schema validator

**Blast radius:** Affected answers, downstream consumers and possible unsafe actions.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Schema validation errors, unexpected JSON fields, unsafe output reports. |
| Likely root causes | Model/prompt change, skipped validator or streaming bypass; untrusted output treated as executable. These are hypotheses, not proof. |
| Diagnose and isolate | Compare model/version and validator logs with golden schema; trace downstream action and exact output handling. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable vulnerable action/route; do not execute model output; preserve redacted evidence. |
| Mitigate and recover | Restore known-good schema/model, validate or reprocess safe read-only outputs; reconcile side effects. |
| Prevent recurrence | Strict schema allowlist, deterministic validator, escaping and model conformance gates. |
| Architectural alternative | Use typed templates or a constrained grammar for high-risk outputs. |
| Learning / verification exercise | Return malformed JSON and malicious HTML/tool payload in test; prove rejection and safe rendering. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
