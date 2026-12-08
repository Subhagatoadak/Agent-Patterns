# 08 · Exact response cache — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/08-exact-response-cache/README.md) · [GCP blueprint](../../patterns/08-exact-response-cache/gcp.md) · [AWS blueprint](../../patterns/08-exact-response-cache/aws.md) · [Azure blueprint](../../patterns/08-exact-response-cache/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Exact response cache incident location and blast radius](08-exact-response-cache.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 08-01 — Exact cache returns another tenant's answer

**Initial severity: P0** · **Fault location:** Exact cache  
**Cloud-specific component options:** GCP: Memorystore (Redis / Valkey) · AWS: ElastiCache (Valkey / Redis OSS) · Azure: Azure Managed Redis

**Blast radius:** Potential exposure across cache namespace.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Identical prompt returns different tenant data; ACL canary fails. |
| Likely root causes | Cache key excludes tenant/principal/entitlement or context version. These are hypotheses, not proof. |
| Diagnose and isolate | Examine hashed key components, authorization decision, retrieval provenance and served result IDs; avoid raw disclosure. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Disable cache and isolate namespace; preserve redacted evidence; involve security/privacy owner. |
| Mitigate and recover | Invalidate affected keys, assess exposure, reauthorize every hit and verify isolation before restoring. |
| Prevent recurrence | Canonical key includes tenant, entitlement, policy, context, model and prompt versions; negative tests. |
| Architectural alternative | Bypass cache for personalized sensitive output. |
| Learning / verification exercise | Warm tenant A cache then query as B; prove no cross-tenant hit. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 08-02 — Cache stampede after popular key expiry

**Initial severity: P1** · **Fault location:** Exact cache  
**Cloud-specific component options:** GCP: Memorystore (Redis / Valkey) · AWS: ElastiCache (Valkey / Redis OSS) · Azure: Azure Managed Redis

**Blast radius:** Model gateway and shared quota pool; slow unrelated requests.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Hit rate drops, concurrent misses on same key, 429 spike. |
| Likely root causes | Aligned TTL, hot key expiry or cold cache deploy with no single-flight. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect cache hit/miss by key hash, eviction count, concurrent in-flight requests and model quotas. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Limit misses per key; queue or serve previously validated stale data only when policy allows. |
| Mitigate and recover | Recover cache gradually; prewarm approved nonpersonalized keys and restore traffic. |
| Prevent recurrence | TTL jitter, single-flight locks with timeout, backpressure and cache budgets. |
| Architectural alternative | Precomputed static FAQs or managed rate limit. |
| Learning / verification exercise | Expire hot keys simultaneously in staging; ensure one bounded refresh. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 08-03 — Stale exact answer survives data or policy change

**Initial severity: P1** · **Fault location:** Exact cache  
**Cloud-specific component options:** GCP: Memorystore (Redis / Valkey) · AWS: ElastiCache (Valkey / Redis OSS) · Azure: Azure Managed Redis

**Blast radius:** Affected questions and users authorized only for new data version.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Cache hit points to older corpus/prompt/policy, outdated factual answer. |
| Likely root causes | TTL-only invalidation or lost version event. These are hypotheses, not proof. |
| Diagnose and isolate | Compare cache entry metadata and source/current policy generation; inspect invalidation lag. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Bypass affected version, invalidate namespace; do not use stale if access changed. |
| Mitigate and recover | Recompute against latest approved data and verify version metadata. |
| Prevent recurrence | Versioned keys, explicit invalidation, freshness policy and negative tests. |
| Architectural alternative | Cache retrieval document IDs rather than synthesized answer. |
| Learning / verification exercise | Change source version and ACL while cache warm; confirm miss or denial. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
