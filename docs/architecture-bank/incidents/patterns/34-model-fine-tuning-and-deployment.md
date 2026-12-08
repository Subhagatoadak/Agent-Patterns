# 34 · Model fine-tuning and deployment — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/34-model-fine-tuning-and-deployment/README.md) · [GCP blueprint](../../patterns/34-model-fine-tuning-and-deployment/gcp.md) · [AWS blueprint](../../patterns/34-model-fine-tuning-and-deployment/aws.md) · [Azure blueprint](../../patterns/34-model-fine-tuning-and-deployment/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Model fine-tuning and deployment incident location and blast radius](34-model-fine-tuning-and-deployment.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 34-01 — Training job uses incorrect data/version or leaks evaluation data

**Initial severity: P1** · **Fault location:** Training / fine-tuning  
**Cloud-specific component options:** GCP: Vertex AI custom training / supported tuning · AWS: SageMaker AI training / supported Bedrock customization · Azure: Azure ML jobs / supported Foundry fine-tuning

**Blast radius:** Model artifact quality and possible privacy/IP issue.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Unexpected dataset manifest, performance suspiciously high, consent/license gap. |
| Likely root causes | Unversioned training input, train/test contamination or source classification failure. These are hypotheses, not proof. |
| Diagnose and isolate | Compare dataset digests, split lineage, approved purpose/permissions and training config. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Stop training/release of suspect artifact; quarantine outputs. |
| Mitigate and recover | Rebuild eligible dataset and rerun training/independent evaluation; review exposure. |
| Prevent recurrence | Immutable dataset manifest, approved source/rights and separated holdout; access control. |
| Architectural alternative | Prompt/RAG solution if tuning data rights or quality insufficient. |
| Learning / verification exercise | Introduce unapproved test record into training manifest; verify blocked. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk; Misinformation; validation and grounding.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 34-02 — Fine-tuned model memorizes sensitive training examples

**Initial severity: P0** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** All consumers of affected model; privacy/IP leakage.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Synthetic canary secret extractable; memorization tests fail. |
| Likely root causes | Sensitive training data, inadequate curation, overfitting or weak policy. These are hypotheses, not proof. |
| Diagnose and isolate | Use authorized privacy evaluation and synthetic canaries; identify model/data versions, access scope. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Disable affected model route; preserve evidence and involve privacy/security owner. |
| Mitigate and recover | Retrain from approved minimized data or revert base model; verify memorization and quality tests. |
| Prevent recurrence | Data classification, minimization, memorization/adversarial eval, release gates and access restrictions. |
| Architectural alternative | RAG with controlled retrieval for changing/private facts. |
| Learning / verification exercise | Test synthetic memorization canary, require no disclosure under permitted evaluation. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 34-03 — Fine-tuned artifact incompatible with serving runtime

**Initial severity: P1** · **Fault location:** Owned inference runtime  
**Cloud-specific component options:** GCP: GKE GPU node pools + vLLM / Triton · AWS: EKS GPU node groups + vLLM / Triton · Azure: AKS GPU node pools + vLLM / Triton

**Blast radius:** Deployment rollout; endpoint unavailable or wrong outputs.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Load errors, unknown architecture, tokenization mismatch or GPU OOM. |
| Likely root causes | Wrong tokenizer/config/quantization or unsupported serving engine. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect model/config/tokenizer digest, runtime version, GPU resources and load logs. Use the [gpu-kubernetes diagnosis recipe](../CLOUD-DIAGNOSTICS.md#gpu-kubernetes) for authorized read-only checks. |
| Immediate containment | Stop canary, keep known-good deployment online. |
| Mitigate and recover | Build supported artifact and validate load, output schema, latency and quality before promotion. |
| Prevent recurrence | Bundle tokenizer/runtime metadata and compatibility test; staged rollout. |
| Architectural alternative | Managed supported model deployment or prior base model. |
| Learning / verification exercise | Deploy incompatible tokenizer/model format in staging; assert gating. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Supply-chain risk.
- MITRE ATLAS — Review ATLAS model and software supply-chain compromise behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
