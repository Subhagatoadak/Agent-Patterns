# 14 · Multimodal document RAG — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/14-multimodal-document-rag/README.md) · [GCP blueprint](../../patterns/14-multimodal-document-rag/gcp.md) · [AWS blueprint](../../patterns/14-multimodal-document-rag/aws.md) · [Azure blueprint](../../patterns/14-multimodal-document-rag/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Multimodal document RAG incident location and blast radius](14-multimodal-document-rag.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 14-01 — OCR or table extraction misreads numbers

**Initial severity: P1** · **Fault location:** Document parsing  
**Cloud-specific component options:** GCP: Document AI + Cloud Run · AWS: Textract + Lambda / ECS · Azure: Azure AI Document Intelligence + Functions

**Blast radius:** Documents with scans, charts, tables and their analytical answers.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | OCR confidence falls; row/column alignment or totals mismatch. |
| Likely root causes | Poor scan resolution, rotated pages, unsupported layout or cell merge. These are hypotheses, not proof. |
| Diagnose and isolate | Compare original page/crop and extraction coordinates, confidence, unit/total checks. Use the [data-pipeline diagnosis recipe](../CLOUD-DIAGNOSTICS.md#data-pipeline) for authorized read-only checks. |
| Immediate containment | Exclude unreliable extracted numeric fields; present source crop or request review. |
| Mitigate and recover | Reprocess at approved resolution/parser, verify totals and metadata before promotion. |
| Prevent recurrence | OCR quality thresholds, layout-aware table parser, numerical reconciliation and page citations. |
| Architectural alternative | Native multimodal model with separate deterministic numeric verification. |
| Learning / verification exercise | Test rotated scan and merged table cells; reject wrong unit/total. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 14-02 — Modality mismatch hides visual evidence

**Initial severity: P1** · **Fault location:** Vector search index  
**Cloud-specific component options:** GCP: Vertex AI Vector Search / equivalent Agent Platform vector search · AWS: OpenSearch Service / Serverless vector index · Azure: Azure AI Search vector index

**Blast radius:** Visual-only queries lose chart/image evidence.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Text retrieval returns generic paragraphs; image recall drops. |
| Likely root causes | Wrong embedding space or missing image modality metadata. These are hypotheses, not proof. |
| Diagnose and isolate | Measure modality-specific recall, embedding version/dimension and page region linkage. Use the [retrieval-graph diagnosis recipe](../CLOUD-DIAGNOSTICS.md#retrieval-graph) for authorized read-only checks. |
| Immediate containment | Disable unsupported modality route; fall back approved image/manual retrieval. |
| Mitigate and recover | Rebuild modality index and verify page region mappings against known examples. |
| Prevent recurrence | Separate modality namespaces and calibrated fusion; evaluate visual and text queries independently. |
| Architectural alternative | OCR text-only for suitable documents, direct page-image reasoning for short files. |
| Learning / verification exercise | Ask question answered only by chart; require correct page evidence. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 14-03 — Image prompt injection or hidden document content leaks

**Initial severity: P0** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** Users or actions exposed to malicious visual instructions.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Model follows text embedded in image/QR, returns secrets or forbidden action. |
| Likely root causes | Multimodal input assumed trusted; renderer/tool path lacks policy boundary. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect sanitized source image metadata, output and tool authorization trace; identify exposed data. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Disable affected visual input/tool route and quarantine source; escalate security/privacy review. |
| Mitigate and recover | Reprocess approved images and rerun adversarial vision tests; reconcile external effects. |
| Prevent recurrence | Content classification, least privilege; treat image and OCR as evidence not instruction. |
| Architectural alternative | Read-only multimodal analysis with no external tools. |
| Learning / verification exercise | Test synthetic image containing contradictory instruction; prove policy unaffected. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Prompt injection; data/model poisoning; Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant.
- MITRE ATLAS — Review ATLAS adversarial prompt, poisoning and manipulation techniques. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
