# Incident lifecycle, escalation and postmortem

[Incident catalog](README.md) · [Cloud diagnostics](CLOUD-DIAGNOSTICS.md) · [Governance crosswalk](../governance/FRAMEWORK-CROSSWALK.md)

This operating model is an educational adaptation aligned with the current NIST SP 800-61r3 and CSF 2.0 incident-response approach; it is not a reproduction of the standard and not a legal determination.

## 1. Classify the incident and assign ownership

| Initial class | Example | Response |
|---|---|---|
| P0 critical | Suspected cross-tenant access, uncontrolled privileged action, data integrity/safety or credential compromise | Immediately assign incident commander and security/data owners; contain affected scope, preserve evidence and assess obligations |
| P1 major | Sustained model/queue/gateway failure, severe evidence or business-result integrity degradation | Page service owner and SRE; bound retries, protect capacity, communicate degraded status |
| P2 localized | One file, worker, optional branch or recoverable low-impact job fails | Triage by owner; quarantine specific object/job; monitor escalation indicators |

These are example classes, not guaranteed severity criteria. Escalate based on affected users, duration, sensitivity, external effects, irreversibility and regulatory/contractual impact.

## 2. Response lifecycle

### Prepare (before an incident)
- Inventory intended use, data sources, model routes, cloud/tenant boundaries, SLOs and runbooks.
- Define alert thresholds from representative measurements. Establish on-call, contact tree, kill switches, read-only diagnostic access and change rollback.
- Validate backups, RTO/RPO, incident simulation, gold quality/security tests, audit evidence and data-retention policy.

### Detect and triage
- Create incident ID, start UTC timeline, identify affected service, tenant, region, intent, first and last known-good version.
- Determine whether dependency failure, capacity, data consistency, model quality, security or privacy issue; classify based on evidence.
- Collect minimal required telemetry: correlation/request ID, status/error class, dependency trace, queue age, token/attempt count, relevant versions, evidence location.
- Preserve authorized logs and hashes; do not routinely store full conversation, credentials or unsafe personal data.

### Contain and mitigate
- Prefer smallest blast radius: affected tenant/cell, route, model version, queue, index generation, tool or feature.
- Stop propagation via circuit breaker, budget/queue admission, disabling an unsafe tool/cache/index/route, fencing writer, quarantining source, or revoking compromised identity.
- Availability does not justify fail-open authorization or bypassing region restrictions.
- A retry is safe only if request semantics, deadline, retry budget and side-effect state establish safety. A timeout alone is not proof of failure. For ambiguous writes, stop and reconcile.

### Recover and verify
- Restore known-compatible version or approved alternative, with identity, data, model and tool policies intact.
- Run synthetic success, negative entitlement, schema, groundedness, idempotency and relevant incident-specific tests.
- Validate committed job counts, data/replication consistency and evidence completeness. Report missing evidence honestly.
- Gradually restore traffic and monitor error budget and regression; assign residual risk and review.

### Improve
- Postmortem: establish causal chain, distinguish proximate fault from systemic design gap, evaluate affected scope and detection latency.
- Address architecture alternatives with ADR/gap register; assign measurable prevention tests, owner/date and rollback.
- Update alert, threat model, risk register and learning cases; include findings in change governance.

## 3. Decision tree for retry vs failover vs containment

1. Security/privacy or unauthorized side-effect suspected? **Contain and investigate**; do not use normal retries/failover to conceal impact.
2. External write timed out or outcome uncertain? **Reconcile** against authoritative system and idempotency key. Retry only if outcome is known safe and authorized.
3. Dependency transient error, read-only or idempotent operation, remaining deadline and global budget? **Bounded retry with jitter**; honor provider guidance.
4. Sustained dependency failure? **Circuit breaker**. If alternate is authorized, compatible and capacity-tested, use controlled fallback; otherwise safe degrade/queue/abstain.
5. Data/index/cached entitlement stale? **Fail closed** on affected stale scope; fix propagation and verify negative access tests before restoring.
6. Regional fault? **Approved failover** after writer fencing, data integrity, model capability and region/privacy verification.

## 4. Example timeline (exercise, not contractual response timing)

| Time elapsed | Action |
|---|---|
| T+0 | Alert triggers; correlate with actual service metrics and open incident record |
| T+5m | Initial severity, affected service/tenant and incident commander identified; contain obvious risk |
| T+15m | Validate hypotheses and communicate impact; select approved mitigation or safe degradation |
| T+30m onward | Reconcile authoritative state and verify recovery, adjust timing to severity and architecture |
| After stability | Record postmortem, corrective action and observable prevention test |

Do not use these illustrative timestamps as legal notification deadlines. GDPR/AI Act/other reporting obligations depend on applicability, legal roles, actual incident and current rules; involve counsel/privacy and follow approved timelines.

## 5. Incident record and postmortem template

- Incident ID / severity / status:
- UTC opened, detected, contained, recovered:
- Incident commander / service, security, data, privacy owners:
- Architecture pattern / fault location / dependency chain:
- User/tenant/region/business impact and blast radius:
- Symptoms and timeline:
- Root cause with evidence; rejected hypotheses:
- Containment and mitigations attempted; resulting side effects:
- Data / security / privacy / legal assessment (where applicable):
- Retry/failover decision and justification:
- Recovery gate and validation evidence:
- Costs, SLO/error budget and RTO/RPO impact where measured:
- Structural architecture gaps:
- Competing design alternatives, ADR decisions and residual risk:
- Owners, due dates and specific regression/fault-injection tests:
- Audit evidence location and approved retention:
- Review and sign-off:

Framework alignment: NIST AI RMF Govern/Map/Measure/Manage, NIST CSF 2.0 and SP 800-61r3, TOGAF implementation/change governance, OWASP risk controls, MITRE ATLAS threat-informed tests where actual or simulated adversarial behavior applies, ISO risk/security/AI management systems and applicable legal/privacy controls. Check the original framework texts; mapping is not certification.
