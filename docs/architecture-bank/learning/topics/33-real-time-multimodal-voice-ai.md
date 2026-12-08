# Topic 33 · Real-time multimodal voice AI

[Course index](../README.md) · [Week 11](../weeks/week-11.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Real-time voice requires low turn latency, jitter handling, VAD, cancellation and transport backpressure. STT→LLM→TTS pipeline portable but may add latency; native multimodal capabilities vary. Protect recorded data.

**Architecture use case:** Support interactive voice/image input with model-based reasoning and output streaming.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/33-real-time-multimodal-voice-ai/gcp.md) · [Diagram](../../patterns/33-real-time-multimodal-voice-ai/gcp.svg) | [Blueprint](../../patterns/33-real-time-multimodal-voice-ai/aws.md) · [Diagram](../../patterns/33-real-time-multimodal-voice-ai/aws.svg) | [Blueprint](../../patterns/33-real-time-multimodal-voice-ai/azure.md) · [Diagram](../../patterns/33-real-time-multimodal-voice-ai/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/33-real-time-multimodal-voice-ai/README.md) · [Incident runbook](../../incidents/patterns/33-real-time-multimodal-voice-ai.md) · [Fault-location image](../../incidents/patterns/33-real-time-multimodal-voice-ai.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Document / state store | Firestore | DynamoDB | Cosmos DB for NoSQL |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T33-01 · Worked architecture scenario

**Question:** Target end-of-turn latency 800ms; STT final 300ms, model TTFT 500ms, TTS first audio 250ms, serial. Can target hold?

**Model answer:** Simplified serial=1,050ms before network/buffering, so no. Evaluate streaming STT and partial model/TTS overlap only if correctness/turn safety permits; smaller model, shorter context, regional endpoints. Measure client-to-first-audio p95, jitter and interruption; push-to-talk/text fallback. Never execute ambiguous transcribed privileged action without confirmation.

### T33-02 · Principal / staff-level design

**Question:** 1,000 concurrent voice sessions; languages and data policies differ. Design capacity, safety and failure handling.

**Model answer:** Separate ingress/session, audio buffers and VAD, model/ASR/TTS capabilities by language/region/consent and per-session budget. Bound frames, connection concurrency, rate, backpressure, cancellation and idle timeout. Trigger confirmation for critical entities; no raw recordings without approved purpose. Observe TTFT/first audio/end-of-turn/WER; degrade to text or buffer validated output, prevent duplicate side effects after reconnect. Compare native realtime vs pipeline measured quality/latency and portability.

### T33-03 · Tricky interview question

**Question:** Improving word error rate guarantees intent accuracy?

**Model answer:** No. One misrecognized account ID/number can change action while overall WER low. Measure entity/intent errors and confirmation rates for critical commands.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T33-04 · P1 incident interview — Real-time audio jitter and turn interruption failures

**Question:** You own this architecture. Symptom: High end-of-turn latency, clipping, wrong turn order, dropped frames. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Network jitter, oversized buffering, VAD thresholds or canceled generation not propagated.

- **Impact / blast radius:** Active voice sessions; poor accessibility and user experience.
- **Diagnose safely:** Measure client timestamps, audio buffer/jitter, VAD transitions, stream cancellation and model TTFT.
- **Contain / immediate mitigation:** Degrade to text or push-to-talk; cancel prior generation on explicit interruption.
- **Recovery and fallback:** Tune buffers/VAD and session state; test low-bandwidth and reconnection. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bound buffers, timestamped frames, backpressure and cancellation semantics.
- **Architectural alternative:** Separate STT → LLM → TTS pipeline if real-time API unsuitable.
- **Verification challenge:** Simulate jitter and speaking over assistant; require clean interruption.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T33-05 · P1 incident interview — Speech transcription or visual interpretation inaccurate

**Question:** You own this architecture. Symptom: High WER or wrong entities/commands, confidence low or accent/noise mismatch. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Poor audio input, unsupported language/quality, model hallucination.

- **Impact / blast radius:** User understanding/decisions; accessibility impact.
- **Diagnose safely:** Measure WER/entity error on consented labeled test audio; inspect audio quality and model version.
- **Contain / immediate mitigation:** Ask user to confirm ambiguous critical intent; avoid executing uncertain action.
- **Recovery and fallback:** Choose supported model/language or improved input; retest representative users. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Confirmation before action, language detection, accessibility fallback and WER/entity threshold.
- **Architectural alternative:** Typed text input or specialized STT with deterministic intent confirmation.
- **Verification challenge:** Play noisy/ambiguous synthetic utterance; require clarification before write.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T33-06 · P0 incident interview — Audio recording retained beyond authorized scope

**Question:** You own this architecture. Symptom: Recording object exists without valid purpose/retention or access logs unexpected. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Default session capture, debug recorder or missing deletion policy.

- **Impact / blast radius:** Voice sessions and privacy obligations.
- **Diagnose safely:** Trace consent/processing policy, recording metadata, storage/retention, access identities.
- **Contain / immediate mitigation:** Stop recording route, restrict access and involve privacy/security owner.
- **Recovery and fallback:** Apply approved retention/deletion and exposure assessment; verify derived transcripts/embeddings. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Explicit recording policy, default minimized capture, retention and rights controls.
- **Architectural alternative:** Transient audio processing without persistent recording.
- **Verification challenge:** Run session with recording prohibited; verify no audio or transcript persistence beyond policy.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Simulate noisy speech, jitter and interruption, verify correction/confirmation and recording policy.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B05 — Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.

### Videos, series and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V08 — AWS — Multi-Region Disaster Recovery](https://aws.amazon.com/video/watch/c24c182eefd/) — Regional failure and recovery design.
- [V15 — Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- [V17 — MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.

### Technical documentation / papers

- [R01 — Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- [R02 — AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- [R03 — Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- [R44 — Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.
- [R12 — NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.

[Week 11 full bibliography](../BIBLIOGRAPHY.md#week-11) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
