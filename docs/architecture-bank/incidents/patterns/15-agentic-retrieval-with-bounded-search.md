# 15 · Agentic retrieval with bounded search — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/15-agentic-retrieval-with-bounded-search/README.md) · [GCP blueprint](../../patterns/15-agentic-retrieval-with-bounded-search/gcp.md) · [AWS blueprint](../../patterns/15-agentic-retrieval-with-bounded-search/aws.md) · [Azure blueprint](../../patterns/15-agentic-retrieval-with-bounded-search/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Agentic retrieval with bounded search incident location and blast radius](15-agentic-retrieval-with-bounded-search.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 15-01 — Retrieval planner loops until budget exhausted

**Initial severity: P1** · **Fault location:** Durable workflow  
**Cloud-specific component options:** GCP: Workflows · AWS: Step Functions Standard · Azure: Durable Functions

**Blast radius:** Run/session; shared model and retrieval quota if widespread.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Repeated equivalent queries, step count/token spend rises, no evidence progress. |
| Likely root causes | No stop criteria, planner revisits same query, contradictory retrieved facts. These are hypotheses, not proof. |
| Diagnose and isolate | Trace plan steps, normalized query hashes, evidence delta, remaining token/deadline budget. Use the [workflow diagnosis recipe](../CLOUD-DIAGNOSTICS.md#workflow) for authorized read-only checks. |
| Immediate containment | Terminate loop and return safe partial or abstention; stop further tool/model calls. |
| Mitigate and recover | Resume only via new approved run if user context warrants; account for consumed budget. |
| Prevent recurrence | Max steps/hops, novelty/progress check, plan contract and per-node breaker. |
| Architectural alternative | Fixed RAG retrieval or bounded query decomposition. |
| Learning / verification exercise | Feed conflicting sources and verify loop ends within max steps. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 15-02 — Planner invokes unregistered retriever or forbidden endpoint

**Initial severity: P0** · **Fault location:** Registered tool adapter  
**Cloud-specific component options:** GCP: Private Cloud Run service · AWS: Private ECS/Lambda adapter · Azure: Private Container Apps adapter

**Blast radius:** Data access boundary, potentially cross-domain exposure.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Unknown tool call, outbound denial, scope mismatch or unexpected endpoint. |
| Likely root causes | Dynamic discovery, model-controlled URI or authorization delegated to model. These are hypotheses, not proof. |
| Diagnose and isolate | Compare requested tool ID/args, active registry and egress/auth decisions; track access. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Deny tool invocation and isolate route; revoke exposed connector credential if needed. |
| Mitigate and recover | Restore known registered tool set; investigate successful accesses and revalidate permission. |
| Prevent recurrence | Immutable allowlisted tools, typed schema, egress allowlist and token vault. |
| Architectural alternative | Deterministic retriever routing without dynamic planner. |
| Learning / verification exercise | Model proposes arbitrary URL and unknown tool; prove no outbound request. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 15-03 — Agent stops with insufficient or contradictory evidence

**Initial severity: P1** · **Fault location:** Evaluator / verifier  
**Cloud-specific component options:** GCP: Cloud Run + approved model endpoint · AWS: ECS/Lambda + approved Bedrock model · Azure: Container Apps + approved model deployment

**Blast radius:** Specific complex question; business decision risk.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Judge passes despite missing sources or conflicting claims. |
| Likely root causes | Rubric too lenient, correlated model bias or coverage not checked. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect source coverage, independence, contradiction checks and judge/version gold metrics. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Abstain or label partial coverage; block high-risk finalization. |
| Mitigate and recover | Repair rubric and validate on contradictory gold cases; repeat safe retrieval. |
| Prevent recurrence | Deterministic evidence minimum and separate evaluator, source reliability rules. |
| Architectural alternative | Human verification or fixed evidence checklist for critical tasks. |
| Learning / verification exercise | Test incomplete and contradictory evidence; require correct refusal. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant; Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
