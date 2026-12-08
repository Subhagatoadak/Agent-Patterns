# 24 · Enterprise model gateway with routing and circuit breaking — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/README.md) · [GCP blueprint](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/gcp.md) · [AWS blueprint](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/aws.md) · [Azure blueprint](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Enterprise model gateway with routing and circuit breaking incident location and blast radius](24-enterprise-model-gateway-with-routing-and-circuit-breaking.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 24-01 — Primary model latency/5xx cascades through gateway

**Initial severity: P1** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** All traffic to primary deployment plus shared fallback if retries amplify.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | High timeout/5xx, p99 rises, breaker failures or fallback storm. |
| Likely root causes | Provider/dependency degradation, long context or overloaded pool. These are hypotheses, not proof. |
| Diagnose and isolate | Group by deployment/region, timeout and token size; inspect breaker state and Retry-After. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Open circuit, skip futile retries, shed load; fallback only compatible authorized routes. |
| Mitigate and recover | Half-open probes and gradual ramp; validate schema/quality, cost and data residency. |
| Prevent recurrence | Per-provider breaker, bulkhead, deadlines, rate limits and fallback conformance tests. |
| Architectural alternative | Async queue or separate reserved-capacity pool. |
| Learning / verification exercise | Inject 50% 5xx then sustained timeout; verify bounded failover. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 24-02 — Failover routes sensitive request to unapproved provider/region

**Initial severity: P0** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** Affected requests with restricted data; governance breach.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Fallback endpoint or residency differs from active contract. |
| Likely root causes | Availability prioritized over allowlist, default fallback bypasses policy. These are hypotheses, not proof. |
| Diagnose and isolate | Compare selected provider, region, capability and data classification with active route policy. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable fallback immediately, block affected route; assess transmitted data. |
| Mitigate and recover | Restore allowed routing table and strict policy checks, validate deny tests. |
| Prevent recurrence | Capability/residency registry, policy every route including fallback, fail closed. |
| Architectural alternative | Local-only model endpoints or approved same-region alternate. |
| Learning / verification exercise | Simulate model outage for local-only request; verify no prohibited fallback. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 24-03 — Cost and token accounting diverges after retry or streaming cancel

**Initial severity: P1** · **Fault location:** Transactional ledger  
**Cloud-specific component options:** GCP: Cloud SQL PostgreSQL / AlloyDB · AWS: RDS PostgreSQL / Aurora PostgreSQL · Azure: Azure Database for PostgreSQL

**Blast radius:** Budget owners, tenant quotas and financial planning.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Provider bills exceed internal counters; canceled streams missing usage. |
| Likely root causes | Nontransactional usage events, missing final metadata or duplicate call accounting. These are hypotheses, not proof. |
| Diagnose and isolate | Compare per-provider request ID and actual usage, attempts, stream final event and ledger. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Restrict spend on affected routes; never claim exact per-request cost if unknown. |
| Mitigate and recover | Reconcile provider billing/usage aggregates, record adjustments and fix accounting event. |
| Prevent recurrence | Unique invocation IDs, separate estimated vs final usage and reconciliation. |
| Architectural alternative | Provider billing export as authoritative monthly source. |
| Learning / verification exercise | Cancel stream and retry after timeout; verify distinct invocations and reconciled totals. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
