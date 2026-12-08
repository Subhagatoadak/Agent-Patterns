# 02 · Streaming conversational assistant — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/02-streaming-conversational-assistant/README.md) · [GCP blueprint](../../patterns/02-streaming-conversational-assistant/gcp.md) · [AWS blueprint](../../patterns/02-streaming-conversational-assistant/aws.md) · [Azure blueprint](../../patterns/02-streaming-conversational-assistant/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Streaming conversational assistant incident location and blast radius](02-streaming-conversational-assistant.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 02-01 — SSE stream stalls or disconnects

**Initial severity: P1** · **Fault location:** Application runtime  
**Cloud-specific component options:** GCP: Cloud Run · AWS: ECS Fargate · Azure: Azure Container Apps

**Blast radius:** Active conversations on affected proxy/revision; partial results.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | TTFT normal but abrupt close, proxy 499/504, missing final event. |
| Likely root causes | Proxy idle timeout/buffering, no heartbeat, disconnect not propagated. These are hypotheses, not proof. |
| Diagnose and isolate | Compare gateway and client trace timing; inspect response buffering, heartbeat, socket close and cancellation. Use the [runtime-ingress diagnosis recipe](../CLOUD-DIAGNOSTICS.md#runtime-ingress) for authorized read-only checks. |
| Immediate containment | Stop automatic replay of partial streaming requests; display interruption; cancel upstream inference where possible. |
| Mitigate and recover | Reconnect using stable conversation/run ID; return committed final result where available; do not silently duplicate side effects. |
| Prevent recurrence | SSE heartbeat, explicit terminal event, cancellation propagation, max streaming duration. |
| Architectural alternative | WebSocket for bidirectional streams or non-streaming response for high-risk tasks. |
| Learning / verification exercise | Disconnect client mid-stream and verify cancellation and no duplicated action. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 02-02 — Session state lost or overwritten

**Initial severity: P2** · **Fault location:** Document / state store  
**Cloud-specific component options:** GCP: Firestore · AWS: DynamoDB · Azure: Cosmos DB for NoSQL

**Blast radius:** One conversation or users sharing wrong session partition.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Conversation forgets facts or mixes turns; version conflicts. |
| Likely root causes | Concurrent requests, TTL expiry, session key collision, replay order mismatch. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect session key derivation, tenant/user ACL, version/ETag and TTL; compare redacted sequence IDs. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Reject ambiguous session; prevent concurrent conflicting writes; isolate suspected cross-user data. |
| Mitigate and recover | Recover only authorized checkpoint or restart with explicit user notice. |
| Prevent recurrence | Optimistic concurrency, tenant-aware IDs, ordered turn IDs and bounded retention. |
| Architectural alternative | Ephemeral context and minimal business record for privacy-sensitive sessions. |
| Learning / verification exercise | Send concurrent turns and expire session midflight; verify conflict handling. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 02-03 — Unsafe content already emitted in partial stream

**Initial severity: P0** · **Fault location:** Content / output validation  
**Cloud-specific component options:** GCP: Model safety filters + application validator · AWS: Bedrock Guardrails + schema validator · Azure: Azure AI Content Safety + schema validator

**Blast radius:** Stream recipients; downstream renderer or tool integration.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Safety denial fires only after visible tokens, incomplete validation. |
| Likely root causes | Output filtering placed after streaming; unsafe fragments escape before evaluation. These are hypotheses, not proof. |
| Diagnose and isolate | Trace token timestamps versus moderation/validation and inspect app mode/config without retaining unnecessary text. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable direct streaming for affected risk classes; stop further emission; escalate if disclosure. |
| Mitigate and recover | Use buffered validation, revoke exposed access/credentials where necessary, assess incident scope. |
| Prevent recurrence | Risk-tiered streaming, safe renderer, segment validation and explicit no-tool policy during unvalidated text. |
| Architectural alternative | Buffer entire response or return structured nonstreamed answer for sensitive paths. |
| Learning / verification exercise | Inject unsafe partial token sequence and prove it is not delivered. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
