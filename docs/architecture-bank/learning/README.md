# Cloud-neutral GenAI Solution Architect Academy

[Architecture bank](../README.md) · [Original learning roadmap](../LEARNING-PATH.md)

One-stop self-study and interview preparation for architecture, cloud infrastructure, GenAI/LLMOps, distributed data, NFR, incidents, risk and assurance. **Cloud-neutral:** learn one business/engineering contract, map to Google Cloud, AWS and Azure equally and evaluate actual provider differences; no provider-first curriculum. All examples are illustrative; no production behavior, provider quotas or compliance is guaranteed.

## Start here

- **[Master question bank — 331 worked Q&A](MASTER-QUESTION-BANK.md)**: every question and model answer in one Markdown file; use for revision and interviews.
- [Practical errors and commands — 50 troubleshooting cases](OPS-ERRORS.md): Linux (including df hang), containers, networking, DB, queues, CI/CD, AI, security.
- [Scalability, robustness, resilience and NFR mastery — 20 questions](SCALABILITY-ROBUSTNESS.md): sizing, quotas, bottleneck, tail latency, safe degradation, failure domains, cost, load tests.
- [Framework and governance interview — 15 questions](GOVERNANCE-INTERVIEW.md): TOGAF, NIST, OWASP, MITRE ATLAS, GDPR, AI Act, ISO, DPDP and assurance.
- [Six multi-cloud capstone questions](MULTI-CLOUD-CAPSTONE-QUESTIONS.md) · [Integrated architecture capstone](../capstone/README.md).
- [Bibliography — 78 curated books, video/course and primary reading entries](BIBLIOGRAPHY.md) (additional sources in architecture/incident libraries).
- [Interview scoring, answer framework and study schedule](ASSESSMENT.md).

## 12-week curriculum — detailed modules and weekly design defense

