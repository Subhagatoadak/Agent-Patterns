# Enterprise architecture, responsible AI and security interview defense

[Course index](README.md) · [Existing framework handbook](../governance/FRAMEWORK-CROSSWALK.md) · [Threat model](../governance/THREAT-MODEL.md)

These questions connect architecture with evidence, residual risks and legal applicability, not memorized acronyms. Frameworks and laws have different purposes; consult current primary sources, authorized standards and legal counsel. No compliance attestation.

### GOV-01 · TOGAF

**Question:** Sponsor says architecture completed because a cloud diagram exists. What deliverables are missing?

**Model answer:** A diagram is a viewpoint, not complete enterprise architecture. Use ADM: preliminary principles/ownership; A vision/stakeholders/outcomes; B business process/capabilities; C data/application contracts and lineage; D technology/security/NFR; E/F candidate alternatives, work packages/migration; G implementation governance evidence/tests and exception process; H lifecycle/change. Requirements management traces requirement→component→acceptance evidence. Record baseline, target, gap and ADR; review change triggers.

### GOV-02 · TOGAF

**Question:** A business wants new agent every day, platform team says no. What governance compromise?

**Model answer:** Separate stable typed capabilities from approved business intents, versioned registry and reusable architecture building blocks. Establish change lanes by risk: low-risk prompt changes with bounded evaluation, new tool/data access via architecture/security review, material change requires updated risk/ADR. Use design authority and exceptions with owner/expiry; don't confuse speed with approval bypass.

### GOV-03 · NIST AI RMF

**Question:** An LLM response passes quality eval but discloses a previously revoked source. Map the four functions.

**Model answer:** Govern assigns risk owner, policy and escalation; Map identifies use, affected users and data/ACL threat; Measure verifies negative access, revocation time, scope and evidence; Manage contains unsafe index/cache, reconciles source/tombstones, restores after tests, tracks residual risk. Quality metric passing cannot override authority; measure privacy and safety separately. AI RMF is voluntary risk framework, not certification.

### GOV-04 · NIST incident response

**Question:** One provider API outage triggers cascade; security team suspects malicious traffic but evidence incomplete. How apply NIST SP 800-61r3/CSF?

**Model answer:** Prepare inventory/SLO/identity and runbooks under governance; detect anomalies and classify observed impact, collect minimal evidence; respond with smallest containment (admission, breaker, scoped block) while evaluating adversarial hypothesis; recover authorized path, validate integrity/availability and reconcile effects; improve tests/architecture. Don't label incident adversarial without evidence, preserve timeline and assess legal reporting separately.

### GOV-05 · OWASP LLM risks

**Question:** What is difference between prompt injection, improper output handling and excessive agency in same exploit chain?

**Model answer:** Injection manipulates model via untrusted instruction; improper output handling lets generated payload reach parser/SQL/HTML/shell without validation; excessive agency gives tool access beyond needed capability. Controls: treat content as evidence; deterministic schema/escaping, typed adapters, allowed destinations and least privilege, approvals for exact actions. Break chain at each boundary, test denial, and log redacted proof. Safety prompt alone insufficient.

### GOV-06 · OWASP agentic/API security

**Question:** A privileged specialist accepts an authenticated agent call but ignores end-user permissions. What is the vulnerability and control?

**Model answer:** Confused deputy/excessive delegation; authentication doesn't authorize resource or action. Bind delegated identity/audience/scope/tenant, local reauthorization, registry-pinned capability and typed arguments, limited hops/time. Test forged tenant and wrong scope. Map to relevant current OWASP agent/API risks (e.g., broken authorization) and verify exact edition.

### GOV-07 · MITRE ATLAS

**Question:** How convert adversary matrix into engineering controls without inventing technique IDs?

**Model answer:** Define assets/trust boundaries and plausible attack behavior; look up current ATLAS tactic/technique and document exact ID/date, prerequisites, control, synthetic test and evidence. Prioritize by likelihood/impact and data/tool exposure, use safe authorized lab. Matrix is threat-informed behavior taxonomy, not automatic control implementation or certification. Killswitch/identity/egress and detection independently verified.

### GOV-08 · GDPR

**Question:** Business says GDPR prohibits all raw conversations. Is that universally true and what architecture choose?

