# 23 · Reflection, evaluator and consensus — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/23-reflection-evaluator-and-consensus/README.md) · [GCP blueprint](../../patterns/23-reflection-evaluator-and-consensus/gcp.md) · [AWS blueprint](../../patterns/23-reflection-evaluator-and-consensus/aws.md) · [Azure blueprint](../../patterns/23-reflection-evaluator-and-consensus/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Reflection, evaluator and consensus incident location and blast radius](23-reflection-evaluator-and-consensus.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 23-01 — Evaluator falsely approves invalid output

**Initial severity: P1** · **Fault location:** Evaluator / verifier  
**Cloud-specific component options:** GCP: Cloud Run + approved model endpoint · AWS: ECS/Lambda + approved Bedrock model · Azure: Container Apps + approved model deployment

**Blast radius:** Quality-critical output and downstream decisions.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | High judge pass rate while deterministic/gold accuracy drops. |
| Likely root causes | Judge prompt/model drift, correlated generator errors or rubric leak. These are hypotheses, not proof. |
| Diagnose and isolate | Compare judge false accept/reject against labeled set and objective checks; slice by task/model. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable affected auto-accept route, require deterministic/human verification. |
| Mitigate and recover | Recalibrate judge, add independent labels, release only after regression pass. |
| Prevent recurrence | Versioned evaluator, holdout gold and adversarial set, objective validators. |
| Architectural alternative | Rule-based verification or human review for critical evidence. |
| Learning / verification exercise | Feed known incorrect answer persuasive explanation; require fail. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 23-02 — Reflection cycle grows without quality gain

**Initial severity: P1** · **Fault location:** Durable workflow  
**Cloud-specific component options:** GCP: Workflows · AWS: Step Functions Standard · Azure: Durable Functions

**Blast radius:** Run latency/token budget and shared quota.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Repeated critique/revise loops with unchanged output quality. |
| Likely root causes | No convergence, weak stop threshold or conflicting objectives. These are hypotheses, not proof. |
| Diagnose and isolate | Trace iteration count, score delta, remaining budget and repeated response hash. Use the [workflow diagnosis recipe](../CLOUD-DIAGNOSTICS.md#workflow) for authorized read-only checks. |
| Immediate containment | Terminate loop at bound; return best verified output or abstain. |
| Mitigate and recover | Tune stop criteria and use fixed revision cap, validate improvements on holdout. |
| Prevent recurrence | Max iterations and total budget, monotonic improvement check. |
| Architectural alternative | Single-pass model plus deterministic validator. |
| Learning / verification exercise | Create unsatisfiable rubric; verify fixed termination and no excess call. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption; Misinformation; validation and grounding.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 23-03 — Ensemble models agree on same hallucination

**Initial severity: P1** · **Fault location:** Secondary model endpoint  
**Cloud-specific component options:** GCP: Second eligible Gemini/model deployment · AWS: Alternate Bedrock model / regional endpoint · Azure: Alternate Foundry model deployment

**Blast radius:** Final answers despite apparent consensus.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Multi-model agreement but external evidence contradicts claim. |
| Likely root causes | Shared training/source bias or correlated prompt framing; vote treated as fact. These are hypotheses, not proof. |
| Diagnose and isolate | Check source support, shared dependencies, objective truth set and model versions. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Block consensus-only acceptance for unsupported facts. |
| Mitigate and recover | Require independent authoritative evidence and rerun gold positives/negatives. |
| Prevent recurrence | Use diversity where measured, independent verification and abstention. |
| Architectural alternative | Single model with strong RAG/citation checks. |
| Learning / verification exercise | Feed common misconception all models repeat; require independent fact check. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
