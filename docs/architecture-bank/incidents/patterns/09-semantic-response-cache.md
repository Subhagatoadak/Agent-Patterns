# 09 · Semantic response cache — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/09-semantic-response-cache/README.md) · [GCP blueprint](../../patterns/09-semantic-response-cache/gcp.md) · [AWS blueprint](../../patterns/09-semantic-response-cache/aws.md) · [Azure blueprint](../../patterns/09-semantic-response-cache/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Semantic response cache incident location and blast radius](09-semantic-response-cache.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 09-01 — False semantic cache hit for near-but-different query

**Initial severity: P1** · **Fault location:** Semantic response cache  
**Cloud-specific component options:** GCP: Memorystore + application ANN store · AWS: ElastiCache vector search (supported configuration) · Azure: Azure Managed Redis vector search / AI Search

**Blast radius:** Incorrect responses to semantically similar questions.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | High hit rate but precision drops; numbers/date/product variant mismatch. |
| Likely root causes | Threshold too permissive, embedding drift or no deterministic eligibility filter. These are hypotheses, not proof. |
| Diagnose and isolate | Evaluate hit pairs on gold negatives; compare exact constraints, model and corpus versions. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Disable semantic hits in affected domain, fall back exact cache or fresh generation. |
| Mitigate and recover | Recalibrate threshold per domain; invalidate incompatible cached vectors. |
| Prevent recurrence | Use similarity plus hard filters for product/time/entitlement; measure false hits. |
| Architectural alternative | Exact cache only for transactional or high-risk requests. |
| Learning / verification exercise | Use near-neighbor contrast pairs (different invoice/year); verify correct miss. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 09-02 — Semantic retrieval bypasses entitlement filters

**Initial severity: P0** · **Fault location:** Semantic response cache  
**Cloud-specific component options:** GCP: Memorystore + application ANN store · AWS: ElastiCache vector search (supported configuration) · Azure: Azure Managed Redis vector search / AI Search

**Blast radius:** Potential other-tenant data exposure.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Unauthorized semantically similar answer appears in cache hit. |
| Likely root causes | ANN search across shared namespace before auth filter or candidate fallback bypass. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect query filters, ANN partitions, chosen candidate provenance and current rights. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Disable semantic cache, contain affected tenant namespaces, escalate exposure assessment. |
| Mitigate and recover | Reindex/partition with ACL-safe filtering; verify all negative access tests. |
| Prevent recurrence | Enforce role/tenant filter at query and response gate; version scope, no untrusted client tenant header. |
| Architectural alternative | Tenant-specific exact caches or no response caching. |
| Learning / verification exercise | Generate near-identical prompts across distinct tenant permissions; accept zero cross-tenant matches. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 09-03 — Embedding model rotation corrupts semantic cache

**Initial severity: P2** · **Fault location:** Embedding model  
**Cloud-specific component options:** GCP: Google Cloud embedding endpoint · AWS: Bedrock embedding model · Azure: Azure OpenAI embeddings

**Blast radius:** All hits within mixed-version cache index.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Similarity scores distribution shifts, dimension mismatch or sudden misses. |
| Likely root causes | Mixed embedding versions or incompatible preprocessing. These are hypotheses, not proof. |
| Diagnose and isolate | Compare vector dimension/model/version and score distribution; check ingestion generation. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Bypass affected index and stop mixed writes. |
| Mitigate and recover | Create new namespace, re-embed approved entries or expire cache; switch atomically. |
| Prevent recurrence | Versioned vectors/preprocessing and migration gates with recall/precision tests. |
| Architectural alternative | Exact cache during embedding migration. |
| Learning / verification exercise | Mix embedding versions in test and assert incompatible index reads rejected. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
