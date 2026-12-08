# 21 · Durable approval and saga workflow — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/21-durable-approval-and-saga-workflow/README.md) · [GCP blueprint](../../patterns/21-durable-approval-and-saga-workflow/gcp.md) · [AWS blueprint](../../patterns/21-durable-approval-and-saga-workflow/aws.md) · [Azure blueprint](../../patterns/21-durable-approval-and-saga-workflow/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Durable approval and saga workflow incident location and blast radius](21-durable-approval-and-saga-workflow.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 21-01 — Approval replay or stale approval authorizes altered action

**Initial severity: P0** · **Fault location:** Human approval  
**Cloud-specific component options:** GCP: Cloud Run approval app + Workflows callback · AWS: Approval app + Step Functions task token · Azure: Approval app + Durable Functions external event

**Blast radius:** External writes/financial or operational effects.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Approval reused, action args changed after review, expired digest accepted. |
| Likely root causes | Approval bound to run not exact action, weak callback auth or nonce handling. These are hypotheses, not proof. |
| Diagnose and isolate | Compare actor, signed action digest, target, timestamp, expiry, callback and tool request. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable approval/action path; reject replay, revoke exposed approval token. |
| Mitigate and recover | Reconcile action execution and escalate; require new approval for any changed proposal. |
| Prevent recurrence | Bind exact action digest and approver identity, single-use nonce and expiry. |
| Architectural alternative | Read-only copilot/manual execution for irreversible actions. |
| Learning / verification exercise | Approve one action then mutate target/amount; prove denied. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 21-02 — Timeout after external write leaves outcome unknown

**Initial severity: P0** · **Fault location:** Registered tool adapter  
**Cloud-specific component options:** GCP: Private Cloud Run service · AWS: Private ECS/Lambda adapter · Azure: Private Container Apps adapter

**Blast radius:** One action; retries could multiply irreversible effects.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Worker timeout, no response yet external API may have committed. |
| Likely root causes | Network failure after write, missing idempotency/reconciliation API. These are hypotheses, not proof. |
| Diagnose and isolate | Query external system by approved correlation/idempotency key, compare execution trace. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Freeze automatic retries; quarantine uncertain action; notify owner. |
| Mitigate and recover | Determine actual outcome; retry only if proven absent and authorized; compensate if feasible and approved. |
| Prevent recurrence | External idempotency key, record attempt before dispatch, reconciliation state UNKNOWN. |
| Architectural alternative | Human-executed action or provider supporting idempotent commit. |
| Learning / verification exercise | Drop API response after simulated commit and verify no blind retry. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 21-03 — Saga compensation fails midway

**Initial severity: P1** · **Fault location:** Durable workflow  
**Cloud-specific component options:** GCP: Workflows · AWS: Step Functions Standard · Azure: Durable Functions

**Blast radius:** Business process and state consistency across integrations.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Compensation error, inconsistent records and workflow terminal failure. |
| Likely root causes | Nonreversible step, lost permission, concurrent modification or invalid reverse contract. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect saga journal, committed effects, compensatable flags and external current state. Use the [workflow diagnosis recipe](../CLOUD-DIAGNOSTICS.md#workflow) for authorized read-only checks. |
| Immediate containment | Stop further automated compensation if uncertain; isolate affected business records. |
| Mitigate and recover | Manual reconciliation with owners; perform only approved supported reversal. |
| Prevent recurrence | Predefine effect/compensation contracts and transactional boundaries; test business invariants. |
| Architectural alternative | Single transactional service or manual approval before irreversible step. |
| Learning / verification exercise | Force failure after first successful write and failed reversal; verify escalation. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
