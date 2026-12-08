# 26 · Private network and zero-trust AI landing zone — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/README.md) · [GCP blueprint](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/gcp.md) · [AWS blueprint](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/aws.md) · [Azure blueprint](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Private network and zero-trust AI landing zone incident location and blast radius](26-private-network-and-zero-trust-ai-landing-zone.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 26-01 — Private DNS or endpoint misconfiguration makes model unreachable

**Initial severity: P1** · **Fault location:** Private connectivity  
**Cloud-specific component options:** GCP: VPC, PSC, private service access as supported · AWS: VPC endpoints / PrivateLink as supported · Azure: VNet integration, Private Link and private DNS

**Blast radius:** Applications bound to private connectivity or region.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Connection timeout, DNS resolves public IP or NXDOMAIN; auth otherwise fine. |
| Likely root causes | Private endpoint/DNS zone missing or linked wrong VPC/VNet, routing error. These are hypotheses, not proof. |
| Diagnose and isolate | From approved workload check DNS resolution, endpoint health, routes, firewall and TLS hostname; do not send secrets. Use the [identity-network diagnosis recipe](../CLOUD-DIAGNOSTICS.md#identity-network) for authorized read-only checks. |
| Immediate containment | Stop requests to unreachable endpoint, fail closed if public route forbidden. |
| Mitigate and recover | Repair private DNS/route and verify through trusted workload; restore gradual traffic. |
| Prevent recurrence | IaC private endpoint/DNS tests, connectivity canary and explicit egress deny. |
| Architectural alternative | Approved private proxy or local model where supported. |
| Learning / verification exercise | Break DNS or deny route; ensure no prohibited public fallback. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 26-02 — Credential or encryption-key access misconfigured or exposed

**Initial severity: P0** · **Fault location:** Keys / secret boundary  
**Cloud-specific component options:** GCP: Cloud KMS + Secret Manager · AWS: KMS + Secrets Manager · Azure: Key Vault / managed HSM

**Blast radius:** Protected service identities, data and possibly multiple environments.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | AccessDenied, secret use by unexpected principal or expired key. |
| Likely root causes | Overbroad IAM, secret in logs/prompt, rotation without identity policy updates. These are hypotheses, not proof. |
| Diagnose and isolate | Audit identity, role binding, key version and last access metadata; avoid copying secrets. Use the [identity-network diagnosis recipe](../CLOUD-DIAGNOSTICS.md#identity-network) for authorized read-only checks. |
| Immediate containment | Revoke/rotate compromised credential through incident process; isolate affected service; maintain approved availability path. |
| Mitigate and recover | Reissue scoped identity, verify encryption/decryption access and rollback integration. |
| Prevent recurrence | Short-lived workload identity, vault references, least privilege and rotation drills. |
| Architectural alternative | Managed identity instead of static secret. |
| Learning / verification exercise | Rotate test credential and attempt unauthorized key access; prove deny. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 26-03 — Unintended public egress or endpoint bypass

**Initial severity: P0** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** Data residency and exfiltration risk, affected network cell.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Outbound network flow unknown or public model/data endpoint reachable. |
| Likely root causes | Default internet route, DNS fallback, broad proxy allowlist or public service enabled. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect network flows, DNS, routes, egress policy and endpoint configuration; correlate request IDs. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable unauthorized public route and isolate workload; assess transmitted data. |
| Mitigate and recover | Establish private path, restrictive firewall/egress and scoped identity; verify negative reachability. |
| Prevent recurrence | Private-only policy with exceptions reviewed, IaC policy tests and egress logging. |
| Architectural alternative | Local private deployment when provider lacks compliant private endpoint. |
| Learning / verification exercise | Try synthetic connection to unapproved destination from runtime; prove blocked. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
