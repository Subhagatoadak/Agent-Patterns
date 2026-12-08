# 33 · Real-time multimodal voice AI — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/33-real-time-multimodal-voice-ai/README.md) · [GCP blueprint](../../patterns/33-real-time-multimodal-voice-ai/gcp.md) · [AWS blueprint](../../patterns/33-real-time-multimodal-voice-ai/aws.md) · [Azure blueprint](../../patterns/33-real-time-multimodal-voice-ai/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Real-time multimodal voice AI incident location and blast radius](33-real-time-multimodal-voice-ai.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 33-01 — Real-time audio jitter and turn interruption failures

**Initial severity: P1** · **Fault location:** Application runtime  
**Cloud-specific component options:** GCP: Cloud Run · AWS: ECS Fargate · Azure: Azure Container Apps

**Blast radius:** Active voice sessions; poor accessibility and user experience.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | High end-of-turn latency, clipping, wrong turn order, dropped frames. |
| Likely root causes | Network jitter, oversized buffering, VAD thresholds or canceled generation not propagated. These are hypotheses, not proof. |
| Diagnose and isolate | Measure client timestamps, audio buffer/jitter, VAD transitions, stream cancellation and model TTFT. Use the [runtime-ingress diagnosis recipe](../CLOUD-DIAGNOSTICS.md#runtime-ingress) for authorized read-only checks. |
| Immediate containment | Degrade to text or push-to-talk; cancel prior generation on explicit interruption. |
| Mitigate and recover | Tune buffers/VAD and session state; test low-bandwidth and reconnection. |
| Prevent recurrence | Bound buffers, timestamped frames, backpressure and cancellation semantics. |
| Architectural alternative | Separate STT → LLM → TTS pipeline if real-time API unsuitable. |
| Learning / verification exercise | Simulate jitter and speaking over assistant; require clean interruption. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 33-02 — Speech transcription or visual interpretation inaccurate

**Initial severity: P1** · **Fault location:** Managed model API  
**Cloud-specific component options:** GCP: Gemini on Google Cloud AI platform · AWS: Amazon Bedrock model invocation · Azure: Azure OpenAI / Foundry model deployment

**Blast radius:** User understanding/decisions; accessibility impact.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | High WER or wrong entities/commands, confidence low or accent/noise mismatch. |
| Likely root causes | Poor audio input, unsupported language/quality, model hallucination. These are hypotheses, not proof. |
| Diagnose and isolate | Measure WER/entity error on consented labeled test audio; inspect audio quality and model version. Use the [model-api diagnosis recipe](../CLOUD-DIAGNOSTICS.md#model-api) for authorized read-only checks. |
| Immediate containment | Ask user to confirm ambiguous critical intent; avoid executing uncertain action. |
| Mitigate and recover | Choose supported model/language or improved input; retest representative users. |
| Prevent recurrence | Confirmation before action, language detection, accessibility fallback and WER/entity threshold. |
| Architectural alternative | Typed text input or specialized STT with deterministic intent confirmation. |
| Learning / verification exercise | Play noisy/ambiguous synthetic utterance; require clarification before write. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 33-03 — Audio recording retained beyond authorized scope

**Initial severity: P0** · **Fault location:** Evidence archive  
**Cloud-specific component options:** GCP: Cloud Storage retention policy + audit logs · AWS: S3 Object Lock + CloudTrail · Azure: Immutable Blob Storage + Activity Log

**Blast radius:** Voice sessions and privacy obligations.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Recording object exists without valid purpose/retention or access logs unexpected. |
| Likely root causes | Default session capture, debug recorder or missing deletion policy. These are hypotheses, not proof. |
| Diagnose and isolate | Trace consent/processing policy, recording metadata, storage/retention, access identities. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Stop recording route, restrict access and involve privacy/security owner. |
| Mitigate and recover | Apply approved retention/deletion and exposure assessment; verify derived transcripts/embeddings. |
| Prevent recurrence | Explicit recording policy, default minimized capture, retention and rights controls. |
| Architectural alternative | Transient audio processing without persistent recording. |
| Learning / verification exercise | Run session with recording prohibited; verify no audio or transcript persistence beyond policy. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
