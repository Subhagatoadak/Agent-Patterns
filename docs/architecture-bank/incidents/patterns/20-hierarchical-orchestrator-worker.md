# 20 · Hierarchical orchestrator-worker — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/20-hierarchical-orchestrator-worker/README.md) · [GCP blueprint](../../patterns/20-hierarchical-orchestrator-worker/gcp.md) · [AWS blueprint](../../patterns/20-hierarchical-orchestrator-worker/aws.md) · [Azure blueprint](../../patterns/20-hierarchical-orchestrator-worker/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Hierarchical orchestrator-worker incident location and blast radius](20-hierarchical-orchestrator-worker.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 20-01 — Worker fanout overwhelms queue and quota

**Initial severity: P1** · **Fault location:** Durable queue  
**Cloud-specific component options:** GCP: Pub/Sub subscription · AWS: SQS · Azure: Service Bus queue

**Blast radius:** Orchestrator tasks and shared worker/model pools.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Fanout grows, queue age and model calls spike; duplicate subtask IDs. |
| Likely root causes | Planner creates unbounded tasks, retries expand branches or no admission. These are hypotheses, not proof. |
| Diagnose and isolate | Trace DAG size, unique work IDs, queue age, model quota and retry tree. Use the [events-queues diagnosis recipe](../CLOUD-DIAGNOSTICS.md#events-queues) for authorized read-only checks. |
| Immediate containment | Cap fanout/concurrency; reject further expansion, prioritize required subtasks. |
| Mitigate and recover | Drain bounded tasks; merge only verified unique results; mark partial status. |
| Prevent recurrence | Typed DAG, max nodes, quotas, deadline and idempotent work IDs. |
| Architectural alternative | Sequential or fixed graph execution. |
| Learning / verification exercise | Submit oversized decomposition and verify capped tasks. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 20-02 — One specialist worker fails or times out

**Initial severity: P2** · **Fault location:** Registered tool adapter  
**Cloud-specific component options:** GCP: Private Cloud Run service · AWS: Private ECS/Lambda adapter · Azure: Private Container Apps adapter

**Blast radius:** Subtask or whole task depending required dependencies.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Repeated worker error, missing shard, critical-path deadline exceeded. |
| Likely root causes | Slow external dependency, worker revision error or queue timeout. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect subtask ID, worker health, deadline, dependency trace and retryability. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Stop repeated worker retries, cancel unrelated work if overall deadline expired. |
| Mitigate and recover | Use approved alternate worker or return partial result with missing dependency; reconcile status. |
| Prevent recurrence | Per-worker circuit breakers and explicit required/optional dependencies. |
| Architectural alternative | Single specialist or fixed sequential execution. |
| Learning / verification exercise | Fail optional vs required worker; verify correct partial or terminal status. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 20-03 — Reducer merges inconsistent and duplicated outputs

**Initial severity: P1** · **Fault location:** Merge / deterministic reducer  
**Cloud-specific component options:** GCP: Cloud Run reducer · AWS: ECS/Lambda reducer · Azure: Container Apps / Functions reducer

**Blast radius:** Combined final task; downstream decision quality.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Conflicting versions, duplicated findings or wrong aggregate units. |
| Likely root causes | No result contract, dedupe keys, source versions or join validation. These are hypotheses, not proof. |
| Diagnose and isolate | Compare task IDs, schema, source/version, units and expected output manifest. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Block final answer if critical merge inconsistency; preserve valid results. |
| Mitigate and recover | Reconcile duplicate tasks, validate normalized schema and rerun reducer. |
| Prevent recurrence | Deterministic reducer, manifest, conflict rules and evidence-based evaluation. |
| Architectural alternative | Human synthesis for high-stakes research. |
| Learning / verification exercise | Deliver duplicate and conflicting worker results; require deterministic resolution. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
