# 10 · Prompt-prefix / context caching — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/10-prompt-prefix-context-caching/README.md) · [GCP blueprint](../../patterns/10-prompt-prefix-context-caching/gcp.md) · [AWS blueprint](../../patterns/10-prompt-prefix-context-caching/aws.md) · [Azure blueprint](../../patterns/10-prompt-prefix-context-caching/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Prompt-prefix / context caching incident location and blast radius](10-prompt-prefix-context-caching.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 10-01 — Provider prefix-cache unexpectedly misses or expires

**Initial severity: P2** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** Higher TTFT and input billing; not necessarily user-visible errors.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Cached token count drops, expired handle/error or cost anomaly. |
| Likely root causes | TTL expiry, prefix changed, model no longer eligible or cache created in wrong scope. These are hypotheses, not proof. |
| Diagnose and isolate | Compare provider usage/cache metadata, prefix hash, eligible model, TTL and version. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Bypass invalid handle; avoid repeated cache creation loops. |
| Mitigate and recover | Recreate eligible cache once per approved scope or use uncached endpoint; reconcile actual billing. |
| Prevent recurrence | Track model eligibility, TTL and fingerprint; compare cached read/write economics. |
| Architectural alternative | Exact app cache or optimize prompt length. |
| Learning / verification exercise | Change prefix and expire handle; verify safe uncached path and accurate accounting. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 10-02 — Cached context handle leaks across users or tenant

**Initial severity: P0** · **Fault location:** Exact cache  
**Cloud-specific component options:** GCP: Memorystore (Redis / Valkey) · AWS: ElastiCache (Valkey / Redis OSS) · Azure: Azure Managed Redis

**Blast radius:** Unauthorized context disclosure or access through cache reuse.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Handle reused in unauthorized request or cross-tenant trace. |
| Likely root causes | Global handle store, wrong identity scope, insufficient lifecycle controls. These are hypotheses, not proof. |
| Diagnose and isolate | Trace cache handle owner, source ACL, current identity and provider context namespace. Use the [cache diagnosis recipe](../CLOUD-DIAGNOSTICS.md#cache) for authorized read-only checks. |
| Immediate containment | Revoke affected handle where supported; disable shared cache reuse; contain privacy risk. |
| Mitigate and recover | Delete/expire handles according to provider and retention rules; validate authorized new context. |
| Prevent recurrence | Store scope and entitlement version with handle; no raw sensitive content in shared prefix. |
| Architectural alternative | No provider context caching for sensitive dynamic contexts. |
| Learning / verification exercise | Attempt handle reuse under different tenant/ACL and prove denied. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 10-03 — Model context cache pins obsolete system policy

**Initial severity: P1** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** Affected output may violate updated policy or prompt.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Policy version changed but cached-prefix fingerprint unchanged. |
| Likely root causes | Cache fingerprint excludes prompt contract/policy or stale handles reused. These are hypotheses, not proof. |
| Diagnose and isolate | Compare active policy/prompt and prefix digest/handle metadata. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Bypass stale prefix and disable old route; enforce policy outside model. |
| Mitigate and recover | Regenerate approved prefix, rerun adversarial/quality tests, restore only after pass. |
| Prevent recurrence | Cache version tied to policy and deployment; deterministic external permission checks. |
| Architectural alternative | Uncached prompts for rapidly changing policies. |
| Learning / verification exercise | Update disallowed action policy while old handle valid; ensure denied. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
