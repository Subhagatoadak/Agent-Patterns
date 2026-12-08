# Week 09 · Model gateway, tenant isolation and private landing zones

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Model conformance, cost/tenant attribution, isolation, network security and fail-closed fallback. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 24 — Enterprise model gateway with routing and circuit breaking](../topics/24-enterprise-model-gateway-with-routing-and-circuit-breaking.md) · [Architecture](../../patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/README.md) · [Incidents](../../incidents/patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking.md)
- [Topic 25 — Multi-tenant AI SaaS with isolation](../topics/25-multi-tenant-ai-saas-with-isolation.md) · [Architecture](../../patterns/25-multi-tenant-ai-saas-with-isolation/README.md) · [Incidents](../../incidents/patterns/25-multi-tenant-ai-saas-with-isolation.md)
- [Topic 26 — Private network and zero-trust AI landing zone](../topics/26-private-network-and-zero-trust-ai-landing-zone.md) · [Architecture](../../patterns/26-private-network-and-zero-trust-ai-landing-zone/README.md) · [Incidents](../../incidents/patterns/26-private-network-and-zero-trust-ai-landing-zone.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W09-01 · Integrated senior/principal design case

**Question:** A 500-tenant AI gateway uses three clouds; primary quota fails, fallback supports only 60% capacity, 10 regulated tenants local-only, private DNS failure in one cell. Design response and sizing.

**Model answer:** Identify impact per tenant/region/model. Break failing route, cap global retries, per-tenant tokens/concurrency/fair queue; reserve critical capacity, shed optional work. Evaluate allowlisted fallback by residency/model capability/schema/capacity/quality and deadline, deny local-only data export. Private DNS repair from affected workload, no public bypass. Silo/bridge high-risk and pool lower-risk based on isolation, independent cells and scoped identities. Track cost/usage and negative cache/retrieval tests. Consider one-cloud multi-region or approved local model to reduce complexity.

### W09-02 · Tricky cross-question

**Question:** Gateway itself is single point; fallback only model. Is system resilient?

**Model answer:** No. Map edge, identity, policy, database, DNS, telemetry and endpoint dependencies; independent cell ingress and regional health, signed current policy or fail closed, tested backup and RTO/RPO.

## Deliverable and scoring

Design multi-tenant gateway + cell layout with IAM, VPC/VNet, private DNS, quotas, fallback registry and threat model.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- [B08 — Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.

### Video series, recordings and courses

- [V03 — Google Skills — Professional Cloud Architect learning path](https://www.skills.google/paths/12?locale=en) — Video/course/lab path; account/subscription may be needed.
- [V09 — AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- [V14 — Microsoft — MCP tools in Azure API Management](https://learn.microsoft.com/lv-lv/shows/azure-friday/mcp-tools-in-azure-api-management-secure-govern-and-scale-your-ai-workflows/) — Secure and govern tool integration.
- [V16 — Microsoft Learn — training for solution architects](https://learn.microsoft.com/en-us/training/career-paths/solution-architect) — Provider learning path and courses.

### Primary docs and papers

- [R01 — Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- [R02 — AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- [R03 — Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- [R42 — Azure gateway in front of Foundry model backends](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend) — Model gateway and routing.
- [R43 — AWS multi-tenant GenAI gateway](https://aws.amazon.com/solutions/multi-tenant-generative-ai-gateway-with-cost-and-usage-tracking-on-aws/) — Model gateway and cost.
- [R44 — Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-09)
