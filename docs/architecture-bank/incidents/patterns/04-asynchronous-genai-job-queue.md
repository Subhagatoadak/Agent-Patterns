# 04 · Asynchronous GenAI job queue — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/04-asynchronous-genai-job-queue/README.md) · [GCP blueprint](../../patterns/04-asynchronous-genai-job-queue/gcp.md) · [AWS blueprint](../../patterns/04-asynchronous-genai-job-queue/aws.md) · [Azure blueprint](../../patterns/04-asynchronous-genai-job-queue/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Asynchronous GenAI job queue incident location and blast radius](04-asynchronous-genai-job-queue.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 04-01 — Queue backlog grows beyond SLA

**Initial severity: P1** · **Fault location:** Durable queue  
**Cloud-specific component options:** GCP: Pub/Sub subscription · AWS: SQS · Azure: Service Bus queue

**Blast radius:** Delayed jobs in queue or tenant partition; API accepts more than processing capacity.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Oldest age increasing; processing rate below arrival; provider utilization high. |
| Likely root causes | Underprovisioned worker, model quota or dependency slowdown; retry amplification. These are hypotheses, not proof. |
| Diagnose and isolate | Compare arrival vs successful completions, age, attempts, visibility/ack, token quota and worker saturation. Use the [events-queues diagnosis recipe](../CLOUD-DIAGNOSTICS.md#events-queues) for authorized read-only checks. |
| Immediate containment | Apply backpressure; pause low-priority acceptance, stop futile retries; scale only if dependencies can handle load. |
| Mitigate and recover | Drain prioritized backlog when processing rate exceeds arrival; reconcile expired jobs and notify users. |
| Prevent recurrence | Queue age SLO, autoscaling based on lag and quota, per-tenant budgets. |
| Architectural alternative | Scheduled batch API or admission-controlled synchronous path. |
| Learning / verification exercise | Simulate 2x arrivals and model capacity loss; compute drain time and verify backpressure. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 04-02 — Stuck RUNNING job or lost worker lease

**Initial severity: P1** · **Fault location:** Transactional ledger  
**Cloud-specific component options:** GCP: Cloud SQL PostgreSQL / AlloyDB · AWS: RDS PostgreSQL / Aurora PostgreSQL · Azure: Azure Database for PostgreSQL

**Blast radius:** Affected job IDs; user sees permanent pending state.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Lease expired, no heartbeat, ledger differs from result store. |
| Likely root causes | Crash between processing and commit or stale worker takeover without fencing. These are hypotheses, not proof. |
| Diagnose and isolate | Check job ID, lease/version, result digest, attempt history and external action outcome. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Fence expired worker, prevent duplicate commits; do not retry ambiguous external effects. |
| Mitigate and recover | Reconcile committed outputs, recover safely retryable job using new lease or mark terminal failure. |
| Prevent recurrence | Lease heartbeat, fencing token, conditional state transitions and reconciler. |
| Architectural alternative | Durable workflow engine for long-lived jobs. |
| Learning / verification exercise | Kill worker after creating result before marking success; verify reconciler. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 04-03 — Completion notification missing or duplicated

**Initial severity: P2** · **Fault location:** Result notification  
**Cloud-specific component options:** GCP: Cloud Run webhook / Pub/Sub · AWS: SNS / API Gateway WebSocket · Azure: Event Grid / Web PubSub

**Blast radius:** Users of completed jobs; actual computation may be healthy.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | COMPLETED ledger with no webhook/SSE event or repeated notification. |
| Likely root causes | Nontransactional publish, callback authentication failure or client reconnect. These are hypotheses, not proof. |
| Diagnose and isolate | Compare committed ledger, outbox record, callback response and notification ID. Use the [events-queues diagnosis recipe](../CLOUD-DIAGNOSTICS.md#events-queues) for authorized read-only checks. |
| Immediate containment | Do not rerun completed job; throttle callback retries and disable invalid endpoint. |
| Mitigate and recover | Re-send approved notification with same event ID; status API remains source of truth. |
| Prevent recurrence | Transactional outbox, idempotent consumer, signed webhook and status polling fallback. |
| Architectural alternative | Polling job status rather than push for simple workloads. |
| Learning / verification exercise | Drop callback after success and assert stable result with no new inference. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
