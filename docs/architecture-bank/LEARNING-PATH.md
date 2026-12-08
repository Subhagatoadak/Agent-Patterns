# 12-week multi-cloud solution architect learning path

[Catalog](README.md) · **[Open the complete Solution Architect Academy](learning/README.md)** · [331-question master question bank](learning/MASTER-QUESTION-BANK.md) · [Reading/video bibliography](learning/BIBLIOGRAPHY.md)

Designed for deliberate study: each week produce a diagram, an ADR, a gap register, a capacity model and a failure test plan. Learn the same architecture contract on Google Cloud, AWS and Azure equally. No provider-first curriculum. Study the official docs rather than memorizing service brands.

| Week | Patterns | Focus | Deliverable |
|---|---|---|---|
| [1](learning/weeks/week-01.md) | 01, 02, 04 | API ingress, auth, request/deadline, sync vs async | Diagram and SLO for chat |
| [2](learning/weeks/week-02.md) | 03, 05, 06, 07 | Event bus vs queue vs log, ordering, replay, batch and CDC | Idempotent workflow state diagram |
| [3](learning/weeks/week-03.md) | 08, 09, 10 | Cache-aside, semantic matching, prompt-prefix reuse | Cache key design and isolation/freshness tests |
| [4](learning/weeks/week-04.md) | 11, 12, 14 | Chunking, embeddings, ANN vs lexical, reranking and multimodal | RAG evaluation set and sizing worksheet |
| [5](learning/weeks/week-05.md) | 13, 16, 31 | Ontology, graph/forest, entity resolution, preservation of access | Graph schema and multi-hop provenance |
| [6](learning/weeks/week-06.md) | 17, 18, 35 | SQL, document, object, vector, graph, cache, memory lifecycle | Polyglot data model and delete propagation |
| [7](learning/weeks/week-07.md) | 19, 20, 21 | Intent contracts, FSM, durable orchestration, fan-out, saga | State machine and side-effect approval |
| [8](learning/weeks/week-08.md) | 15, 22, 23 | Constrained agentic retrieval, protocol boundaries, evaluation | Bounded plan, tool capability and judge rubric |
| [9](learning/weeks/week-09.md) | 24, 25, 26 | AI gateway, multi-tenancy, private network, RBAC, rate limit | Landing-zone threat model and quota plan |
| [10](learning/weeks/week-10.md) | 27, 28, 34 | GPU serving, LLMOps, data/model lifecycle, releases | Model deployment, canary, rollback |
| [11](learning/weeks/week-11.md) | 29, 32, 33 | Multiregion DR, voice streaming and compound latency | RTO/RPO, critical path and failure injection |
| [12](learning/weeks/week-12.md) | 30, 36 + all | TOGAF ADM, NIST RMF, OWASP, ATLAS, privacy and legal classification | Enterprise risk/assurance design review |

## Progression rubric

1. Can explain each component and dependency in a diagram.
2. Can justify managed vs self-hosted, sync vs async, database choice and failure behavior.
3. Can quantify concurrency/token capacity, index storage and queue backlog, state assumptions.
4. Can defend security, ownership, data minimization and privacy lifecycle.
5. Can design GCP, AWS and Azure options independently, cite docs, and select among trade-offs.
6. Can write testable acceptance criteria and an incident/rollback/DR plan.

## Capstone

Design a multi-region enterprise AI platform with identity-aware gateway; intent registry; deterministic routing; bounded tool/agent runtime; event ingestion; hybrid and graph retrieval; tenant-specific data; model failover; audit/evidence plane. Requirements: 100 RPS illustrative peak, max 3 model calls/request, end-to-end deadline, per-tenant budget, authorization revocation, documented RTO/RPO and model release gate. Compare GCP, AWS, Azure plus a justified hybrid. Design for explicit risk classification and evidence, not automatic certification.


## Detailed practice library

- [Practical error/command troubleshooting (50 Q&A)](learning/OPS-ERRORS.md)
- [Scalability, robustness and NFR mastery (20 Q&A)](learning/SCALABILITY-ROBUSTNESS.md)
- [Governance and frameworks interview (15 Q&A)](learning/GOVERNANCE-INTERVIEW.md)
- [Integrated multi-cloud capstone interview (6 Q&A)](learning/MULTI-CLOUD-CAPSTONE-QUESTIONS.md)
- [Assessment rubric](learning/ASSESSMENT.md)
