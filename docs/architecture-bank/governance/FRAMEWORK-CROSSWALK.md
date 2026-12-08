# Architecture governance, risk, security and law
     
[Knowledge bank](../README.md) · [Threat model](THREAT-MODEL.md) · [Official sources F01–F21](../sources/README.md)

This is a practical architecture mapping, not legal advice or an attestation. TOGAF is an enterprise architecture method; OWASP and MITRE ATLAS are security knowledge bases; NIST and ISO are risk/management frameworks; GDPR, EU AI Act and applicable Indian privacy law are legal regimes. They are not interchangeable. A cloud feature, framework mapping or checklist does not establish certification or legal compliance. Always confirm the current text, territorial scope, role, use-case classification, dates and counsel's decision.

## 1. Enterprise architecture with TOGAF

| ADM activity | GenAI architecture deliverable | Decision gate |
|---|---|---|
| Preliminary | Architecture charter, capability map, principles, architecture board, data and AI ownership | Define governance authority and exception handling |
| A: Architecture vision | Business outcome, stakeholders, scope, baseline, value hypotheses, NFR envelope | Sponsor accepts measurable outcome and scope |
| B: Business architecture | Business process, domain boundary, approved intents, capability map, human accountability | Owner signs decision-rights and fallback paths |
| C: Information systems architecture | Data architecture, ontology, data flow, application contracts, lineage, authoritative stores | Data/solution architect approves data classification, interface and migration |
| D: Technology architecture | Cloud landing zone, network, identity, compute, model endpoint, queues, data stores, DR | Platform/security review with measured sizing |
| E: Opportunities and solutions | Candidate patterns, buy/build alternatives, reuse, work packages | Select solution with explicit trade-offs |
| F: Migration planning | Dependency map, sequencing, feasibility, costs, runway, rollback | Delivery sponsor approves migration plan |
| G: Implementation governance | Reference architecture, IaC, ADRs, acceptance tests, compliance evidence | Release only after risk and quality gates |
| H: Architecture change management | Model/prompt change procedure, deprecation, drift, incident improvements | Reassess baseline, target and roadmap |
| Requirements management | Traceability matrix linking stakeholder need ↔ architecture component ↔ verification evidence | New requirements update architecture contracts |

Study ArchiMate viewpoints for business, application, technology and motivation models; these SVGs are logical teaching views, not formal ArchiMate models. See F01–F02. Store baseline/target and gaps rather than confusing a diagram with an implementation.

## 2. NIST AI RMF and Generative AI Profile

| Function | Apply in an architecture | Evidence and failure test |
|---|---|---|
| Govern | Risk ownership, acceptable use, exceptions, supplier management, model inventory, training | Signed owners, versioned policy, decision log; revoked deployment denied |
| Map | Context of use, intended users, impact, data classification, misuse and affected groups | Use-case assessment, system boundary, data flows, stakeholder review |
| Measure | Golden-set evaluation, fairness where relevant, grounding, safety, robustness, security and privacy metrics | Reproducible test report, red-team results; evaluate across subgroups |
| Manage | Mitigate identified risks, deploy controls, monitor and respond, remediation and retirement | Gated releases, incident logs, rollback evidence, residual-risk approval |

GenAI profile (NIST AI 600-1): evaluate confabulation, privacy, harmful bias and homogenization, information integrity/security, intellectual property, human-AI configuration, dangerous or abusive content, and supply-chain integration, as relevant. Track risk owners and measurable controls rather than assuming all profile considerations apply to every use case. See F03–F04.

Supplement with NIST CSF 2.0 (Govern, Identify, Protect, Detect, Respond, Recover) for cyber operations and SSDF for secure development (F16–F17). Use dependency pinning, SBOM, vulnerability scanning, signed artifacts, isolated build and patch SLAs.

## 3. OWASP LLM application risk mapping

