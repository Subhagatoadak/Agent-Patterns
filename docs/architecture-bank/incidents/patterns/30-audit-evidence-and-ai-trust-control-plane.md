# 30 · Audit, evidence and AI trust control plane — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/30-audit-evidence-and-ai-trust-control-plane/README.md) · [GCP blueprint](../../patterns/30-audit-evidence-and-ai-trust-control-plane/gcp.md) · [AWS blueprint](../../patterns/30-audit-evidence-and-ai-trust-control-plane/aws.md) · [Azure blueprint](../../patterns/30-audit-evidence-and-ai-trust-control-plane/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Audit, evidence and AI trust control plane incident location and blast radius](30-audit-evidence-and-ai-trust-control-plane.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 30-01 — Missing or tampered evidence for high-risk decisions

**Initial severity: P1** · **Fault location:** Evidence archive  
**Cloud-specific component options:** GCP: Cloud Storage retention policy + audit logs · AWS: S3 Object Lock + CloudTrail · Azure: Immutable Blob Storage + Activity Log

**Blast radius:** Assurance/audit trail; downstream release or legal review.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Sequence gap, failed signature/integrity check, missing run/policy ID. |
| Likely root causes | Async evidence drop, permission or retention error, manual modification. These are hypotheses, not proof. |
| Diagnose and isolate | Compare run ledger with evidence events, integrity/digest and delivery lag; identify exact affected runs. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Pause evidence-critical actions or switch approved bounded buffer; protect available records. |
| Mitigate and recover | Reconcile from authoritative records only, mark irrecoverable gaps; do not fabricate evidence. |
| Prevent recurrence | Transactional outbox, immutable/purpose-limited archive, integrity checks and completeness alarms. |
| Architectural alternative | Synchronous durable evidence before critical action. |
| Learning / verification exercise | Drop evidence event or alter test digest; verify gap detection and action gate. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Supply-chain risk; Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 30-02 — Audit log stores raw secrets or personal data unnecessarily

**Initial severity: P0** · **Fault location:** Evidence archive  
**Cloud-specific component options:** GCP: Cloud Storage retention policy + audit logs · AWS: S3 Object Lock + CloudTrail · Azure: Immutable Blob Storage + Activity Log

**Blast radius:** Logs, monitoring access, retention and privacy exposure.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | DLP canary, secret or raw sensitive field detected in trace. |
| Likely root causes | Overbroad request logging, unredacted provider response or debug mode. These are hypotheses, not proof. |
| Diagnose and isolate | Trace logging schema and access history, classify fields, retention and recipients; avoid copying raw secret. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Disable unsafe log source, restrict access, rotate exposed credentials and involve privacy owner. |
| Mitigate and recover | Remove/retain affected data only under applicable policy/legal direction; verify redaction and access. |
| Prevent recurrence | Allowlisted evidence fields/hashes where appropriate, redaction at source, log access/retention review. |
| Architectural alternative | Minimal business record and scoped metadata rather than raw conversation archive. |
| Learning / verification exercise | Insert synthetic secrets/PII in test payload; prove logs never contain them. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 30-03 — Decision cannot be reproduced because contract versions missing

**Initial severity: P1** · **Fault location:** Versioned contract/agent registry  
**Cloud-specific component options:** GCP: Cloud SQL + Artifact Registry · AWS: Aurora / DynamoDB + ECR · Azure: Azure PostgreSQL + Container Registry

**Blast radius:** Affected decisions and investigation integrity.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Run trace lacks exact prompt/model/policy/index or tool version. |
| Likely root causes | Logs use mutable aliases and incomplete evidence schema. These are hypotheses, not proof. |
| Diagnose and isolate | Compare active deployment timeline, immutable registry and run evidence fields. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Suspend new evidence-critical decisions if provenance incomplete; flag affected historical records. |
| Mitigate and recover | Restore versioned manifest; reconstruct only where verifiable; document unknowns. |
| Prevent recurrence | Record version/digest, correlation, data lineage and evaluation; retention and access policy. |
| Architectural alternative | Deterministic workflow with minimal versioned facts. |
| Learning / verification exercise | Change model/prompt alias during test and require immutable run provenance. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
