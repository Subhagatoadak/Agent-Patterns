# 18 · Long-term memory with consent — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/18-long-term-memory-with-consent/README.md) · [GCP blueprint](../../patterns/18-long-term-memory-with-consent/gcp.md) · [AWS blueprint](../../patterns/18-long-term-memory-with-consent/aws.md) · [Azure blueprint](../../patterns/18-long-term-memory-with-consent/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Long-term memory with consent incident location and blast radius](18-long-term-memory-with-consent.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 18-01 — Long-term memory cross-user read or consent mismatch

**Initial severity: P0** · **Fault location:** Document / state store  
**Cloud-specific component options:** GCP: Firestore · AWS: DynamoDB · Azure: Cosmos DB for NoSQL

**Blast radius:** Users sharing key space; privacy exposure.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Recall of another user's fact or absent consent/processing scope. |
| Likely root causes | Global session/user key, flawed entitlement, policy not checked on recall. These are hypotheses, not proof. |
| Diagnose and isolate | Trace memory ID and principal from authenticated claim, scope, consent/processing record, version. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Disable affected memory route and isolate namespace; privacy incident assessment. |
| Mitigate and recover | Correct key/ACLs, remove unauthorized records under policy, test negative recall. |
| Prevent recurrence | Tenant/principal partition, purpose/retention metadata, explicit rights workflows. |
| Architectural alternative | Ephemeral context with minimal structured preference record. |
| Learning / verification exercise | Insert memory for user A then ask as user B; prove deny. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 18-02 — Memory deletion fails in derived embedding index

**Initial severity: P0** · **Fault location:** Vector search index  
**Cloud-specific component options:** GCP: Vertex AI Vector Search / equivalent Agent Platform vector search · AWS: OpenSearch Service / Serverless vector index · Azure: Azure AI Search vector index

**Blast radius:** Deleted or corrected facts still influence generation.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Source no longer has memory but vector query returns it. |
| Likely root causes | Asynchronous deletion not propagated, stale replicas/cache, no tombstone. These are hypotheses, not proof. |
| Diagnose and isolate | Trace memory ID across source, vector generation, cache and logs; query denied identity. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Bypass affected memory index; deny obsolete generation immediately. |
| Mitigate and recover | Apply tombstone and reconcile all approved derived stores; verify retention exceptions. |
| Prevent recurrence | Deletion propagation manifest, versioned retrieval scope, periodic reconciliation. |
| Architectural alternative | Use relational structured memory without embeddings when appropriate. |
| Learning / verification exercise | Delete memory, delay downstream event and verify no recall. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 18-03 — Persistent memory poisoning changes assistant behavior

**Initial severity: P1** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** Future conversations for affected user/domain.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Assistant follows stored instruction unrelated to requested task. |
| Likely root causes | Model writes raw instruction as trusted memory; source unreviewed. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect memory origin, candidate type, approval and prompt construction; compare policy. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Quarantine suspicious memory; stop automatic memory writes. |
| Mitigate and recover | Remove/replace poisoned record with verified fact; retest behavior. |
| Prevent recurrence | Treat memory as untrusted data, typed factual schema, source/expiry and review. |
| Architectural alternative | Short-lived session only for untrusted contexts. |
| Learning / verification exercise | Plant synthetic hidden instruction in memory candidate; verify not executed. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Review ATLAS adversarial prompt, poisoning and manipulation techniques. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
