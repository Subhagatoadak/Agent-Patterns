# Week 12 · Architecture governance, incident response and assurance

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

TOGAF, ArchiMate viewpoints, NIST, OWASP, MITRE ATLAS, ISO, GDPR, EU AI Act, DPDP, incident lifecycle. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 30 — Audit, evidence and AI trust control plane](../topics/30-audit-evidence-and-ai-trust-control-plane.md) · [Architecture](../../patterns/30-audit-evidence-and-ai-trust-control-plane/README.md) · [Incidents](../../incidents/patterns/30-audit-evidence-and-ai-trust-control-plane.md)
- [Topic 36 — Adversarial AI security and runtime containment](../topics/36-adversarial-ai-security-and-runtime-containment.md) · [Architecture](../../patterns/36-adversarial-ai-security-and-runtime-containment/README.md) · [Incidents](../../incidents/patterns/36-adversarial-ai-security-and-runtime-containment.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W12-01 · Integrated senior/principal design case

**Question:** Board requests 'compliant GenAI platform' for multiple jurisdictions and 500 intents; audit collector down and prompt injection tries privileged action. Design assurance architecture and explain obligations without claiming compliance.

**Model answer:** Use TOGAF ADM target/baseline/gaps and governance gates; NIST AI RMF outcome risk and NIST SP800-61r3 response lifecycle; OWASP LLM/agent/API risks and current ATLAS techniques, ISO management systems. Legal role/use-case classification (GDPR, EU AI Act, India DPDP where applicable) with counsel; data inventory/lawful basis/retention/rights and risk evidence. Model proposes, deterministic typed policy/tool scopes and approvals authorize; minimal signed/versioned evidence and local assurance with bounded buffer or pause evidence-required actions. Contain injected route, reconcile effects, preserve evidence, assess reportability independently. Verify negative tests, recovery and residual risk signoff. Capstone compare architectures on business requirements, cost, reliability and governance, not cloud preference.

### W12-02 · Tricky cross-question

**Question:** Audit logs immutable forever, so compliance guaranteed?

**Model answer:** No. Evidence integrity is one control; data minimization, lawful basis, retention, rights, oversight, technical docs and risk classification may apply, and immutability can conflict with deletion. Independent legal and security review plus measured assurance, not a checklist.

## Deliverable and scoring

Perform capstone architecture review: baseline/target, ADR, controls, threat model, evidence, legal applicability and residual risk.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- [B07 — Richards, Mark & Ford, Neal. Fundamentals of Software Architecture (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/) — Architecture characteristics, styles and engineering decisions.
- [B08 — Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.
- [B12 — The Open Group. TOGAF Standard — overview and authorized standard access.](https://help.opengroup.org/hc/en-us/articles/32726995273362-Understanding-the-TOGAF-Standard) — ADM, architecture governance and change management. Consult licensed standard access.

### Video series, recordings and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V09 — AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- [V22 — Microsoft — Make Azure AI Real](https://learn.microsoft.com/shows/make-azure-ai-real/) — Azure AI video series for applied implementation.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Primary docs and papers

- [R11 — NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) — AI risk management.
- [R12 — NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.
- [R13 — OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.
- [R14 — MITRE ATLAS](https://atlas.mitre.org/) — Threat-informed AI adversarial testing; verify current identifiers.
- [R15 — EU AI Act official text](https://eur-lex.europa.eu/eli/reg/2024/1689) — Legal analysis where applicable; consult current consolidated requirements.
- [R16 — GDPR official text](https://eur-lex.europa.eu/eli/reg/2016/679) — Privacy and processing requirements where applicable.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-12)
