# 13 · GraphRAG and knowledge graph — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/13-graphrag-and-knowledge-graph/README.md) · [GCP blueprint](../../patterns/13-graphrag-and-knowledge-graph/gcp.md) · [AWS blueprint](../../patterns/13-graphrag-and-knowledge-graph/aws.md) · [Azure blueprint](../../patterns/13-graphrag-and-knowledge-graph/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![GraphRAG and knowledge graph incident location and blast radius](13-graphrag-and-knowledge-graph.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 13-01 — Graph traversal fan-out explodes

**Initial severity: P1** · **Fault location:** Knowledge graph  
**Cloud-specific component options:** GCP: Spanner Graph · AWS: Neptune Database / Neptune Analytics · Azure: Cosmos DB for Apache Gremlin

**Blast radius:** Graph query pool, other tenant queries share capacity.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | High node expansion, query timeout, CPU/memory spike. |
| Likely root causes | Unbounded hops, high-degree hubs, wildcard edges or generated query. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect traversal plan, expansion count by hop, edge label and partition; compare high-degree seeds. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Cancel affected read query if safe; enforce depth, path count and result limits. |
| Mitigate and recover | Run constrained traversal with approved edge types; validate evidence sufficiency. |
| Prevent recurrence | Bound hops/fanout, read-only query templates, query cost budgets and precomputed neighborhoods. |
| Architectural alternative | Relational joins or hybrid text retrieval for simple relationships. |
| Learning / verification exercise | Query a high-degree synthetic hub and verify bounded runtime and expansion. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 13-02 — Graph edge crosses tenant boundary

**Initial severity: P0** · **Fault location:** Knowledge graph  
**Cloud-specific component options:** GCP: Spanner Graph · AWS: Neptune Database / Neptune Analytics · Azure: Cosmos DB for Apache Gremlin

**Blast radius:** Unauthorized path between otherwise isolated entities.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Traversal returns hidden node/edge or leaked association. |
| Likely root causes | Global entity merge, ACL filter applied only to seed not intermediate nodes. These are hypotheses, not proof. |
| Diagnose and isolate | Trace path and every vertex/edge entitlement, source version and merge logs. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Disable affected graph partition and path query; preserve evidence and assess exposure. |
| Mitigate and recover | Split/repair entities, regenerate authorized edges, test negative paths across all hops. |
| Prevent recurrence | Tenant-scoped entity IDs and ACL on every traversal step; evidence-bound edge lifecycle. |
| Architectural alternative | Isolated graph per tenant or relational graph tables with row isolation. |
| Learning / verification exercise | Create allowed seed linked to forbidden intermediate entity; prove no path leak. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 13-03 — LLM extraction creates false relationships

**Initial severity: P1** · **Fault location:** Indexing worker  
**Cloud-specific component options:** GCP: Cloud Run jobs / Dataflow · AWS: ECS tasks / Lambda · Azure: Container Apps jobs / Functions

**Blast radius:** Affected ontology/graph paths; downstream factual answers unreliable.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Entity/edge precision drops, contradictory paths or unsupported relation. |
| Likely root causes | Entity resolution merge error, hallucinated edge or absent source provenance. These are hypotheses, not proof. |
| Diagnose and isolate | Compare edge source/document offset, confidence, extraction version and competing entity IDs. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Quarantine affected graph generation; substitute verified read-only source evidence. |
| Mitigate and recover | Review and correct entities/edges, rebuild affected subgraph, verify path and citations. |
| Prevent recurrence | Schema-constrained extraction, confidence gates and human review for critical edges. |
| Architectural alternative | Use typed relational facts and manual ontology curation. |
| Learning / verification exercise | Inject ambiguous name and unsupported edge; verify reject/quarantine. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
