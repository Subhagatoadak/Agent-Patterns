# Topic 30 · AI trust evidence and assurance

[Course index](../README.md) · [Week 12](../weeks/week-12.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Evidence plane records minimal decision proof: run/intent, versions, data lineage, policy/validation, approvals, outcome and correlation. Immutable audit requires careful retention and access; raw prompts are not the same as evidence. Distinguish logging from audit completeness.

**Architecture use case:** Collect proof of decisions, policy checks, data lineage and model versions.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/30-audit-evidence-and-ai-trust-control-plane/gcp.md) · [Diagram](../../patterns/30-audit-evidence-and-ai-trust-control-plane/gcp.svg) | [Blueprint](../../patterns/30-audit-evidence-and-ai-trust-control-plane/aws.md) · [Diagram](../../patterns/30-audit-evidence-and-ai-trust-control-plane/aws.svg) | [Blueprint](../../patterns/30-audit-evidence-and-ai-trust-control-plane/azure.md) · [Diagram](../../patterns/30-audit-evidence-and-ai-trust-control-plane/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/30-audit-evidence-and-ai-trust-control-plane/README.md) · [Incident runbook](../../incidents/patterns/30-audit-evidence-and-ai-trust-control-plane.md) · [Fault-location image](../../incidents/patterns/30-audit-evidence-and-ai-trust-control-plane.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T30-01 · Worked architecture scenario

**Question:** One million runs/day, 2 KB evidence/run, retention 90 days, 2 copies. Estimate raw storage and what not to log.

**Model answer:** 1M×2KB×90×2≈360GB decimal raw; index/metadata, compression, replication and log ingestion extra. Keep only purpose-limited redacted fields, hashes where appropriate (not automatically anonymous), reference to approved source/records, no tokens or unnecessary raw conversations. Establish retention policy, access, evidence sequence checks and deletion exceptions; evaluate regulated action evidence gate.

### T30-02 · Principal / staff-level design

**Question:** Design assurance across three clouds; evidence must be verifiable, local data must remain local, central reporting available.

**Model answer:** Local auditable events with stable correlation, immutable version/digest, bounded outbox and retention; central aggregate approved metadata only, signed references/integrity where justified and appropriate key management. Verify completeness against authoritative ledger, not just logs. If collector down buffer bounded locally or pause evidence-critical actions. Threat model tampering, repudiation, privacy; separate permissions for audit and operations. Map TOGAF/NIST/OWASP/ATLAS and legal applicability, not assert certification.

### T30-03 · Tricky interview question

**Question:** Hashing every prompt and storing forever makes GDPR compliance automatic?

**Model answer:** No. Hashes may still identify/link individuals; storage purpose, lawful basis, minimization, retention, rights and security depend on context. Immutable retention can conflict with deletion obligations; legal assessment and controlled exceptions.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T30-04 · P1 incident interview — Missing or tampered evidence for high-risk decisions

**Question:** You own this architecture. Symptom: Sequence gap, failed signature/integrity check, missing run/policy ID. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Async evidence drop, permission or retention error, manual modification.

- **Impact / blast radius:** Assurance/audit trail; downstream release or legal review.
- **Diagnose safely:** Compare run ledger with evidence events, integrity/digest and delivery lag; identify exact affected runs.
- **Contain / immediate mitigation:** Pause evidence-critical actions or switch approved bounded buffer; protect available records.
- **Recovery and fallback:** Reconcile from authoritative records only, mark irrecoverable gaps; do not fabricate evidence. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Transactional outbox, immutable/purpose-limited archive, integrity checks and completeness alarms.
- **Architectural alternative:** Synchronous durable evidence before critical action.
- **Verification challenge:** Drop evidence event or alter test digest; verify gap detection and action gate.
- **Risk / governance:** Supply-chain risk; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T30-05 · P0 incident interview — Audit log stores raw secrets or personal data unnecessarily

**Question:** You own this architecture. Symptom: DLP canary, secret or raw sensitive field detected in trace. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Overbroad request logging, unredacted provider response or debug mode.

- **Impact / blast radius:** Logs, monitoring access, retention and privacy exposure.
- **Diagnose safely:** Trace logging schema and access history, classify fields, retention and recipients; avoid copying raw secret.
- **Contain / immediate mitigation:** Disable unsafe log source, restrict access, rotate exposed credentials and involve privacy owner.
- **Recovery and fallback:** Remove/retain affected data only under applicable policy/legal direction; verify redaction and access. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Allowlisted evidence fields/hashes where appropriate, redaction at source, log access/retention review.
- **Architectural alternative:** Minimal business record and scoped metadata rather than raw conversation archive.
- **Verification challenge:** Insert synthetic secrets/PII in test payload; prove logs never contain them.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T30-06 · P1 incident interview — Decision cannot be reproduced because contract versions missing

**Question:** You own this architecture. Symptom: Run trace lacks exact prompt/model/policy/index or tool version. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Logs use mutable aliases and incomplete evidence schema.

- **Impact / blast radius:** Affected decisions and investigation integrity.
- **Diagnose safely:** Compare active deployment timeline, immutable registry and run evidence fields.
- **Contain / immediate mitigation:** Suspend new evidence-critical decisions if provenance incomplete; flag affected historical records.
- **Recovery and fallback:** Restore versioned manifest; reconstruct only where verifiable; document unknowns. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Record version/digest, correlation, data lineage and evaluation; retention and access policy.
- **Architectural alternative:** Deterministic workflow with minimal versioned facts.
- **Verification challenge:** Change model/prompt alias during test and require immutable run provenance.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Simulate evidence outage, tampered digest and synthetic secret in log; verify integrity/completeness and redaction.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B06 — Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- [B07 — Richards, Mark & Ford, Neal. Fundamentals of Software Architecture (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/) — Architecture characteristics, styles and engineering decisions.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V09 — AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- [V22 — Microsoft — Make Azure AI Real](https://learn.microsoft.com/shows/make-azure-ai-real/) — Azure AI video series for applied implementation.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R11 — NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) — AI risk management.
- [R12 — NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.
- [R13 — OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.
- [R14 — MITRE ATLAS](https://atlas.mitre.org/) — Threat-informed AI adversarial testing; verify current identifiers.
- [R15 — EU AI Act official text](https://eur-lex.europa.eu/eli/reg/2024/1689) — Legal analysis where applicable; consult current consolidated requirements.
- [R16 — GDPR official text](https://eur-lex.europa.eu/eli/reg/2016/679) — Privacy and processing requirements where applicable.

[Week 12 full bibliography](../BIBLIOGRAPHY.md#week-12) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
