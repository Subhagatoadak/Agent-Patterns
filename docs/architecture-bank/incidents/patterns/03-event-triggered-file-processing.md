# 03 · Event-triggered file processing — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/03-event-triggered-file-processing/README.md) · [GCP blueprint](../../patterns/03-event-triggered-file-processing/gcp.md) · [AWS blueprint](../../patterns/03-event-triggered-file-processing/aws.md) · [Azure blueprint](../../patterns/03-event-triggered-file-processing/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Event-triggered file processing incident location and blast radius](03-event-triggered-file-processing.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 03-01 — Duplicate file events produce duplicate jobs

**Initial severity: P1** · **Fault location:** Event handler  
**Cloud-specific component options:** GCP: Cloud Run functions · AWS: Lambda · Azure: Azure Functions

**Blast radius:** Affected object versions; duplicate model spend and output writes.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Same object generation has multiple job IDs or repeated invoice/summary. |
| Likely root causes | At-least-once event delivery, retries after ack failure, missing unique operation key. These are hypotheses, not proof. |
| Diagnose and isolate | Correlate event ID, object generation/checksum, job ledger and result commit timestamps. Use the [events-queues diagnosis recipe](../CLOUD-DIAGNOSTICS.md#events-queues) for authorized read-only checks. |
| Immediate containment | Pause duplicate workers for affected source; enforce unique operation key and skip committed outputs. |
| Mitigate and recover | Reconcile canonical result, retain one committed version, account for possible duplicate model costs. |
| Prevent recurrence | Transactional job claim, version-aware event idempotency, acknowledgment after durable state. |
| Architectural alternative | Workflow engine with durable checkpoints; batch manifest for predictable feeds. |
| Learning / verification exercise | Replay identical event after successful model call and before ack; verify one commit. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 03-02 — Poison or unsupported PDF causes retry loop

**Initial severity: P2** · **Fault location:** Document parsing  
**Cloud-specific component options:** GCP: Document AI + Cloud Run · AWS: Textract + Lambda / ECS · Azure: Azure AI Document Intelligence + Functions

**Blast radius:** Single document or entire queue if workers congested.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Parsing crashes or OOM; same message attempts increasing; DLQ grows. |
| Likely root causes | Malformed file, decompression bomb, password protection or unsupported format. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect file metadata, size, checksum and parser error code in isolated sandbox; check attempts and queue lag. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Quarantine specific object; cap retries and concurrency; avoid parsing attacker file unsandboxed. |
| Mitigate and recover | Review document, regenerate trusted file or route to approved alternate parser; replay only after fix. |
| Prevent recurrence | File type/size/page caps, sandbox, timeout, retry classification and DLQ alarms. |
| Architectural alternative | Manual review or managed document parser with supported formats. |
| Learning / verification exercise | Submit corrupt and oversized synthetic documents; verify quarantine and unrelated throughput. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Prompt injection; data/model poisoning; Unbounded consumption.
- MITRE ATLAS — Review ATLAS adversarial prompt, poisoning and manipulation techniques. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 03-03 — Dead-letter messages accumulate unnoticed

**Initial severity: P2** · **Fault location:** Dead-letter destination  
**Cloud-specific component options:** GCP: Pub/Sub dead-letter topic · AWS: SQS dead-letter queue · Azure: Service Bus DLQ

**Blast radius:** Files in failed partition; downstream knowledge or reports stale.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Nonzero DLQ plus expected vs committed file count divergence. |
| Likely root causes | Missing alarm, permanent schema mismatch or exhausted retry budget. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect DLQ metadata, first/last failures, schema version and owning source; do not indiscriminately redrive. Use the [events-queues diagnosis recipe](../CLOUD-DIAGNOSTICS.md#events-queues) for authorized read-only checks. |
| Immediate containment | Stop broken producer/version; keep failed messages isolated and preserve event IDs. |
| Mitigate and recover | Fix parser/schema, dry-run a sample, replay bounded authorized cohort and reconcile input/output manifest. |
| Prevent recurrence | DLQ ownership, age thresholds, replay approval, poison classification and reconciliation. |
| Architectural alternative | Separate queue per feed to reduce blast radius. |
| Learning / verification exercise | Inject incompatible schema and verify DLQ page + approved replay procedure. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
