# 31 · AI knowledge ingestion and data lineage — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/README.md) · [GCP blueprint](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/gcp.md) · [AWS blueprint](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/aws.md) · [Azure blueprint](../../patterns/31-ai-knowledge-ingestion-and-data-lineage/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![AI knowledge ingestion and data lineage incident location and blast radius](31-ai-knowledge-ingestion-and-data-lineage.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 31-01 — Malformed source or sensitive malware enters ingestion

**Initial severity: P2** · **Fault location:** Document parsing  
**Cloud-specific component options:** GCP: Document AI + Cloud Run · AWS: Textract + Lambda / ECS · Azure: Azure AI Document Intelligence + Functions

**Blast radius:** Processing workers and source-specific index; security exposure risk.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Parser crash, anomaly scan, rejected file or secret classification. |
| Likely root causes | Unsupported input, unsafe parser or absent file/security checks. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect approved metadata, checksum, file classification, parser sandbox/error and DLQ, not raw malicious payload. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Quarantine source; disable affected parser path; stop promotion to index. |
| Mitigate and recover | Reprocess trusted sanitized file using approved parser; review impacted derived records. |
| Prevent recurrence | Input size/type/malware checks, parser sandbox, trusted source policy and quarantine. |
| Architectural alternative | Manual document review or managed parser for accepted formats. |
| Learning / verification exercise | Submit synthetic malformed file and sensitive marker; prove no index promotion. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 31-02 — Lineage breaks between chunks/edges and source versions

**Initial severity: P1** · **Fault location:** Data catalog and lineage  
**Cloud-specific component options:** GCP: Dataplex Universal Catalog · AWS: Glue Data Catalog / DataZone · Azure: Microsoft Purview

**Blast radius:** Search citations and audit; inability to prove source or delete derived records.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Missing source/version IDs, orphan chunk/edge or lineage gap. |
| Likely root causes | Pipeline transformation dropped metadata or separate writes without transaction. These are hypotheses, not proof. |
| Diagnose and isolate | Compare source manifest, index counts, lineage IDs and sample citations; check tombstone linkage. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Block promotion of orphaned records and stale generation. |
| Mitigate and recover | Regenerate metadata and derived entries from authoritative source; reconcile. |
| Prevent recurrence | Stable IDs, versioned transform manifest, required lineage fields and validation gates. |
| Architectural alternative | Simpler single index with explicit metadata if graph unneeded. |
| Learning / verification exercise | Remove source ID from staged record; require promotion failure. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant; Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 31-03 — Index job ledger disagrees with object/vector/graph commit

**Initial severity: P1** · **Fault location:** Transactional ledger  
**Cloud-specific component options:** GCP: Cloud SQL PostgreSQL / AlloyDB · AWS: RDS PostgreSQL / Aurora PostgreSQL · Azure: Azure Database for PostgreSQL

**Blast radius:** Partial pipeline records and stale query generation.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Job SUCCESS yet incomplete index counts; source-to-index reconciliation fails. |
| Likely root causes | Distributed writes without atomic boundary; crash between stage and publish. These are hypotheses, not proof. |
| Diagnose and isolate | Check processing operation key, generation manifest, source count, status and failed stage IDs. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Prevent incomplete generation publication; stop duplicate processing of completed writes. |
| Mitigate and recover | Replay missing stages with stable IDs and reconcile each derived store. |
| Prevent recurrence | Staging manifest, outbox/checkpoints, idempotent upserts and atomic generation switch. |
| Architectural alternative | Separate independently promoted indices with explicit query compatibility policy. |
| Learning / verification exercise | Crash after vector write before graph commit; prove inconsistent generation not served. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