| Week | Study guide | Topic lessons | Deliverable |
|---|---|---|---|
| 01 | [API ingress, identity, request budgets and sync/async](weeks/week-01.md) | [01](topics/01-synchronous-genai-api.md) · [02](topics/02-streaming-conversational-assistant.md) · [04](topics/04-asynchronous-genai-job-queue.md) | Design a chat + async job API: sequence diagram, SLO, token/concurrency model, safe cancellation and error contract. |
| 02 | [Event-driven architecture, streams, batch and CDC](weeks/week-02.md) | [03](topics/03-event-triggered-file-processing.md) · [05](topics/05-streaming-event-enrichment.md) · [06](topics/06-scheduled-batch-inference.md) · [07](topics/07-cdc-driven-incremental-indexing.md) | Build synthetic event pipeline with source versions, idempotency ledger, duplicate/reorder test, DLQ and replay plan. |
| 03 | [Exact, semantic and model context caching](weeks/week-03.md) | [08](topics/08-exact-response-cache.md) · [09](topics/09-semantic-response-cache.md) · [10](topics/10-prompt-prefix-context-caching.md) | Build cache-key scope and version design; compare precision, hit/latency economics, invalidation and stampede behavior. |
| 04 | [RAG, hybrid ranking and multimodal evidence](weeks/week-04.md) | [11](topics/11-baseline-vector-rag.md) · [12](topics/12-hybrid-rag-with-reranking.md) · [14](topics/14-multimodal-document-rag.md) | Create labeled evaluation set, estimate embedding index storage, draw ingestion/query flows and test citation/ACL. |
| 05 | [GraphRAG, federated knowledge forests and ingestion lineage](weeks/week-05.md) | [13](topics/13-graphrag-and-knowledge-graph.md) · [16](topics/16-federated-retrieval-and-knowledge-forest.md) · [31](topics/31-ai-knowledge-ingestion-and-data-lineage.md) | Design ontology and versioned entity/edge provenance, bounded graph traversal, distributed retrieval and lineage. |
| 06 | [Databases, polyglot consistency, text-to-SQL and memory](weeks/week-06.md) | [17](topics/17-governed-text-to-sql-and-bi.md) · [18](topics/18-long-term-memory-with-consent.md) · [35](topics/35-polyglot-persistence-for-enterprise-ai.md) | Design canonical schema, semantic metrics, read-only query guard, deletion propagation and recovery manifest. |
| 07 | [Governed intent contracts, FSM, worker orchestration and saga](weeks/week-07.md) | [19](topics/19-deterministic-intent-routing-and-workflow-fsm.md) · [20](topics/20-hierarchical-orchestrator-worker.md) · [21](topics/21-durable-approval-and-saga-workflow.md) | Draw typed FSM/DAG, status and approval contract, budget, timeout and uncertain-side-effect reconciliation. |
| 08 | [Agentic retrieval, protocol trust and evaluator design](weeks/week-08.md) | [15](topics/15-agentic-retrieval-with-bounded-search.md) · [22](topics/22-mcp-a2a-controlled-integration.md) · [23](topics/23-reflection-evaluator-and-consensus.md) | Define plan contract, registered tool schema, scoped delegation, judge confusion matrix and adversarial tests. |
| 09 | [Model gateway, tenant isolation and private landing zones](weeks/week-09.md) | [24](topics/24-enterprise-model-gateway-with-routing-and-circuit-breaking.md) · [25](topics/25-multi-tenant-ai-saas-with-isolation.md) · [26](topics/26-private-network-and-zero-trust-ai-landing-zone.md) | Design multi-tenant gateway + cell layout with IAM, VPC/VNet, private DNS, quotas, fallback registry and threat model. |
| 10 | [GPU inference, model lifecycle and LLMOps](weeks/week-10.md) | [27](topics/27-self-hosted-gpu-inference-on-kubernetes.md) · [28](topics/28-llmops-release-and-evaluation-pipeline.md) · [34](topics/34-model-fine-tuning-and-deployment.md) | Create GPU memory/throughput model, release manifest, independent eval, canary, rollback and runtime diagnostics. |
| 11 | [Multi-region DR, compound AI and realtime voice](weeks/week-11.md) | [29](topics/29-multi-region-availability-and-disaster-recovery.md) · [32](topics/32-high-throughput-compound-ai-system.md) · [33](topics/33-real-time-multimodal-voice-ai.md) | Draw dependency failure domains, RTO/RPO and critical path; test failover, partial/degraded response and cancellation. |
| 12 | [Architecture governance, incident response and assurance](weeks/week-12.md) | [30](topics/30-audit-evidence-and-ai-trust-control-plane.md) · [36](topics/36-adversarial-ai-security-and-runtime-containment.md) | Perform capstone architecture review: baseline/target, ADR, controls, threat model, evidence, legal applicability and residual risk. |

## Study repository cross-links

- [36 architecture families, 108 provider blueprints and diagrams](../README.md)
- [114 incident scenarios and blast-radius maps](../incidents/README.md)
- [Read-only cloud diagnostics](../incidents/CLOUD-DIAGNOSTICS.md)
- [Service and database matrix](../operations/SERVICE-AND-DATA-MATRIX.md) · [Cloud semantic differences/gaps](../operations/CLOUD-DIFFERENCES.md)
- [Governance and framework crosswalk](../governance/FRAMEWORK-CROSSWALK.md) · [AI threat model](../governance/THREAT-MODEL.md)
- [Capacity worksheet](../operations/CAPACITY.md) · [ADR](../templates/ADR.md) · [Gap register](../templates/GAP-REGISTER.md) · [Design review](../templates/DESIGN-REVIEW.md)

## What is inside the 331 Q&A?

216 topic questions (36×6: scenario, principal-level, tricky interview and three incident drills), 24 integrated weekly questions (12×2), six capstone incidents, 50 practical diagnostics, 20 scalability/NFR questions and 15 framework/governance questions. The initial incident catalog is used intentionally as incident-drill source; answers add the learning framing, safe fallback and decision logic. This is a curated knowledge bank, not an exhaustive list of every possible failure.

## How to use

Study the principle → draw three alternatives → calculate scale → introduce fault → reason about fallback → defend risk and evidence. Every design answer must state assumptions; never confuse a service list with a defensible architecture. The material is versioned with existing repo and does not require a cloud subscription to study or mock-test.
