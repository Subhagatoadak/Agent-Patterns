# Week 11 · Multi-region DR, compound AI and realtime voice

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Tail latency, resilience, throughput, writer fencing, identity, region constraints and voice turn safety. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 29 — Multi-region availability and disaster recovery](../topics/29-multi-region-availability-and-disaster-recovery.md) · [Architecture](../../patterns/29-multi-region-availability-and-disaster-recovery/README.md) · [Incidents](../../incidents/patterns/29-multi-region-availability-and-disaster-recovery.md)
- [Topic 32 — High-throughput compound AI system](../topics/32-high-throughput-compound-ai-system.md) · [Architecture](../../patterns/32-high-throughput-compound-ai-system/README.md) · [Incidents](../../incidents/patterns/32-high-throughput-compound-ai-system.md)
- [Topic 33 — Real-time multimodal voice AI](../topics/33-real-time-multimodal-voice-ai.md) · [Architecture](../../patterns/33-real-time-multimodal-voice-ai/README.md) · [Incidents](../../incidents/patterns/33-real-time-multimodal-voice-ai.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W11-01 · Integrated senior/principal design case

**Question:** Multi-region compound voice AI has 99.95% request success target, p95 first audio 1.5s, RPO 1 min/RTO 15 min. Primary region outage and standby replica lag 7 min; standby provider latency high. Design failover and degradation.

**Model answer:** Do not promote stale writer silently; fence old primary, determine authoritative log and RPO gap, recovery plan/approved read-only mode. Validate standby capacity, model language/schema, region/data policy, IAM and private endpoints; if not safe, queue or abstain/text fallback. Compound critical path allocate budget, parallel optional work, bounded retries, independent cells. Voice turn latency/jitter/VAD/cancel confirmation and recording policy; measure end-to-end p95 and missing evidence. DR timed restore and negative rights tests; report actual RPO/RTO and error budget, not fictional success.

### W11-02 · Tricky cross-question

**Question:** If active-active app nodes operate normally but identity issuer down, are users fully served?

**Model answer:** No. New sessions/tokens may fail; use still-valid scoped tokens only per approved bounded policy, do not fail open. Independent identity availability and safe revocation needed.

## Deliverable and scoring

Draw dependency failure domains, RTO/RPO and critical path; test failover, partial/degraded response and cancellation.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- [B08 — Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.

### Video series, recordings and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V08 — AWS — Multi-Region Disaster Recovery](https://aws.amazon.com/video/watch/c24c182eefd/) — Regional failure and recovery design.
- [V15 — Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- [V17 — MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.

### Primary docs and papers

- [R01 — Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- [R02 — AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- [R03 — Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- [R44 — Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.
- [R12 — NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-11)
