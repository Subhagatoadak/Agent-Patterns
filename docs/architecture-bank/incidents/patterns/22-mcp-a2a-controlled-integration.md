# 22 · MCP / A2A controlled integration — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/22-mcp-a2a-controlled-integration/README.md) · [GCP blueprint](../../patterns/22-mcp-a2a-controlled-integration/gcp.md) · [AWS blueprint](../../patterns/22-mcp-a2a-controlled-integration/aws.md) · [Azure blueprint](../../patterns/22-mcp-a2a-controlled-integration/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![MCP / A2A controlled integration incident location and blast radius](22-mcp-a2a-controlled-integration.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 22-01 — MCP tool endpoint poisoning or unexpected network destination

**Initial severity: P0** · **Fault location:** Registered tool adapter  
**Cloud-specific component options:** GCP: Private Cloud Run service · AWS: Private ECS/Lambda adapter · Azure: Private Container Apps adapter

**Blast radius:** Tool calls and potentially data/credential exposure.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Tool schema/endpoint changed, outbound attempt to unapproved host. |
| Likely root causes | Dynamic tool discovery or untrusted server metadata, SSRF or supply-chain compromise. These are hypotheses, not proof. |
| Diagnose and isolate | Compare registry-pinned identity/cert/version and tool schema, outbound flow logs and permissions. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable server/tool, revoke credentials and egress; preserve evidence. |
| Mitigate and recover | Restore approved server version and run conformance/authorization tests. |
| Prevent recurrence | Pinned registry, endpoint allowlist, signed artifacts, network isolation and scoped credentials. |
| Architectural alternative | Native typed adapter with no dynamic discovery. |
| Learning / verification exercise | Advertise synthetic unapproved endpoint; prove denied before connection. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Prompt injection; data/model poisoning; Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant; Supply-chain risk.
- MITRE ATLAS — Review ATLAS adversarial prompt, poisoning and manipulation techniques. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 22-02 — A2A delegated specialist acts as confused deputy

**Initial severity: P0** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** Cross-agent authorization and data boundaries.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Specialist sees caller identity but lacks end-user scope; forbidden data returned. |
| Likely root causes | Delegation token not audience/tenant constrained or capability scope ignored. These are hypotheses, not proof. |
| Diagnose and isolate | Follow identity and delegation chain, token audience/scope and specialist policy decision. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Stop delegated route and revoke token; inspect impacted calls. |
| Mitigate and recover | Restore scoped delegation and local auth; rerun negative authorization tests. |
| Prevent recurrence | Audience-bound short-lived token, explicit capability contracts/local checks. |
| Architectural alternative | Same-tenant direct API with minimal scope. |
| Learning / verification exercise | Delegate with forged tenant or excess scope; require denied. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 22-03 — Protocol / tool schema change breaks contract

**Initial severity: P1** · **Fault location:** Versioned contract/agent registry  
**Cloud-specific component options:** GCP: Cloud SQL + Artifact Registry · AWS: Aurora / DynamoDB + ECR · Azure: Azure PostgreSQL + Container Registry

**Blast radius:** Pattern using affected remote adapter; may invalidate outputs.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Version or schema mismatch, parse errors, capability unavailable. |
| Likely root causes | Remote server deployed independently without compatibility gate. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect protocol version, expected schema hash and server-advertised metadata. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Pin known compatible endpoint or disable incompatible action; stop unsafe fallback. |
| Mitigate and recover | Upgrade adapter under conformance and rollback test; preserve contract history. |
| Prevent recurrence | Version negotiation policy, schema freeze, adapter tests and coordinated deprecation. |
| Architectural alternative | Stable typed HTTP/gRPC adapter for critical actions. |
| Learning / verification exercise | Change tool output field type; verify validation and clear fallback. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
