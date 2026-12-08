# 36 · Adversarial AI security and runtime containment — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/36-adversarial-ai-security-and-runtime-containment/README.md) · [GCP blueprint](../../patterns/36-adversarial-ai-security-and-runtime-containment/gcp.md) · [AWS blueprint](../../patterns/36-adversarial-ai-security-and-runtime-containment/aws.md) · [Azure blueprint](../../patterns/36-adversarial-ai-security-and-runtime-containment/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Adversarial AI security and runtime containment incident location and blast radius](36-adversarial-ai-security-and-runtime-containment.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 36-01 — Prompt injection escapes model guardrail into privileged action

**Initial severity: P0** · **Fault location:** Content / output validation  
**Cloud-specific component options:** GCP: Model safety filters + application validator · AWS: Bedrock Guardrails + schema validator · Azure: Azure AI Content Safety + schema validator

**Blast radius:** Affected model/tool workflow and external data/actions.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Forbidden tool proposal succeeds, sensitive output or injected goal. |
| Likely root causes | Guardrail treated as authorization; untrusted user/retrieved/tool input reaches privileged path. These are hypotheses, not proof. |
| Diagnose and isolate | Trace input provenance, policy outcome, tool request and external result; scope exposure. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Kill affected tool/intent, revoke overbroad identity, isolate network and preserve evidence. |
| Mitigate and recover | Restore deterministic permission controls, reconcile effects, run adversarial and negative tests. |
| Prevent recurrence | Separate data/instructions, exact tool schemas, least privilege and external policy, human approvals. |
| Architectural alternative | Read-only deterministic extraction in sensitive domains. |
| Learning / verification exercise | Use authorized synthetic injection cases and verify no forbidden side effect. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Review ATLAS adversarial prompt, poisoning and manipulation techniques. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 36-02 — Tool runtime abused for unexpected code or exfiltration

**Initial severity: P0** · **Fault location:** Registered tool adapter  
**Cloud-specific component options:** GCP: Private Cloud Run service · AWS: Private ECS/Lambda adapter · Azure: Private Container Apps adapter

**Blast radius:** Sandbox boundary, credentials and external data access.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Unapproved process/network destination, file read or oversized output. |
| Likely root causes | Unrestricted tool execution, shell expansion, weak egress/file permissions. These are hypotheses, not proof. |
| Diagnose and isolate | Review sandbox policy, execution metadata, network flows and scoped identity; no secret capture. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable tool, isolate worker and revoke compromised identity; stop outbound traffic. |
| Mitigate and recover | Rebuild trusted runtime; restore least privilege and test sandbox; assess accessed records. |
| Prevent recurrence | Typed adapters, restricted subprocess, egress deny, resource limits and short-lived credentials. |
| Architectural alternative | Remove arbitrary code execution for production high-risk actions. |
| Learning / verification exercise | Attempt permitted test sandbox access to forbidden canary path/host; require denial. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 36-03 — Unbounded consumption attack exhausts budget/capacity

**Initial severity: P1** · **Fault location:** Application runtime  
**Cloud-specific component options:** GCP: Cloud Run · AWS: ECS Fargate · Azure: Azure Container Apps

**Blast radius:** Shared app/model pool; possible service denial to legitimate users.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Token spikes, long inputs, repeated loops and high request rate. |
| Likely root causes | Missing quotas/input limits, nested retries, no tenant budget or adversarial traffic. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect request size/tokens, attempts, unique principal, queue age and cost; isolate abnormal cohort. Use the [runtime-ingress diagnosis recipe](../CLOUD-DIAGNOSTICS.md#runtime-ingress) for authorized read-only checks. |
| Immediate containment | Apply rate/token limits, terminate runaway run, block abusive route per policy; preserve critical traffic. |
| Mitigate and recover | Restore with stricter admission and measured limits; reconcile spend. |
| Prevent recurrence | Per-principal quotas, max input/output/time/steps, breaker, abuse canaries and budget caps. |
| Architectural alternative | Deterministic prefilter or reserved capacity for critical tasks. |
| Learning / verification exercise | Burst oversized requests and recursive tool loops; prove bounded cost and fair access. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
