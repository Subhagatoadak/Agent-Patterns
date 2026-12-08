# 25 · Multi-tenant AI SaaS with isolation — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/25-multi-tenant-ai-saas-with-isolation/README.md) · [GCP blueprint](../../patterns/25-multi-tenant-ai-saas-with-isolation/gcp.md) · [AWS blueprint](../../patterns/25-multi-tenant-ai-saas-with-isolation/aws.md) · [Azure blueprint](../../patterns/25-multi-tenant-ai-saas-with-isolation/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Multi-tenant AI SaaS with isolation incident location and blast radius](25-multi-tenant-ai-saas-with-isolation.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 25-01 — Tenant isolation breaks in shared control plane

**Initial severity: P0** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** Potentially multiple tenants and downstream stores.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Client-supplied tenant override, authorization canary returns other-tenant object. |
| Likely root causes | Tenant derived from request header rather than trusted claim, missing policy at downstream service. These are hypotheses, not proof. |
| Diagnose and isolate | Trace authenticated issuer/audience and tenant claim, authorization decisions, query namespace and cache key. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Deny affected route; isolate tenant boundaries, revoke broad access and escalate privacy/security. |
| Mitigate and recover | Assess actual access, repair identity propagation, verify all negative tests and rotate credentials where exposed. |
| Prevent recurrence | Signed tenant context and local policy enforcement, resource-level policies, isolated data plane for high-risk tenants. |
| Architectural alternative | Single-tenant cells or bridge isolation model. |
| Learning / verification exercise | Try forged tenant header and cross-tenant object ID at every boundary; prove denial. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 25-02 — Noisy-neighbor tenant starves shared AI capacity

**Initial severity: P1** · **Fault location:** Durable workflow  
**Cloud-specific component options:** GCP: Workflows · AWS: Step Functions Standard · Azure: Durable Functions

**Blast radius:** Other tenants in shared quota or worker pool.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | One tenant consumes disproportionate tokens/queue, p95 rises for others. |
| Likely root causes | Shared FIFO and model quota; absent tenant budgets and fair admission. These are hypotheses, not proof. |
| Diagnose and isolate | Break down tokens, requests, queue age, concurrency, cache usage per tenant and pool. Use the [workflow diagnosis recipe](../CLOUD-DIAGNOSTICS.md#workflow) for authorized read-only checks. |
| Immediate containment | Throttle offending tenant under policy, reserve critical capacity and stop admission if needed. |
| Mitigate and recover | Restore fairness, process queued work within SLA, reconcile chargeback. |
| Prevent recurrence | Per-tenant quotas, weighted fair queues, bulkheads and token-cost limits. |
| Architectural alternative | Dedicated capacity or silo for high-throughput tenants. |
| Learning / verification exercise | Flood one synthetic tenant; measure unaffected tenant SLO. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 25-03 — Cache and retrieval namespaces disagree with tenant ownership

**Initial severity: P0** · **Fault location:** Exact cache  
**Cloud-specific component options:** GCP: Memorystore (Redis / Valkey) · AWS: ElastiCache (Valkey / Redis OSS) · Azure: Azure Managed Redis

**Blast radius:** Cached results may leak data despite secure primary storage.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | DB deny but cache hit or vector index retrieves old tenant content. |
| Likely root causes | Inconsistent cache/index namespace or ACL version after entitlement change. These are hypotheses, not proof. |
| Diagnose and isolate | Compare source-of-truth tenant policy, cache/index key, authorization timestamp and result lineage. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Disable derived read paths for affected namespace; preserve evidence. |
| Mitigate and recover | Invalidate scoped caches, rebuild/verify derived indices and access checks before restoring. |
| Prevent recurrence | Shared identity/ACL contract across stores, versioned keys and deletion/revocation tests. |
| Architectural alternative | Tenant-specific physical cache/index or no response cache. |
| Learning / verification exercise | Revoke user entitlement with cache warm and index lagged; prove no access. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
