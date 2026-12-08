# 07 · CDC-driven incremental indexing — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/07-cdc-driven-incremental-indexing/README.md) · [GCP blueprint](../../patterns/07-cdc-driven-incremental-indexing/gcp.md) · [AWS blueprint](../../patterns/07-cdc-driven-incremental-indexing/aws.md) · [Azure blueprint](../../patterns/07-cdc-driven-incremental-indexing/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![CDC-driven incremental indexing incident location and blast radius](07-cdc-driven-incremental-indexing.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 07-01 — CDC stream gap or missed updates

**Initial severity: P1** · **Fault location:** Change data capture  
**Cloud-specific component options:** GCP: Datastream / transactional outbox relay · AWS: DMS / outbox relay · Azure: Debezium / outbox relay + Event Hubs

**Blast radius:** Derived index behind authoritative database; affected records.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Source log position advances without downstream watermark; lag spike. |
| Likely root causes | Connector restart, expired log retention, lost checkpoint or permission change. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect connector checkpoint, source WAL/binlog retention, source counts, lag and event IDs. Use the [events-queues diagnosis recipe](../CLOUD-DIAGNOSTICS.md#events-queues) for authorized read-only checks. |
| Immediate containment | Mark affected index generation stale; deny freshness-sensitive results. |
| Mitigate and recover | Resume from retained checkpoint; if missing, consistent snapshot + replay; reconcile source-to-index. |
| Prevent recurrence | Durable checkpoints, retention horizon, change stream monitoring and periodic full reconciliation. |
| Architectural alternative | Transactional outbox with source version when native CDC unavailable. |
| Learning / verification exercise | Stop CDC beyond retention window; verify snapshot recovery and no missed versions. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 07-02 — Delete or ACL revocation missing from vector index

**Initial severity: P0** · **Fault location:** Vector search index  
**Cloud-specific component options:** GCP: Vertex AI Vector Search / equivalent Agent Platform vector search · AWS: OpenSearch Service / Serverless vector index · Azure: Azure AI Search vector index

**Blast radius:** Unauthorized retrieval for affected document/tenant potentially privacy breach.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Canary query retrieves deleted/forbidden chunk, source/index versions differ. |
| Likely root causes | Tombstone not processed, filter incorrectly applied, stale replica/cache. These are hypotheses, not proof. |
| Diagnose and isolate | Trace source ACL change to CDC, index and serving authorization version; test denied identity. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Deny affected old index generation/namespace immediately; disable cache; investigate exposure. |
| Mitigate and recover | Propagate tombstone, rebuild/reconcile all derived stores, validate negative retrieval tests. |
| Prevent recurrence | Fail closed on stale entitlement, stable source version, deletion tests and bounded revocation SLA. |
| Architectural alternative | Real-time authoritative permission lookup in retrieval path. |
| Learning / verification exercise | Delete document or revoke group while index lagged; confirm no unauthorized result. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 07-03 — Out-of-order upsert resurrects previous content

**Initial severity: P1** · **Fault location:** Indexing worker  
**Cloud-specific component options:** GCP: Cloud Run jobs / Dataflow · AWS: ECS tasks / Lambda · Azure: Container Apps jobs / Functions

**Blast radius:** Affected document records and search citations.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Index version lower than source or old version replaces new. |
| Likely root causes | Concurrent workers and insufficient version guard. These are hypotheses, not proof. |
| Diagnose and isolate | Compare event version ordering, conditional write outcomes, chunk IDs and manifest. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Stop publishing regressed generation, fence outdated worker. |
| Mitigate and recover | Reapply latest authoritative version/tombstone, reconcile index records. |
| Prevent recurrence | Monotonic source version check, idempotent upserts, generation promotion. |
| Architectural alternative | Rebuild small index from consistent snapshot. |
| Learning / verification exercise | Replay version 3 then 2 then tombstone; assert final state deleted. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
