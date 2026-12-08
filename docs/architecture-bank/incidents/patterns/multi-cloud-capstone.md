# Multi-cloud capstone — six incident scenarios

[Incident library](../README.md) · [Architecture capstone](../../capstone/README.md) · [Topology](../../capstone/topology.svg)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Multi-cloud incident map](multi-cloud-capstone.svg)

## MC-01 — Shared control-plane gateway outage

**Initial severity: P1** · **Fault location:** Shared control-plane gateway  
**Blast radius:** Multiple cloud cells if all ingress depends on single gateway.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Health check failures across regions, local data plane otherwise healthy. |
| Likely root causes | Central gateway or policy service depends on one region, bad route deployment. These are hypotheses, not proof. |
| Diagnose and isolate | Compare per-cloud local health vs shared ingress, DNS/TLS and policy service traces; identify writer/route revision. Use the [runtime-ingress diagnosis recipe](../CLOUD-DIAGNOSTICS.md#runtime-ingress) for authorized read-only checks. |
| Immediate containment | Activate tested approved standby gateway or local ingress; do not bypass auth, policy or quotas. |
| Mitigate and recover | Verify signed policy, identity, end-to-end route and tenant isolation on standby; ramp traffic. |
| Prevent recurrence | Independent regional cells, multi-region control-plane redundancy, tested ingress failover. |
| Architectural alternative | Independent cell gateways and asynchronous central metadata. |
| Learning / verification exercise | Disconnect central ingress while local cell healthy; verify approved access or fail-closed behavior. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## MC-02 — Federation token scope allows cross-cloud confused deputy

**Initial severity: P0** · **Fault location:** Federated identity and authorization  
**Blast radius:** Cloud A/B/C workload and restricted data boundary.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Unexpected workload assumes role or requests unapproved data domain. |
| Likely root causes | Overbroad federation trust/audience/subject binding or long-lived credentials. These are hypotheses, not proof. |
| Diagnose and isolate | Trace issuer, subject, audience, token lifetime, role grants and downstream cloud audit IDs; avoid token disclosure. Use the [identity-network diagnosis recipe](../CLOUD-DIAGNOSTICS.md#identity-network) for authorized read-only checks. |
| Immediate containment | Disable affected trust/role binding and revoke exposed credentials, isolate cross-cloud route. |
| Mitigate and recover | Re-establish least-privilege federation and validate domain-by-domain negative tests. |
| Prevent recurrence | Short-lived tokens, explicit trust conditions, local authorization and periodic access review. |
| Architectural alternative | Separate local identity with narrowly scoped service-to-service exchange. |
| Learning / verification exercise | Use forged audience or unapproved workload account; require deny at all clouds. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## MC-03 — Cross-cloud network link fails or latency spikes

**Initial severity: P1** · **Fault location:** Cross-cloud connectivity  
**Blast radius:** Federated retrieval/evidence aggregation; independent local cells should survive.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Cross-cloud timeout while local endpoint healthy, partial coverage. |
| Likely root causes | Private peering/VPN/DNS route outage, congestion or misconfigured security rules. These are hypotheses, not proof. |
| Diagnose and isolate | Compare local vs cross-cloud traces, DNS resolution and network flow alerts, route state and endpoint health. Use the [identity-network diagnosis recipe](../CLOUD-DIAGNOSTICS.md#identity-network) for authorized read-only checks. |
| Immediate containment | Open domain breaker and stop waiting beyond deadline; do not route via forbidden public paths. |
| Mitigate and recover | Repair approved connectivity, validate private path and partial-results semantics before restore. |
| Prevent recurrence | Independent cell isolation, path monitoring, regional cutover tests and coverage metadata. |
| Architectural alternative | Keep sensitive requests local, asynchronously aggregate approved metadata. |
| Learning / verification exercise | Disconnect approved link and confirm local service still meets SLO. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## MC-04 — Model failover crosses data residency boundary

**Initial severity: P0** · **Fault location:** Model routing / region policy  
**Blast radius:** Sensitive prompts/context sent to disallowed model provider or country.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Fallback deployment region/provider differs from use-case contract. |
| Likely root causes | Fallback configured by health only, missing data-class/region compatibility gate. These are hypotheses, not proof. |
| Diagnose and isolate | Trace model route decision, active policy and region, approved endpoint/capability, transmitted data metadata. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Disable prohibited route/fallback; block affected class; notify privacy/security/legal owner. |
| Mitigate and recover | Assess actual transfer; restore constrained compatible routes and test deny paths. |
| Prevent recurrence | Residency-aware model capability registry, conformance eval, policy check on every fallback. |
| Architectural alternative | Approved local model/queue or safe abstention. |
| Learning / verification exercise | Simulate regional endpoint loss with local-only policy; assert no cross-border invocation. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## MC-05 — Federated knowledge answers inconsistent across clouds

**Initial severity: P1** · **Fault location:** Federated domain retrieval and merge  
**Blast radius:** Reports using facts from multiple domains and versions.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Contradictory facts, stale index generation or duplicate entities. |
| Likely root causes | Independent domains updated asynchronously, unconstrained merge or missing valid time/provenance. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect per-domain versions, citations, timestamps, ACL decision and merge trace. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Return separately labeled domain evidence or abstain if consistency required. |
| Mitigate and recover | Reconcile authorized fact versions with domain owners; re-run consistent snapshot if supported. |
| Prevent recurrence | Versioned evidence contract, valid-time/source metadata and explicit partial/consistency rules. |
| Architectural alternative | Query authoritative domain directly for decisions requiring strong consistency. |
| Learning / verification exercise | Change one domain fact mid-query; verify version conflict reported rather than hidden. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## MC-06 — Central assurance ingestion stops accepting local evidence

**Initial severity: P1** · **Fault location:** Assurance / evidence plane  
**Blast radius:** Central completeness, audit and high-risk decision review; local runtime may remain healthy.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Local run counts exceed received evidence; lag/export errors. |
| Likely root causes | Collector schema mismatch, permissions, cross-cloud link outage or retention. These are hypotheses, not proof. |
| Diagnose and isolate | Compare local run/evidence IDs, export watermark, failed schema and central receipt; verify local integrity. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Keep minimal approved evidence locally; stop evidence-required actions when buffer is insufficient. |
| Mitigate and recover | Restore approved export with idempotent IDs; reconcile counts, timestamps and gap manifest. |
| Prevent recurrence | Versioned evidence contract, bounded local durable buffer, completeness alarm and retention controls. |
| Architectural alternative | Keep assurance data local, centralize approved summaries only. |
| Learning / verification exercise | Block central collector; prove bounded buffering and fail-closed high-risk action. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Recovery coordination

Determine a single incident commander, local cloud incident leads, a security/privacy owner, and authoritative data owners. Cross-cloud failover must preserve residency, data permissions, model compatibility, quota and write fencing. Local cells should be independent; central assurance can collect approved metadata only. Never bypass authentication or export raw data solely to restore availability.
