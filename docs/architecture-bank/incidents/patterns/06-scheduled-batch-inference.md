# 06 · Scheduled batch inference — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/06-scheduled-batch-inference/README.md) · [GCP blueprint](../../patterns/06-scheduled-batch-inference/gcp.md) · [AWS blueprint](../../patterns/06-scheduled-batch-inference/aws.md) · [Azure blueprint](../../patterns/06-scheduled-batch-inference/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Scheduled batch inference incident location and blast radius](06-scheduled-batch-inference.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 06-01 — Batch orchestration misses scheduled deadline

**Initial severity: P1** · **Fault location:** Durable workflow  
**Cloud-specific component options:** GCP: Workflows · AWS: Step Functions Standard · Azure: Durable Functions

**Blast radius:** Entire batch cohort, downstream consumers wait.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Completion fraction below plan, repeated workflow retries, job overlap. |
| Likely root causes | Excessive fanout, model quotas, scheduler overlap or slow shard. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect run ID, shard manifest, critical path, overlap and ETA from completion rate. Use the [workflow diagnosis recipe](../CLOUD-DIAGNOSTICS.md#workflow) for authorized read-only checks. |
| Immediate containment | Stop overlapping runs; cap fanout; prioritize required shards. |
| Mitigate and recover | Retry failed shards only; publish incomplete status and reconcile counts before final release. |
| Prevent recurrence | Schedule lock, shard checkpoint, bounded concurrency, deadline and capacity forecast. |
| Architectural alternative | Provider-supported batch inference or incremental updates. |
| Learning / verification exercise | Force slow shard and overlapping trigger; assert no duplicate full run. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 06-02 — Partial shard results disappear

**Initial severity: P2** · **Fault location:** Indexing worker  
**Cloud-specific component options:** GCP: Cloud Run jobs / Dataflow · AWS: ECS tasks / Lambda · Azure: Container Apps jobs / Functions

**Blast radius:** Affected records; output manifest incomplete.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Output count below input, shard marked done although result missing. |
| Likely root causes | Commit status before artifact write, transient object upload failure. These are hypotheses, not proof. |
| Diagnose and isolate | Compare expected item IDs, output object versions/checksum, shard ledger. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Block final manifest promotion, isolate affected shard. |
| Mitigate and recover | Regenerate missing eligible records with stable item keys; verify manifest completeness. |
| Prevent recurrence | Commit object then conditional ledger transition; per-item error record and reconciliation. |
| Architectural alternative | Smaller shards or durable step checkpoint. |
| Learning / verification exercise | Inject object write error after model output; verify missing item detected. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant; Supply-chain risk.
- MITRE ATLAS — Review ATLAS model and software supply-chain compromise behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 06-03 — Batch model behavior changes mid-run

**Initial severity: P1** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** One batch contains inconsistent labels or summaries.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Version-dependent score distribution changes over shards. |
| Likely root causes | Unpinned model alias, prompt deployment during job or regional fallback mismatch. These are hypotheses, not proof. |
| Diagnose and isolate | Compare per-item model/prompt version, evaluator distribution, timestamps. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Suspend new shards and nonconforming fallback; preserve raw version metadata. |
| Mitigate and recover | Resume pinned compatible version or reprocess affected partition with acceptance tests. |
| Prevent recurrence | Freeze model/contract for run, explicit versioned output and quality sampling. |
| Architectural alternative | Use approved deterministic classifier where possible. |
| Learning / verification exercise | Change model alias in staging mid-run and prove manifest rejects mixed version. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
