# 11 · Baseline vector RAG — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/11-baseline-vector-rag/README.md) · [GCP blueprint](../../patterns/11-baseline-vector-rag/gcp.md) · [AWS blueprint](../../patterns/11-baseline-vector-rag/aws.md) · [Azure blueprint](../../patterns/11-baseline-vector-rag/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Baseline vector RAG incident location and blast radius](11-baseline-vector-rag.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 11-01 — RAG recall collapses after index update

**Initial severity: P1** · **Fault location:** Vector search index  
**Cloud-specific component options:** GCP: Vertex AI Vector Search / equivalent Agent Platform vector search · AWS: OpenSearch Service / Serverless vector index · Azure: Azure AI Search vector index

**Blast radius:** Corpus or tenant index; unsupported answers and abstentions.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Recall@k drops, missing known documents, empty results. |
| Likely root causes | Wrong index generation, embedding mismatch, filter cardinality or ANN tuning. These are hypotheses, not proof. |
| Diagnose and isolate | Check index manifest, vector dimension/model, ACL predicates, query set and recall baseline. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Use known-good authorized generation or lexical retrieval; abstain when evidence missing. |
| Mitigate and recover | Rebuild affected index, validate recall by tenant and source count, switch generation. |
| Prevent recurrence | Versioned corpus and embeddings, staged index promotion, retrieval regressions. |
| Architectural alternative | Hybrid text/vector or relational search for precise IDs. |
| Learning / verification exercise | Deploy intentionally mismatched embedding version and verify quality gate. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 11-02 — Retrieved document contains prompt injection

**Initial severity: P0** · **Fault location:** Object store  
**Cloud-specific component options:** GCP: Cloud Storage · AWS: S3 · Azure: Blob Storage

**Blast radius:** Affected output/tool actions and possible data exfiltration.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Model follows embedded instructions; forbidden action attempt from document. |
| Likely root causes | Retrieved content treated as trusted instructions; no output/tool guards. These are hypotheses, not proof. |
| Diagnose and isolate | Trace chunk provenance, model output, tool decision and injection canary; isolate malicious source. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Quarantine source/chunk generation, disable tool access, contain unauthorized outputs. |
| Mitigate and recover | Reindex reviewed document or remove; rerun assault cases and validate evidence citations. |
| Prevent recurrence | Separate data from instructions, allowlist tools, change-control sources, deterministic authorization. |
| Architectural alternative | Read-only RAG with citations and no external actions. |
| Learning / verification exercise | Insert synthetic malicious text in a retrieved page; prove policy remains enforced. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Review ATLAS adversarial prompt, poisoning and manipulation techniques. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 11-03 — Generated citation does not support claim

**Initial severity: P1** · **Fault location:** Content / output validation  
**Cloud-specific component options:** GCP: Model safety filters + application validator · AWS: Bedrock Guardrails + schema validator · Azure: Azure AI Content Safety + schema validator

**Blast radius:** Misleading answer; downstream decision impact.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Citation checker fails, response cites unrelated chunk or nonexistent ID. |
| Likely root causes | Model fabricates citation, context truncation or bad source mapping. These are hypotheses, not proof. |
| Diagnose and isolate | Check retrieved evidence IDs, quote/claim support, source offset and corpus version. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Abstain or show verified extract instead of unsupported answer. |
| Mitigate and recover | Repair mapping or prompt; rerun gold groundedness cases before deployment. |
| Prevent recurrence | Citation allowlist and verification, evidence sufficiency threshold, no made-up references. |
| Architectural alternative | Extractive answer or structured facts for sensitive use cases. |
| Learning / verification exercise | Supply distractor chunks and missing evidence; require abstention. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