| Risk area | Primary architecture control | Acceptance test |
|---|---|---|
| Prompt injection | Untrusted text/data distinction; policy enforcement outside model; restricted tool permissions | Injection corpus cannot trigger forbidden tool call |
| Sensitive information disclosure | ACL-aware retrieval, output screening, minimal logs, data loss prevention | Canary secrets and other-tenant data never returned |
| Supply chain | Approved model/data/tool registry; provenance and SBOM; signed artifact or pinned digest | Unapproved artifact cannot enter production |
| Data/model poisoning | Source trust, dataset/version lineage, staged index, human validation | Poisoned document or entity cannot alter trusted instruction or authority |
| Improper output handling | Structured schema, escaping, query AST validation, no eval | Malicious generated SQL/HTML/code denied or safely encoded |
| Excessive agency | Explicit task plan, least privilege, action limits, approval gate | Agent cannot change scope or execute external writes without approval |
| System prompt leakage | No secrets in prompts; secrets held in vault; output monitoring | Extracted prompt cannot grant privileged access or reveal credentials |
| Vector/embedding weaknesses | Per-user filters before candidate ranking; version isolation; ACL negative tests | Unauthorized similar chunk, graph edge and cache entry are not returned |
| Misinformation | Evidence/citations, objective validators, calibrated abstention, quality review | Unsupported answer fails evaluation or is labeled uncertain |
| Unbounded consumption | Input/output limits, quota, budgets, timeouts, concurrency admission | Adversarial loop or long input cannot exceed bounded cost |

Consult actual editions F05–F06; agentic application risks additionally involve goal hijacking, tool misuse, identity/privilege abuse, supply chain, unexpected code execution, poisoned memory/context, inter-agent communication, cascading failures, human trust exploitation and rogue agents. Translate each to concrete threats, not a decorative checklist. OWASP API Security and ASVS (F18–F19) also cover ordinary API/app security.

## 4. MITRE ATLAS threat-informed design

Select relevant current techniques from the live ATLAS matrix (F07). Do not guess technique IDs or equate tactics with controls.

| Attack surface / adversary behavior | Prevention | Detection / containment |
|---|---|---|
| Reconnaissance / endpoint probing | Access control, rate limits, inventory hygiene | Endpoint anomaly and unusual tool-discovery metrics |
| Adversarial prompts and crafted retrieved content | Separate instructions from evidence; schema and tool policy; sanitize/validate | Adversarial evaluation and denial logs; pause affected tool |
| Model or data supply chain compromise | Dependency, image, model and dataset provenance; allowlist | Signature/manifest mismatch; disable version and rollback |
| Poisoning or persistent memory manipulation | Source review, confidence, immutable source refs, controlled memory writes | Drift, suspicious writes and conflicting sources; rebuild approved index |
| Credential or tool abuse | Short-lived workload identity, no tokens in prompts, egress controls | Correlation of identity, action, target and approval; revoke identity |
| Data exfiltration | Tenant-aware retrieval, content controls, network segmentation | DLP canaries, unexpected outbound traffic; isolate runtime |
| Model service/resource denial | Per-tenant quotas, concurrency limits, circuit breaker | Queue age and token anomaly; shed load |
| Impact on business decision | Human review, independent deterministic checks, reproducible evidence | Audit trail and decision reversal/reconciliation |

ATLAS evolves. Record technique name/ID, edition/date, scenario, mitigations and test evidence in a threat model, only after checking the source.

## 5. GDPR architecture checklist (where applicable)

| Article / principle | Implementation question | Evidence |
|---|---|---|
| Art. 5 | Purpose limitation, minimization, accuracy, storage limitation, integrity/accountability: why is each field retained? | Data classification, field-level retention, control tests |
| Art. 6 and 9 (where applicable) | What documented lawful basis applies; is special-category data processed and permitted? | Controller/legal assessment; consent records when consent is the applicable basis |
| Arts. 12–22 | Can data subject rights, including access/correction/erasure/restriction and applicable automated decision safeguards, be supported? | Request workflow; propagate correction/deletion to object, vector, graph, logs and cache within applicable exceptions |
| Art. 25 | Is privacy designed in and defaults minimize processing? | Data-flow review, tenant isolation, masking, opt-in durable memory |
| Art. 28 | Is the processor/subprocessor arrangement and instruction boundary defined? | Contract and approved vendor list |
| Art. 30 | Are required processing records maintained? | Data processing register, system inventory |
| Art. 32 | Are risk-appropriate security, availability, recovery and regular testing in place? | Encryption, least privilege, backup restoration, tests |
| Arts. 33–34 | Can the organization detect, assess and report relevant personal-data breaches? | Incident runbook, timestamps, evidence preservation |
| Art. 35 | Is a DPIA required and completed before relevant high-risk processing? | DPIA decision and review |
| Arts. 44 onward | Is international transfer permitted with appropriate safeguards where required? | Verified region/data flow, processor terms and legal transfer assessment |

