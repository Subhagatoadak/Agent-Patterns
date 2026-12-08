# 32 · High-throughput compound AI system — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/32-high-throughput-compound-ai-system/README.md) · [GCP blueprint](../../patterns/32-high-throughput-compound-ai-system/gcp.md) · [AWS blueprint](../../patterns/32-high-throughput-compound-ai-system/aws.md) · [Azure blueprint](../../patterns/32-high-throughput-compound-ai-system/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![High-throughput compound AI system incident location and blast radius](32-high-throughput-compound-ai-system.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 32-01 — Fan-out dependency latency blows end-to-end deadline

**Initial severity: P1** · **Fault location:** Durable workflow  
**Cloud-specific component options:** GCP: Workflows · AWS: Step Functions Standard · Azure: Durable Functions

**Blast radius:** Compound requests depending on slow branch; shared downstream queues.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Critical path exceeds budget despite healthy individual average latency. |
| Likely root causes | No stage deadlines, serial dependency where parallelizable, slow optional branch. These are hypotheses, not proof. |
| Diagnose and isolate | Trace critical path and p95/p99 by stage, fanout count, deadline remaining. Use the [workflow diagnosis recipe](../CLOUD-DIAGNOSTICS.md#workflow) for authorized read-only checks. |
| Immediate containment | Cancel optional branch, open slow dependency breaker; return approved partial coverage. |
| Mitigate and recover | Tune stage budgets/parallelism and restore after SLO test. |
| Prevent recurrence | Deadline propagation, required vs optional graph, bulkheads and cancellation. |
| Architectural alternative | Precompute slow data or simplify pipeline. |
| Learning / verification exercise | Delay one optional and one mandatory dependency; verify correct partial/abort behavior. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 32-02 — Retry storm propagates between compound services

**Initial severity: P1** · **Fault location:** Registered tool adapter  
**Cloud-specific component options:** GCP: Private Cloud Run service · AWS: Private ECS/Lambda adapter · Azure: Private Container Apps adapter

**Blast radius:** Gateway, retrieval, tools and shared model capacity.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Attempts multiply per hop, 429/5xx rise, queue age grows. |
| Likely root causes | Nested retries at every layer, no global retry budget or idempotency. These are hypotheses, not proof. |
| Diagnose and isolate | Trace parent/run IDs, attempt counts by layer and dependency error types. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable redundant retries, impose global retry cap, throttle admission and circuit break. |
| Mitigate and recover | Recover dependencies, gradually restore traffic, reconcile uncertain effects. |
| Prevent recurrence | Single owner for retry policy, jitter/deadline and per-node breaker, idempotency. |
| Architectural alternative | Async handling for slow or unreliable integrations. |
| Learning / verification exercise | Inject 503 at one downstream node and prove retry amplification bounded. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant; Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 32-03 — Compound outputs combine inconsistent data/model versions

**Initial severity: P1** · **Fault location:** Merge / deterministic reducer  
**Cloud-specific component options:** GCP: Cloud Run reducer · AWS: ECS/Lambda reducer · Azure: Container Apps / Functions reducer

**Blast radius:** Result correctness; analytical decision risk.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Join contains mismatched snapshot, units or schema; validation failure. |
| Likely root causes | Parallel branches independently query changing source or deployment alias. These are hypotheses, not proof. |
| Diagnose and isolate | Compare versioned source, schema, units/timestamp and model contract for each branch. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Block final answer if required branch incompatible, label partial where allowed. |
| Mitigate and recover | Use consistent snapshot/contract or rerun only affected read branches; verify merger. |
| Prevent recurrence | Explicit version contract at DAG dispatch, deterministic merge invariants and evidence. |
| Architectural alternative | Single consistent query when strong consistency needed. |
| Learning / verification exercise | Change source version during parallel fanout; prove version mismatch detected. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Supply-chain risk; Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
