# 35 · Polyglot persistence for enterprise AI — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/35-polyglot-persistence-for-enterprise-ai/README.md) · [GCP blueprint](../../patterns/35-polyglot-persistence-for-enterprise-ai/gcp.md) · [AWS blueprint](../../patterns/35-polyglot-persistence-for-enterprise-ai/aws.md) · [Azure blueprint](../../patterns/35-polyglot-persistence-for-enterprise-ai/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Polyglot persistence for enterprise AI incident location and blast radius](35-polyglot-persistence-for-enterprise-ai.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 35-01 — Authoritative record and derived storage diverge

**Initial severity: P1** · **Fault location:** Transactional ledger  
**Cloud-specific component options:** GCP: Cloud SQL PostgreSQL / AlloyDB · AWS: RDS PostgreSQL / Aurora PostgreSQL · Azure: Azure Database for PostgreSQL

**Blast radius:** Affected business records, cache/index/graph responses.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Reconciliation gaps, old versions in derived stores, contradictory results. |
| Likely root causes | Dual writes or crash between DB and message publish, missing outbox. These are hypotheses, not proof. |
| Diagnose and isolate | Compare relational commit/version, outbox/CDC watermark, derived IDs and write results. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Stop unsafe derived reads or use verified authority; do not overwrite source with stale index. |
| Mitigate and recover | Replay missing outbox/CDC events, rebuild generation and reconcile. |
| Prevent recurrence | Source-of-truth rules, transactional outbox, versioned idempotent derived writes. |
| Architectural alternative | Single PostgreSQL+pgvector for moderate workload and simpler consistency. |
| Learning / verification exercise | Crash after DB commit before event publish; prove recovery from outbox. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 35-02 — Deletion or revocation fails across polyglot stores

**Initial severity: P0** · **Fault location:** Exact cache  
**Cloud-specific component options:** GCP: Memorystore (Redis / Valkey) · AWS: ElastiCache (Valkey / Redis OSS) · Azure: Azure Managed Redis

**Blast radius:** Personal or restricted knowledge remains retrievable.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Source deletion succeeds but cache/vector/graph still accessible. |
| Likely root causes | Independent TTL/retention and missing cross-store tombstone manifest. These are hypotheses, not proof. |
| Diagnose and isolate | Trace record ID and policy version across all stores and verify negative query under revoked identity. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Deny affected namespace/generation, bypass caches; involve privacy/security if exposure. |
| Mitigate and recover | Propagate correction/tombstone, reconcile all stores and approved backup/log exceptions. |
| Prevent recurrence | Authoritative access check, deletion orchestration manifest, versioned cache/index and ownership. |
| Architectural alternative | Consolidate stores or minimize derived copies. |
| Learning / verification exercise | Delete key from SQL, delay index event, test no unauthorized hit anywhere. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 35-03 — PostgreSQL connection pool exhausted by AI concurrency

**Initial severity: P1** · **Fault location:** Transactional ledger  
**Cloud-specific component options:** GCP: Cloud SQL PostgreSQL / AlloyDB · AWS: RDS PostgreSQL / Aurora PostgreSQL · Azure: Azure Database for PostgreSQL

**Blast radius:** Transactional state and retrieval paths sharing DB.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Connection timeout, max sessions reached, long idle transactions. |
| Likely root causes | Per-request new DB connection, worker fanout or long transaction; no pool cap. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect connection count/active waits, pool usage, lock/read query duration; redact sensitive query text. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Limit admission/worker concurrency, close leaked idle connections via approved procedure; avoid terminating critical writer blindly. |
| Mitigate and recover | Tune pool/queries, verify transactions and capacity; restore traffic gradually. |
| Prevent recurrence | Connection pooling, bounded async concurrency, transaction deadlines, isolated pool for workers. |
| Architectural alternative | Read replica or dedicated vector service if load warrants. |
| Learning / verification exercise | Load test fanout with limited pool; ensure queue and graceful rejection. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
