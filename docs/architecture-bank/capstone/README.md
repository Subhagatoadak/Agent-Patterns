# Capstone: Governed federated enterprise GenAI platform across GCP, AWS and Azure

[← Knowledge bank](../README.md) · [Cloud-specific patterns](../README.md#architecture-catalog) · [Framework crosswalk](../governance/FRAMEWORK-CROSSWALK.md)

**Proposed architecture, not an actual deployed system.** Start with one cloud unless a real data-residency, acquisition, model diversity, contractual or continuity requirement justifies additional platforms. A multicloud design increases identity, networking, emergency response, egress, audit, skill and consistency complexity.

## 1. Business problem

A multinational organization requires a governed assistant for business analytics and knowledge workflows. It has separate regional or tenant customer data, heterogeneous cloud investments, different model entitlements, private networks, document ingestion and sometimes externally visible actions. The system must route each request to a permitted domain, avoid unbounded agent autonomy, handle transient model and data outages, provide source-backed results and preserve minimum decision evidence.

![Multi-cloud architecture topology](topology.svg)

## 2. Architecture principles

| Plane | Responsibilities | Critical constraint |
|---|---|---|
| Edge | Enterprise OIDC, API ingress, WAF/rate limiting, trace correlation | No unauthenticated tenant or region headers |
| Shared control | Tenant/entitlement registry, intent lock, plan version, model routing, budgets, policy, emergency switches | Control-plane policy must be evaluated locally before data/tool access; cache signed/versioned policy within bounded validity |
| Local orchestration | Deterministic state machine, typed agent/tool contracts, deadlines, durable checkpoints, bounded planner | Model proposes; policy/validator authorizes; no unrestricted tool discovery or network |
| Local data | Transactional state, docs, vector and graph, object archive, cache, CDC/outbox | Authoritative data stays in approved region; retrieval enforces local entitlements |
| Local inference | Managed model API or GPU pool, provider adapter, model-specific policy/capabilities | Never assume arbitrary cross-provider model equivalence or data-export permission |
| Assurance | Evidence IDs, model/prompt/index versions, risk and approval outcomes, lineage, minimal trace metadata | No raw prompt forwarding by default; redact, restrict disclosure and comply with retention/rights |
| Delivery | IaC, artifact registry, golden/adversarial tests, canary/shadow, signed/versioned deployments | Roll back together with model/prompt/tool/index schema contract |

## 3. Routing contract (illustrative)

```yaml
request:
  trace_id: "generated-at-ingress"
  tenant_id: "derived-from-verified-identity"
  intent_id: "approved-analytics-or-knowledge-task"
  contract_version: 12
  policy_version: 34
  allowed_domains: ["tenant-domain-a"]
  region_policy: "local-only"
  deadline_ms: 8000
  max_model_calls: 3
  max_total_tokens: 10000
  max_tool_calls: 4
  allowed_tools: ["retrieve_authorized_evidence", "read_only_metric_query"]
  side_effects: "forbidden"
  failure_mode: "abstain_or_approved_partial"
```

Validate this envelope on every hop; downstream systems do not trust fields the client can supply. Policy is versioned and revocation-aware. If the user changes intent, resolve a new approved contract, do not let model output mutate execution permissions. Keep identity tokens outside prompts and agent state.

## 4. Runtime sequence

![Request sequence](request-sequence.svg)

- Authenticate, resolve tenant and data domain, apply quotas, calculate deadline budget.
- Resolve an active intent and versioned plan. Reject unknown high-risk intent, ask clarification or route to read-only fallback if preapproved.
- Perform exact or calibrated semantic cache lookup scoped by tenant, authorization version, model/prompt/policy/context/index version. A verified hit can skip generation but never bypass access checks.
- If needed retrieve hybrid/graph evidence from the local domain. Federated search calls only approved domains, each enforces its own ACL; merge minimal permitted evidence and record missing domains.
- Call model within deadline and allowlisted capability. Validate structured response, evidence and any proposed tool/action. Route updates only through fixed typed adapters and exact human approval when required.
- Persist business record and evidence metadata subject to purpose and retention. Return success, safe partial response with coverage, or clearly explain abstention.

## 5. Ingestion and data model

![Event-driven indexing and revocation](indexing-and-revocation.svg)

A source document/version and authenticated tenant identify each chunk, embedding and graph edge. Use an operation key such as tenant + document/version + pipeline/embedding version. Commit a durable job state before committing output. Duplicate model invocations may still occur after a worker failure; external effects and published index generations must be idempotent. Outbox/CDC plus reconciliation detects gaps. Atomic index-generation promotion occurs only after schema, quality, ACL and completeness tests.

Data entities: Tenant, Principal, Entitlement, IntentContract, AgentVersion, PlanRun, NodeRun, ToolAction, Approval, DocumentVersion, Chunk, GraphEntity, GraphEdge, IndexGeneration, EvidenceRecord, ProcessingJob, Tombstone. Use relational authority where transactional state matters; vector/graph stores are derived or separately governed relationship authority, not automatic substitutes for source truth.

## 6. Deployment alternatives (choose deliberately)

| Alternative | Strength | Gaps / costs | When to choose |
|---|---|---|---|
| GCP primary; AWS and Azure local domains | Cloud Run/Workflows, AlloyDB, Spanner Graph or Vector Search primary; use cross-cloud adapters | Cross-cloud identity, private DNS/egress, broader SRE burden | GCP-first engineering team with existing separate AWS/Azure workloads |
| AWS primary; GCP/Azure local domains | ECS or EKS, Step Functions, Bedrock, Aurora and Neptune | Per-account/region model capabilities and consistency; federation overhead | AWS-dominant organization with sovereign domains elsewhere |
| Azure primary; GCP/AWS local domains | Entra, API Management, Container Apps/AKS, Foundry, AI Search | Entra federation scopes; service/SKU constraints, other-cloud operations | Microsoft-heavy enterprise with non-Azure workloads |
| Independent regional cells; replicated metadata only | Smaller blast radius, domain autonomy | More deployment/version coordination; central management needs explicit contract | Regulated or acquired business units |
| Single-cloud multi-region | Simpler operations and network model | Provider concentration and model choice constraints | Default until documented unmet requirement |
| Kubernetes portability layer | Control of runtime, deployment and model serving | Does not make managed databases, IAM or network semantics identical; GPU skills | Real need for standardized app runtime or owned model |
| Managed model gateway | Easier quotas and routing | Feature, SLA, region and policy constraints | Fits approved API model routes and identity controls |

## 7. Failure and gap register

| Scenario | Blast radius | Response | Residual gap / alternative |
|---|---|---|---|
| Shared gateway unavailable | Multiple domains | Local cell ingress or active/passive approved gateway | Regional design, DNS health and auth failover exercise |
| Identity issuer unavailable | New sessions, workload tokens | Short bounded valid token use; no fail-open | Identity HA/SLO and revocation policy |
| Central policy unreachable | New decisions | Local verified current policy within authorized TTL; deny if unknown/expired | Strong policy consistency vs availability |
| GCP model capacity exhausted | Permitted workloads using that endpoint | Shed load, queue async, authorized alternate model only | Behavioral + schema evaluation; cross-cloud export may be prohibited |
| Region failure with database lag | Tenant's active workload and recent writes | Fence old writer; switch approved replica only after integrity checks | RTO/RPO per authoritative store, cost of synchronous replication |
| Cross-cloud connectivity failure | Federated requests / evidence aggregation | Return authorized partial coverage or fail safely; local cells remain independent | Contract for missing sources, async eventual reporting |
| Stale vector/graph/cache rights | Domain data leakage | Deny old authorization namespace, invalidate/tombstone/reconcile | Freshness/access revocation SLA and negative tests |
| Poisoned graph or prompt | Wrong findings, tool calls | Quarantine affected version, reject malicious output/tool request | Source confidence, validation, independent evidence |
| Worker times out after external write | Unknown side-effect outcome | Reconcile action ID, no blind retry, compensate if valid | Tool-specific idempotency and reconciliation contract |
| Evidence pipeline outage | Traceability, compliance-critical actions | Bounded buffer or pause regulated actions per policy | Evidence retention, integrity and deletion compatibility |
| Model provider data policy changes | Affected deployments | Disable route, reassess vendor and residency, switch approved option | Contract inventory and change monitoring |

## 8. Hypothetical sizing exercise

Assumptions for learning: peak 100 RPS, average 3 seconds in system, 2 model calls per request, 1,500 input + 500 output tokens per call. Before retry and traffic distribution: 300 in-flight requests; 18M input TPM, 6M output TPM. If traffic splits 50%/30%/20% by domain, approximate input requirements 9M / 5.4M / 3.6M TPM; check actual independence, bursts, availability, quotas and model differences. Do not move data to another region just to consume spare tokens. Estimate cache validated hit rate, retry amplification, retrieval latency, network egress, index storage, and per-tenant cost attribution. Test 10x burst and one region down, then justify queue admission policy.

Use [capacity guide](../operations/CAPACITY.md), [failure modes](../operations/FAILURE-MODES.md), [cross-cloud gaps](../operations/CLOUD-DIFFERENCES.md) and [ADR template](../templates/ADR.md).

## 9. Assurance and lifecycle

Architecture artifacts: solution context and deployment diagram, data-flow and threat models, IAM role matrix, ranked design alternatives, ADRs, authorized endpoint list, data inventory, DPIA/legal applicability decision when needed, risk register, verification/eval suite, incident/DR runbook, evidence retention policy, cost and capacity model. Map TOGAF ADM, NIST AI RMF, OWASP, MITRE ATLAS, relevant privacy and AI law with the [crosswalk](../governance/FRAMEWORK-CROSSWALK.md). Do not assert certifications or legal compliance without independent applicable review and test evidence.

## 10. Implementation progression

1. Single domain: controlled chat, identity, trace, structured validator.
2. Event-driven knowledge ingestion with source-of-truth and versioned retrieval.
3. Introduce exact cache and evaluate semantic cache separately.
4. Governed intent/plan contracts; explicit tool adapters, approvals, rollback evidence.
5. Isolated tenant cells, private endpoints, tested regional recovery.
6. Add independent cloud domain only if required; connect federated evidence search with scoped identities.
7. Scale with load, fault injection, quality evaluation and continuous governance, not simply additional agents.

This capstone composes patterns 03, 07–16, 17, 19, 21, 24–32, 35 and 36. Read individual cloud files for service alternatives and component diagrams.


## Detailed incident playbook

[Six multi-cloud failure scenarios with fault map, diagnosis, mitigation, recovery and alternatives](../incidents/patterns/multi-cloud-capstone.md).
