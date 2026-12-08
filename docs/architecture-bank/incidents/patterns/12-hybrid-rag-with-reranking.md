# 12 · Hybrid RAG with reranking — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/12-hybrid-rag-with-reranking/README.md) · [GCP blueprint](../../patterns/12-hybrid-rag-with-reranking/gcp.md) · [AWS blueprint](../../patterns/12-hybrid-rag-with-reranking/aws.md) · [Azure blueprint](../../patterns/12-hybrid-rag-with-reranking/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Hybrid RAG with reranking incident location and blast radius](12-hybrid-rag-with-reranking.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 12-01 — Hybrid fusion favors incorrect IDs

**Initial severity: P1** · **Fault location:** Hybrid retrieval  
**Cloud-specific component options:** GCP: AlloyDB pgvector + text search or Vector Search + text retriever · AWS: OpenSearch lexical + vector search · Azure: Azure AI Search hybrid search

**Blast radius:** Specific exact-identifier or numeric queries fail.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Lower precision for SKU/account ID; exact-match result ranked below near semantic match. |
| Likely root causes | Fusion weights, analyzer/tokenization or filters mismatched. These are hypotheses, not proof. |
| Diagnose and isolate | Compare lexical/vector candidate sets, exact field matches, RRF scores and labeled cases. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Use exact-match route for ID queries; cap hybrid rollout. |
| Mitigate and recover | Fix field analyzer/filter or fusion weights, validate by query class. |
| Prevent recurrence | Query classifier, keyword exact fields, retrieval metrics by type. |
| Architectural alternative | Pure lexical or relational lookup for exact IDs. |
| Learning / verification exercise | Test same-looking product identifiers and require exact match. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Supply-chain risk; Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 12-02 — Reranker timeout breaks otherwise healthy RAG

**Initial severity: P1** · **Fault location:** Retrieval reranker  
**Cloud-specific component options:** GCP: Cloud Run reranker / ranking endpoint · AWS: Bedrock rerank supported model / ECS · Azure: AI Search semantic ranker / custom reranker

**Blast radius:** All requests using slow reranker; p95/p99 degrade.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Reranker timeouts and queue wait; base retrieval healthy. |
| Likely root causes | Candidate fanout too large, service throttling or poorly allocated deadline. These are hypotheses, not proof. |
| Diagnose and isolate | Measure base retrieval vs rerank durations, candidate count, endpoint errors and remaining deadline. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Disable optional rerank if approved; return authorized base results if quality meets threshold or abstain. |
| Mitigate and recover | Reduce top-N and concurrency, benchmark quality/lateness, restore gradually. |
| Prevent recurrence | Per-stage latency budget, breaker, quality-aware fallback. |
| Architectural alternative | Use simpler scoring or cached reranking for stable low-risk content. |
| Learning / verification exercise | Delay reranker beyond deadline and assert controlled fallback. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 12-03 — Lexical and vector indices diverge

**Initial severity: P1** · **Fault location:** Indexing worker  
**Cloud-specific component options:** GCP: Cloud Run jobs / Dataflow · AWS: ECS tasks / Lambda · Azure: Container Apps jobs / Functions

**Blast radius:** Queries expose stale/missing candidate sets.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Same document version has differing index counts or stale lexical hit. |
| Likely root causes | Dual writes without reconciliation, refresh skew, failed embedding update. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect source manifest, lexical/vector generations, watermark and failed item IDs. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Do not fuse incompatible generations; use verified authorized index if permitted. |
| Mitigate and recover | Reconcile and promote coordinated generation after checks. |
| Prevent recurrence | Outbox/CDC, stable IDs, generation-aware fusion and tombstone propagation. |
| Architectural alternative | Single hybrid engine where supported. |
| Learning / verification exercise | Fail one index write, verify mixed-generation results not served. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
