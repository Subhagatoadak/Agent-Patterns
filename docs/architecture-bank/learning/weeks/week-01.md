# Week 01 · API ingress, identity, request budgets and sync/async

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Ingress/compute scaling, request vs token quotas, streaming, job ledger and controlled error semantics. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 01 — Synchronous GenAI API](../topics/01-synchronous-genai-api.md) · [Architecture](../../patterns/01-synchronous-genai-api/README.md) · [Incidents](../../incidents/patterns/01-synchronous-genai-api.md)
- [Topic 02 — Streaming conversational assistant](../topics/02-streaming-conversational-assistant.md) · [Architecture](../../patterns/02-streaming-conversational-assistant/README.md) · [Incidents](../../incidents/patterns/02-streaming-conversational-assistant.md)
- [Topic 04 — Asynchronous GenAI job queue](../topics/04-asynchronous-genai-job-queue.md) · [Architecture](../../patterns/04-asynchronous-genai-job-queue/README.md) · [Incidents](../../incidents/patterns/04-asynchronous-genai-job-queue.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W01-01 · Integrated senior/principal design case

**Question:** Design an internal GenAI assistant with 120 RPS peak, average 2s, 1 model call per request (1,500 input, 500 output), 20 concurrent slots/replica and 65% target utilization. It offers streamed chat and asynchronous report generation. Draw contracts and justify capacity.

**Model answer:** 240 average in-flight, 10.8M input TPM, 3.6M output TPM; ceil(240/13)=19 app replicas starting estimate. Model quota and stream duration may dominate, so segment interactive and async workload, reserve model capacity, gateway identity/tenant quota, deadline/trace, schema validator and redacted evidence. Streaming SSE use heartbeat/cancel/final event; async 202 with durable job ID, queue and ledger. Choose Cloud Run/ECS/Container Apps or GKE/EKS/AKS by actual behavior, managed gateway/model options, not arbitrary preference. Failure test 429, 502, partial stream, crash after commit, approved fallback only; validate p95/TTFT/semantic success.

### W01-02 · Tricky cross-question

**Question:** Product insists on a synchronous 30-second request with 5-second deadline. What do you negotiate?

**Model answer:** Requirements conflict. User-facing 202/job ID or streaming progress (not falsely claiming completion), shorten/simplify computation, cache eligible results or change SLO. Keep hard deadline and cancellation; don't raise timeouts as a substitute for capacity.

## Deliverable and scoring

Design a chat + async job API: sequence diagram, SLO, token/concurrency model, safe cancellation and error contract.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- [B08 — Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.
- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

### Video series, recordings and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V05 — AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Primary docs and papers

- [R01 — Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- [R02 — AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- [R03 — Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- [R04 — Google Cloud generative AI architecture guides](https://docs.cloud.google.com/architecture/genai-overview) — Provider GenAI reference architectures.
- [R05 — AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/) — GenAI workload review.
- [R06 — Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) — Architecture and AI reference designs.
- [R20 — curl command manual](https://curl.se/docs/manpage.html) — HTTP/TLS timing and timeout flags.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-01)