**Model answer:** No blanket prohibition; assess controller/processor, lawful basis, purpose, minimization, transparency, retention, rights, special categories, transfer and security where applicable. Adopt minimal business record when purpose permits; ephemeral session context, approved retention, redaction and access. Raw logs/embeddings/hashes can remain personal data. Document DPIA applicability and legal decision, support correction/deletion and derived-store reconciliation. Counsel decides lawful processing.

### GOV-09 · GDPR

**Question:** A user deletes data but immutable backup/audit log contains it. How approach architecture?

**Model answer:** Distinguish source, derived data and necessary evidence; stop serving revoked data immediately, propagate tombstone and verify all active stores. Apply lawful retention/legal hold exceptions only with documented owner/privacy review; prevent restore from resurrecting revoked content; ensure restricted access and expiry. Do not indiscriminately erase required audit evidence or store forever. Review actual legal obligations and policy.

### GOV-10 · EU AI Act

**Question:** Does every GenAI chatbot count as high-risk, and does adding guardrail make it compliant?

**Model answer:** No. Determine intended purpose, territorial scope and actor (provider/deployer/GPAI etc.), prohibited practices and high-risk classification under current text/annexes, transparency and applicable dates/changes. Applicable high-risk duties may involve risk management, data governance, docs, logging, human oversight, accuracy/robustness/security, post-market obligations; guardrail is only one control. Legal classification and independent evidence needed; no automatic certification.

### GOV-11 · ISO

**Question:** Contrast ISO/IEC 42001, 23894, 27001 and 27701 from engineering lens.

**Model answer:** 42001 AI management system governance and lifecycle; 23894 AI risk guidance; 27001 information security management system; 27701 privacy information management. Align owners, risk treatment, documented controls and review; implement evidence gates, secure lifecycle, privacy rights and recovery. Standards differ in purpose and normative requirements; consult authorized current texts, don't claim conformance based on generic mapping.

### GOV-12 · DPDP and transfers

**Question:** India and EU customer data in same multi-cloud app; can normal failover transfer both to cheapest model?

**Model answer:** No automatic permission. Identify data classification, applicable Indian DPDP Act/rules, GDPR transfer and other sector/contract restrictions, actor/processing purpose, region and subprocessors with counsel. Enforce approved route/data residency in gateway and local cells; model outage cannot permit prohibited transfer. Use approved compatible local model or queue/abstain. Record decision/region/version and test negative fallback.

### GOV-13 · Assurance architecture

**Question:** How distinguish evidence, observability and provenance debt?

**Model answer:** Telemetry helps operations; evidence proves specific decisions/controls with versioned trace, authorization, outcome and test reference; provenance links outputs to source/model/policy. Missing lineage accumulates uncertainty and investigation cost. Record purpose-limited fields with stable IDs, completeness check and retention, independent access; do not log unnecessary raw prompts or fake evidence. If evidence mandatory, block action when unavailable.

### GOV-14 · Incident and regulatory risk

**Question:** An ACL canary fails in production; how decide if reportable breach?

**Model answer:** Contain affected scope and preserve minimal evidence immediately, determine actual data/access recipients, time, sensitivity, user impact, role/jurisdiction and notification criteria with privacy/legal owner. Alert is not proof of exposure nor proof of reportability. Escalate promptly according to approved procedures and current applicable deadlines; document decisions and mitigation. Recover only after negative tests and state reconciliation.

### GOV-15 · Architecture gap analysis

**Question:** Board wants 99.99%, 10× scale, zero hallucinations, no raw logs, lowest cost and unrestricted cross-cloud fallback. How challenge requirements?

**Model answer:** Convert vague targets into measurable eligible success, p95/p99, quality/grounding, cost per verified task, quota and region constraints with risk appetite. Zero hallucinations cannot be guaranteed by generative model; enforce verified evidence/abstention for critical tasks. Minimal evidence may satisfy purpose, not no audit. Compare alternatives and failure domains, quantify cost/reliability trade-offs, define exclusions and owner signoff. No unrestricted fallback under privacy/security. Record ADR gaps and tests.

## Further reading

[Week 12 bibliography](BIBLIOGRAPHY.md#week-12) · [Complete official framework references](../sources/README.md) · [NIST incident lifecycle](../incidents/RESPONSE-LIFECYCLE.md).
