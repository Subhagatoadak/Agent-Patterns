# 16 · Federated retrieval and knowledge forest — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/16-federated-retrieval-and-knowledge-forest/README.md) · [GCP blueprint](../../patterns/16-federated-retrieval-and-knowledge-forest/gcp.md) · [AWS blueprint](../../patterns/16-federated-retrieval-and-knowledge-forest/aws.md) · [Azure blueprint](../../patterns/16-federated-retrieval-and-knowledge-forest/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Federated retrieval and knowledge forest incident location and blast radius](16-federated-retrieval-and-knowledge-forest.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 16-01 — One knowledge domain unavailable during federated query

**Initial severity: P1** · **Fault location:** Tenant-aware retrieval fan-out  
**Cloud-specific component options:** GCP: Cloud Run federated query workers · AWS: ECS federated query workers · Azure: Container Apps federated query workers

**Blast radius:** Cross-domain query incomplete; other domains remain healthy.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Timeout isolated to one endpoint; coverage below expected domain set. |
| Likely root causes | Network outage, local quota or identity issue. These are hypotheses, not proof. |
| Diagnose and isolate | Check per-domain trace, auth/health, latency and coverage metadata; distinguish denied from unavailable. Use the [identity-network diagnosis recipe](../CLOUD-DIAGNOSTICS.md#identity-network) for authorized read-only checks. |
| Immediate containment | Stop waiting at domain deadline; do not query unauthorized replacement. |
| Mitigate and recover | Return labeled partial answer if acceptable; retry missing domain only under active authorization. |
| Prevent recurrence | Domain circuit breaker, deadline budget, coverage contract, independent cells. |
| Architectural alternative | Central index only if sovereignty/ACL permit. |
| Learning / verification exercise | Disconnect one domain; prove separate cells healthy and missing domain disclosed. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 16-02 — Federated query leaks unauthorized domain or raw data

**Initial severity: P0** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** One or multiple autonomous domains; residency/privacy breach.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Unauthorized domain accessed or raw text transmitted outside approved scope. |
| Likely root causes | Transitive trust, delegation token broad, mistaken allowlist or route fallback. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect signed principal, domain allowlist, data transfer metadata and gateway evidence. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable federation route, revoke broad token and isolate egress; escalate incident. |
| Mitigate and recover | Confirm exposure scope, restore narrowly scoped delegation and local authorization. |
| Prevent recurrence | Local reauthorization, purpose/region policy, minimal evidence transfer and allowlisted domains. |
| Architectural alternative | Keep all retrieval local; authorized aggregation of non-sensitive metadata only. |
| Learning / verification exercise | Send forged domain ID and unauthorized cross-region route; prove blocked. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 16-03 — Federated ranks incomparable and wrong domain dominates

**Initial severity: P1** · **Fault location:** Merge / deterministic reducer  
**Cloud-specific component options:** GCP: Cloud Run reducer · AWS: ECS/Lambda reducer · Azure: Container Apps / Functions reducer

**Blast radius:** Answer quality across federated sources.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Dominant domain despite lower relevance; contradictory coverage or duplicate facts. |
| Likely root causes | Different scoring scales, ingestion recency or merge without source reliability. These are hypotheses, not proof. |
| Diagnose and isolate | Compare per-domain candidates, rank distributions, source version and duplicate entity IDs. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Use verified per-domain results with transparent coverage; disable global ranking until calibrated. |
| Mitigate and recover | Calibrate fusion and provenance-aware dedup; validate multilingual/domain queries. |
| Prevent recurrence | RRF/normalized ranks with domain-specific constraints; preserve provenance. |
| Architectural alternative | Separate domain summaries and explicit user selection. |
| Learning / verification exercise | Provide identical facts and conflicting versions across domains; verify dedup and source disclosure. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
