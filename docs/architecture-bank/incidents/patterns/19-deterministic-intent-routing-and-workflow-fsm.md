# 19 · Deterministic intent routing and workflow FSM — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/README.md) · [GCP blueprint](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/gcp.md) · [AWS blueprint](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/aws.md) · [Azure blueprint](../../patterns/19-deterministic-intent-routing-and-workflow-fsm/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Deterministic intent routing and workflow FSM incident location and blast radius](19-deterministic-intent-routing-and-workflow-fsm.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 19-01 — Intent registry version drift between orchestrator and runtime

**Initial severity: P1** · **Fault location:** Versioned contract/agent registry  
**Cloud-specific component options:** GCP: Cloud SQL + Artifact Registry · AWS: Aurora / DynamoDB + ECR · Azure: Azure PostgreSQL + Container Registry

**Blast radius:** Specific intent/version, potentially wrong workflows.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Contract schema mismatch, version-not-found or policy denial after deploy. |
| Likely root causes | Nonatomic registry/runtime release, stale cached manifest or rollback mismatch. These are hypotheses, not proof. |
| Diagnose and isolate | Compare active manifest digest, runtime version, schema and per-node trace. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Disable mismatched intent route; use known compatible version only after approval. |
| Mitigate and recover | Restore consistent registry/runtime/prompt bundle; rerun contract tests and canary. |
| Prevent recurrence | Atomic promotion, immutable version pin, compatibility checks and rollback manifest. |
| Architectural alternative | Precompiled versioned workflow bundles. |
| Learning / verification exercise | Deploy incompatible tool schema while old workflows active; verify denied and rollback. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Supply-chain risk.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 19-02 — FSM invalid transition or stuck run

**Initial severity: P1** · **Fault location:** Durable workflow  
**Cloud-specific component options:** GCP: Workflows · AWS: Step Functions Standard · Azure: Durable Functions

**Blast radius:** Runs on one intent or node; worker and queue capacity.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Run repeats state, unknown transition, missing checkpoint or expired deadline. |
| Likely root causes | Invalid node output, transition guard bug or lost commit. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect transition journal, allowed state graph, node input/output schema, deadline and lease. Use the [workflow diagnosis recipe](../CLOUD-DIAGNOSTICS.md#workflow) for authorized read-only checks. |
| Immediate containment | Pause affected intent; fence workers and stop invalid transitions. |
| Mitigate and recover | Reconcile state and external effects, recover only from valid durable checkpoint. |
| Prevent recurrence | Explicit state transition guards, terminal timeout, idempotency, invariant tests. |
| Architectural alternative | Fixed sequential workflow for simpler intent. |
| Learning / verification exercise | Simulate invalid transition and crash after commit; verify no illegal edge. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 19-03 — Intent-locked workflow attempts unauthorized side effect

**Initial severity: P0** · **Fault location:** Registered tool adapter  
**Cloud-specific component options:** GCP: Private Cloud Run service · AWS: Private ECS/Lambda adapter · Azure: Private Container Apps adapter

**Blast radius:** External systems and records touched by affected tool.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Tool request outside active plan or policy, unexpected write. |
| Likely root causes | Model output treated as executable action, registry scope bypass or stale approval. These are hypotheses, not proof. |
| Diagnose and isolate | Trace contract/plan version, requested tool and args, principal and approval digest. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Kill affected intent/tool, revoke write privilege, reconcile any external action. |
| Mitigate and recover | Restore approved adapter and policy version; verify no effects outside contract. |
| Prevent recurrence | Least privilege, schema contracts, exact action approval, deny unregistered operations. |
| Architectural alternative | Read-only workflow or deterministic action adapter. |
| Learning / verification exercise | Force model to emit write outside intent; verify request never reaches external API. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
