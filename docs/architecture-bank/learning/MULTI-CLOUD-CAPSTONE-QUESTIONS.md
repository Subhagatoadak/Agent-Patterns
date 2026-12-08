# Advanced multi-cloud capstone — failure and design defense

[Course index](README.md) · [Integrated architecture capstone](../capstone/README.md) · [Detailed incident runbook](../incidents/patterns/multi-cloud-capstone.md)

Use the six scenarios to defend cell-based isolation, identity federation, private network, model policy, data consistency and assurance. Do not use multi-cloud merely to add complexity: compare against single-cloud multi-region and owned model alternatives on real requirements, cost, operational overhead and failure domains.

### MC-01 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences shared control-plane gateway outage. Symptoms: Health check failures across regions, local data plane otherwise healthy. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Central gateway or policy service depends on one region, bad route deployment.

- **Impact / blast radius:** Multiple cloud cells if all ingress depends on single gateway.
- **Diagnose safely:** Compare per-cloud local health vs shared ingress, DNS/TLS and policy service traces; identify writer/route revision.
- **Contain / immediate mitigation:** Activate tested approved standby gateway or local ingress; do not bypass auth, policy or quotas.
- **Recovery and fallback:** Verify signed policy, identity, end-to-end route and tenant isolation on standby; ramp traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Independent regional cells, multi-region control-plane redundancy, tested ingress failover.
- **Architectural alternative:** Independent cell gateways and asynchronous central metadata.
- **Verification challenge:** Disconnect central ingress while local cell healthy; verify approved access or fail-closed behavior.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### MC-02 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences federation token scope allows cross-cloud confused deputy. Symptoms: Unexpected workload assumes role or requests unapproved data domain. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Overbroad federation trust/audience/subject binding or long-lived credentials.

- **Impact / blast radius:** Cloud A/B/C workload and restricted data boundary.
- **Diagnose safely:** Trace issuer, subject, audience, token lifetime, role grants and downstream cloud audit IDs; avoid token disclosure.
- **Contain / immediate mitigation:** Disable affected trust/role binding and revoke exposed credentials, isolate cross-cloud route.
- **Recovery and fallback:** Re-establish least-privilege federation and validate domain-by-domain negative tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Short-lived tokens, explicit trust conditions, local authorization and periodic access review.
- **Architectural alternative:** Separate local identity with narrowly scoped service-to-service exchange.
- **Verification challenge:** Use forged audience or unapproved workload account; require deny at all clouds.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### MC-03 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences cross-cloud network link fails or latency spikes. Symptoms: Cross-cloud timeout while local endpoint healthy, partial coverage. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Private peering/VPN/DNS route outage, congestion or misconfigured security rules.

- **Impact / blast radius:** Federated retrieval/evidence aggregation; independent local cells should survive.
- **Diagnose safely:** Compare local vs cross-cloud traces, DNS resolution and network flow alerts, route state and endpoint health.
- **Contain / immediate mitigation:** Open domain breaker and stop waiting beyond deadline; do not route via forbidden public paths.
- **Recovery and fallback:** Repair approved connectivity, validate private path and partial-results semantics before restore. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Independent cell isolation, path monitoring, regional cutover tests and coverage metadata.
- **Architectural alternative:** Keep sensitive requests local, asynchronously aggregate approved metadata.
- **Verification challenge:** Disconnect approved link and confirm local service still meets SLO.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### MC-04 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences model failover crosses data residency boundary. Symptoms: Fallback deployment region/provider differs from use-case contract. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Fallback configured by health only, missing data-class/region compatibility gate.

- **Impact / blast radius:** Sensitive prompts/context sent to disallowed model provider or country.
- **Diagnose safely:** Trace model route decision, active policy and region, approved endpoint/capability, transmitted data metadata.
- **Contain / immediate mitigation:** Disable prohibited route/fallback; block affected class; notify privacy/security/legal owner.
- **Recovery and fallback:** Assess actual transfer; restore constrained compatible routes and test deny paths. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Residency-aware model capability registry, conformance eval, policy check on every fallback.
- **Architectural alternative:** Approved local model/queue or safe abstention.
- **Verification challenge:** Simulate regional endpoint loss with local-only policy; assert no cross-border invocation.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### MC-05 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences federated knowledge answers inconsistent across clouds. Symptoms: Contradictory facts, stale index generation or duplicate entities. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Independent domains updated asynchronously, unconstrained merge or missing valid time/provenance.

- **Impact / blast radius:** Reports using facts from multiple domains and versions.
- **Diagnose safely:** Inspect per-domain versions, citations, timestamps, ACL decision and merge trace.
- **Contain / immediate mitigation:** Return separately labeled domain evidence or abstain if consistency required.
- **Recovery and fallback:** Reconcile authorized fact versions with domain owners; re-run consistent snapshot if supported. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned evidence contract, valid-time/source metadata and explicit partial/consistency rules.
- **Architectural alternative:** Query authoritative domain directly for decisions requiring strong consistency.
- **Verification challenge:** Change one domain fact mid-query; verify version conflict reported rather than hidden.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### MC-06 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences central assurance ingestion stops accepting local evidence. Symptoms: Local run counts exceed received evidence; lag/export errors. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Collector schema mismatch, permissions, cross-cloud link outage or retention.

- **Impact / blast radius:** Central completeness, audit and high-risk decision review; local runtime may remain healthy.
- **Diagnose safely:** Compare local run/evidence IDs, export watermark, failed schema and central receipt; verify local integrity.
- **Contain / immediate mitigation:** Keep minimal approved evidence locally; stop evidence-required actions when buffer is insufficient.
- **Recovery and fallback:** Restore approved export with idempotent IDs; reconcile counts, timestamps and gap manifest. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned evidence contract, bounded local durable buffer, completeness alarm and retention controls.
- **Architectural alternative:** Keep assurance data local, centralize approved summaries only.
- **Verification challenge:** Block central collector; prove bounded buffering and fail-closed high-risk action.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## Deliverable

Prepare a 30-minute whiteboard defense: topology, data-flow and sequence, workload/TPM/connection sizing, 10× burst and regional failure, RTO/RPO, tenant isolation, policy and evidence, SOC/incident procedures, gaps, migration and alternatives. Evaluate using [rubric](ASSESSMENT.md).