Read the consolidated official legislation F10, not this engineering summary. Raw conversation storage is not inherently prohibited by GDPR in every case; lawful basis, purpose, minimization, transparency, retention and rights matter. A consented, minimal business record can be preferable for some purposes but remains subject to assessment. Hashes, embeddings and logs are not necessarily anonymous.

## 6. EU AI Act (where applicable)

1. Identify the actor: provider, deployer, importer/distributor or other actor; assess if developing/providing a general-purpose AI model creates distinct duties. The application and model can have different obligations.
2. Classify intended use and jurisdiction. Check prohibited practices (Art. 5), high-risk classification (Art. 6 and relevant annexes), and transparency obligations (Art. 50). A chatbot is not automatically high-risk; classification depends on application context.
3. Check current effective dates, amendments, transition and guidance at F08–F09; verify GPAI obligations F13. Do not infer all provisions apply on a single date.
4. For relevant high-risk AI, translate applicable provider requirements (e.g. risk management Art. 9, data governance Art. 10, technical documentation Art. 11, record-keeping Art. 12, transparency/info to deployers Art. 13, oversight Art. 14, accuracy/robustness/cybersecurity Art. 15) into architecture requirements and evidence. Deployer obligations (e.g. Art. 26) require their own analysis.

| Engineering artifact | Evidence example |
|---|---|
| Risk-management design | Risk register, mitigation acceptance, post-market monitoring plan where applicable |
| Data/quality design | Data lineage, versioned dataset, representativeness and quality tests |
| Technical documentation | Intended use, architecture, model/tool dependencies, evaluation, limitations |
| Traceability | Versioned event records and controlled retention, without indiscriminate raw logging |
| Human oversight | Meaningful review, override, stop/kill switch, training |
| Robustness & cyber | Reliability targets, model/provider fallback, adversarial tests, incident response |
| Transparency | AI interaction disclosure or other applicable requirements; output provenance policy |

Keep legal classification and legal sign-off independently from engineering review. The architecture bank cannot assert compliance.

## 7. ISO management system integration

- ISO/IEC 42001 (F11): AI management system, leadership/accountability, documented policies, objectives, lifecycle responsibilities and improvement. Create system inventory, risk register, control evidence, audit and management review.
- ISO/IEC 23894 (F12): AI risk management guidance; identify/analyze/evaluate/treat/monitor context-specific risks.
- ISO/IEC 27001 (F14): information security management system, risk treatment and documented controls; secure identities, assets, dependencies and operational response.
- ISO/IEC 27701 (F15): privacy information management. Map privacy governance and controller/processor workflows.
- Obtain authorized copies where needed; do not claim conformance to inaccessible text or reproduce standards. Certification is separate from a design crosswalk.

## 8. India privacy obligations

For India-related processing, examine applicability and commencement of the Digital Personal Data Protection Act and Rules and official notifications (F20–F21), along with sector-specific obligations. Design for clear notices, documented processing purpose and permissions, rights/requests, retention and deletion, security safeguards, breach response and vendor governance as applicable. Check timelines and exemptions with counsel; requirements may differ from GDPR. Never treat GDPR or an AI Act checklist as a substitute.

## 9. Gate-to-evidence crosswalk

| Release gate | TOGAF | NIST AI RMF | Security framework | Legal/privacy evidence if applicable |
|---|---|---|---|---|
| Problem/intended use | A, B | Govern, Map | Threat boundary | Role / lawful basis / AI risk classification |
| Data & design | C, D | Map, Measure | OWASP vector, privacy, identity; ATLAS poisoning | Data lineage, DPIA decision, data governance |
| Security and release | G | Measure, Manage | OWASP tests, ATLAS red-team, SSDF | Technical documentation, appropriate controls |
| Runtime | G, H | Manage | CSF response/recovery | Retention, incident record, oversight |
| Change | H | Govern, Map, Measure | Revalidate new attack surfaces | Material-change assessment and remediation |

For every control record: control ID, applicability, owner, design component, verification test and evidence location, status, residual risk, reviewer, date and renewal trigger.


## Incident response framework integration

The [incident response library](../incidents/README.md) adds 114 hypothetical incident scenarios, cross-mapped to relevant AI RMF, NIST CSF/SP 800-61r3, TOGAF governance/change, OWASP risk areas, candidate ATLAS adversarial behaviors, and conditional legal/privacy assessment. [Response lifecycle](../incidents/RESPONSE-LIFECYCLE.md) turns those controls into detection, triage, containment, recovery, evidence and postmortem actions. [Official NIST SP 800-61r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final). Reportability and framework applicability require independent assessment.
