# 29 · Multi-region availability and disaster recovery — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/29-multi-region-availability-and-disaster-recovery/README.md) · [GCP blueprint](../../patterns/29-multi-region-availability-and-disaster-recovery/gcp.md) · [AWS blueprint](../../patterns/29-multi-region-availability-and-disaster-recovery/aws.md) · [Azure blueprint](../../patterns/29-multi-region-availability-and-disaster-recovery/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Multi-region availability and disaster recovery incident location and blast radius](29-multi-region-availability-and-disaster-recovery.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 29-01 — Regional failover creates split-brain writes

**Initial severity: P0** · **Fault location:** Transactional ledger  
**Cloud-specific component options:** GCP: Cloud SQL PostgreSQL / AlloyDB · AWS: RDS PostgreSQL / Aurora PostgreSQL · Azure: Azure Database for PostgreSQL

**Blast radius:** Authoritative business records across primary and secondary.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Both regions accept writes, conflicting versions or replication errors. |
| Likely root causes | No fencing or incorrectly promoted secondary while primary still writable. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect writer epoch/fencing token, DB role/replication state, conflict records and timestamps. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Stop writes on both uncertain paths; establish authoritative owner, preserve logs. |
| Mitigate and recover | Reconcile records with domain owners, promote verified writer, restore replication and validate integrity. |
| Prevent recurrence | Single-writer fencing, explicit failover state, tested replication and conflict policy. |
| Architectural alternative | Active/passive write with read-only replicas. |
| Learning / verification exercise | Partition network while primary remains up; prove secondary cannot write without fencing. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant; Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 29-02 — DR destination lacks approved model capacity or residency

**Initial severity: P1** · **Fault location:** Regional standby application  
**Cloud-specific component options:** GCP: Cloud Run in secondary region · AWS: ECS Fargate in secondary region · Azure: Container Apps in secondary region

**Blast radius:** Regional outage traffic may not safely recover.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Standby app healthy but model unavailable, incompatible or prohibited region. |
| Likely root causes | DR plan covered compute only; quota, model, data policy not prevalidated. These are hypotheses, not proof. |
| Diagnose and isolate | Check destination model health/quota/capability, approved data location and state readiness. Use the [recovery-regional diagnosis recipe](../CLOUD-DIAGNOSTICS.md#recovery-regional) for authorized read-only checks. |
| Immediate containment | Do not route restricted data to unapproved region; shed load or offer safe read-only/partial fallback. |
| Mitigate and recover | Activate allowed standby if tested; otherwise restore primary and communicate degraded service. |
| Prevent recurrence | Reserve approved capacity, failover exercise with actual model/data paths and policy. |
| Architectural alternative | Regional active/passive with queued processing; local inference. |
| Learning / verification exercise | Simulate region loss and unavailable standby model; prove fail-closed routing. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 29-03 — Backup restoration or replication fails RPO/RTO

**Initial severity: P1** · **Fault location:** Object store  
**Cloud-specific component options:** GCP: Cloud Storage · AWS: S3 · Azure: Blob Storage

**Blast radius:** Tenant documents/artifacts or entire regional cell.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Restore test missing objects, version lag exceeds goal, corrupted manifest. |
| Likely root causes | Backups unverified, deletion/retention misconfigured or replication lag. These are hypotheses, not proof. |
| Diagnose and isolate | Compare backup timestamp, object versions/checksums, replication status and restore test. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Stop risky changes; preserve last known-good data/backup, isolate affected recovery path. |
| Mitigate and recover | Restore to new approved environment, validate manifests and application consistency before promotion. |
| Prevent recurrence | Periodic timed restore, immutable backup as appropriate, documented RPO/RTO and backups separate from replicas. |
| Architectural alternative | Backup-and-restore tier for lower-criticality data. |
| Learning / verification exercise | Restore selected dataset from backup and measure actual RTO/RPO. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
