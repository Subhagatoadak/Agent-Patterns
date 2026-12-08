# 05 · Streaming event enrichment — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/05-streaming-event-enrichment/README.md) · [GCP blueprint](../../patterns/05-streaming-event-enrichment/gcp.md) · [AWS blueprint](../../patterns/05-streaming-event-enrichment/aws.md) · [Azure blueprint](../../patterns/05-streaming-event-enrichment/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Streaming event enrichment incident location and blast radius](05-streaming-event-enrichment.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 05-01 — Event lateness and out-of-order enrichment

**Initial severity: P1** · **Fault location:** Stream processor  
**Cloud-specific component options:** GCP: Dataflow · AWS: Managed Service for Apache Flink · Azure: Azure Stream Analytics / Flink

**Blast radius:** Affected windows/keys; incorrect aggregated reports.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Late arrivals exceed watermark, duplicate labels, window revisions. |
| Likely root causes | Uneven partitions, clock skew, stream retry or incorrect timestamp selection. These are hypotheses, not proof. |
| Diagnose and isolate | Compare source event-time vs ingest-time, partition offset, watermark lag and checkpoint state. Use the [events-queues diagnosis recipe](../CLOUD-DIAGNOSTICS.md#events-queues) for authorized read-only checks. |
| Immediate containment | Pause final publication for affected window; mark reports provisional. |
| Mitigate and recover | Replay from checkpoint, recompute affected windows, version corrected outputs. |
| Prevent recurrence | Event-time processing, bounded lateness, deterministic aggregation and event IDs. |
| Architectural alternative | Batch recomputation for nonurgent reporting. |
| Learning / verification exercise | Inject delayed/duplicate events across partitions and compare expected aggregates. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 05-02 — Per-event inference causes cost and quota runaway

**Initial severity: P1** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** All stream-enrichment consumers and budget pool.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Token rate and cost increase faster than unique events; queue lag. |
| Likely root causes | Unfiltered every-event calls, retries or large context from unbounded window. These are hypotheses, not proof. |
| Diagnose and isolate | Count model invocations per source ID, token distribution, batch size, retry rate and budget. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Disable optional enrichment, use rules and rate limits; preserve raw stream. |
| Mitigate and recover | Resume only approved sampled/aggregated calls; backfill bounded cohorts. |
| Prevent recurrence | Pre-filter, window/batch, per-event/model budgets and usage alarms. |
| Architectural alternative | Deterministic classifier or small specialized model. |
| Learning / verification exercise | Replay burst with duplicate events and assert max spend and lag thresholds. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 05-03 — Warehouse sink write failures or duplicate rows

**Initial severity: P1** · **Fault location:** Analytics lake / warehouse  
**Cloud-specific component options:** GCP: BigQuery + Cloud Storage · AWS: S3 + Glue / Athena / Redshift · Azure: ADLS + Fabric / Synapse

**Blast radius:** Analytics partitions consuming enriched events.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Sink rejects schema, duplicate event keys, rising write error. |
| Likely root causes | Schema evolution, partition contention, checkpoint/commit mismatch. These are hypotheses, not proof. |
| Diagnose and isolate | Check sink error class, schema registry, partition and offset/commit watermark. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Stop faulty sink writes; retain source log and checkpoint. |
| Mitigate and recover | Apply compatible schema migration, dedup keyed merge, replay affected partitions. |
| Prevent recurrence | Versioned schema, idempotent sink, data quality checks and reconciliation. |
| Architectural alternative | Object-buffer batch loads rather than per-event writes. |
| Learning / verification exercise | Kill sink after write before checkpoint; verify replay does not duplicate row. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
