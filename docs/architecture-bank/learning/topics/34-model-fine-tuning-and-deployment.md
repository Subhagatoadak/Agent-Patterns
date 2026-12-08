# Topic 34 · Fine-tuning and deployment

[Course index](../README.md) · [Week 10](../weeks/week-10.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Fine-tuning changes model behavior/knowledge statistically; RAG provides changing external facts with access control. Data rights/minimization, independent eval, artifact compatibility, memorization and rollback matter.

**Architecture use case:** Adapt models using curated data only after prompting and retrieval baselines.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/34-model-fine-tuning-and-deployment/gcp.md) · [Diagram](../../patterns/34-model-fine-tuning-and-deployment/gcp.svg) | [Blueprint](../../patterns/34-model-fine-tuning-and-deployment/aws.md) · [Diagram](../../patterns/34-model-fine-tuning-and-deployment/aws.svg) | [Blueprint](../../patterns/34-model-fine-tuning-and-deployment/azure.md) · [Diagram](../../patterns/34-model-fine-tuning-and-deployment/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/34-model-fine-tuning-and-deployment/README.md) · [Incident runbook](../../incidents/patterns/34-model-fine-tuning-and-deployment.md) · [Fault-location image](../../incidents/patterns/34-model-fine-tuning-and-deployment.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Object store | Cloud Storage | S3 | Blob Storage |
| Data catalog and lineage | Dataplex Universal Catalog | Glue Data Catalog / DataZone | Microsoft Purview |
| Training / fine-tuning | Vertex AI custom training / supported tuning | SageMaker AI training / supported Bedrock customization | Azure ML jobs / supported Foundry fine-tuning |
| Versioned artifacts | Artifact Registry + Cloud Storage | ECR + S3 | Container Registry + Blob Storage |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Human approval | Cloud Run approval app + Workflows callback | Approval app + Step Functions task token | Approval app + Durable Functions external event |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Owned inference runtime | GKE GPU node pools + vLLM / Triton | EKS GPU node groups + vLLM / Triton | AKS GPU node pools + vLLM / Triton |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T34-01 · Worked architecture scenario

**Question:** Team proposes fine-tuning on weekly changing confidential business reports. Is that right?

**Model answer:** Usually prefer governed RAG for changing facts and per-user ACL/deletion; tuning may memorize sensitive content and is hard to selectively remove. Tuning for stable behavior/format/domain task can help if approved data and measured benefit. Compare prompt baseline, retrieval, fine-tune; define independent eval, privacy/memorization tests, training license and serving cost. Deploy signed/versioned artifact only after gates.

### T34-02 · Principal / staff-level design

**Question:** Train specialized small model, need 90% task accuracy and latency/cost improvement, but teacher labels noisy and model serves on limited hardware.

**Model answer:** Curate approved representative data, holdout independent from teacher-training, verify labels and uncertainty, compare base/few-shot/RAG/LoRA or distill options. Track task accuracy, false acceptance, safety, memorization and subgroup failures; evaluate quantized runtime quality/TTFT. Capacity benchmark actual context/batch, canary compatible artifact and rollback. If threshold not met, fallback approved stronger model only where policy allows; no unsupported accuracy guarantee.

### T34-03 · Tricky interview question

**Question:** Fine-tuning guarantees output facts or prevents hallucinations?

**Model answer:** No. It can improve behavior on distribution, may overfit or memorize, factual and permission checks still required. Use external evidence and deterministic validation for critical facts.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T34-04 · P1 incident interview — Training job uses incorrect data/version or leaks evaluation data

**Question:** You own this architecture. Symptom: Unexpected dataset manifest, performance suspiciously high, consent/license gap. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unversioned training input, train/test contamination or source classification failure.

- **Impact / blast radius:** Model artifact quality and possible privacy/IP issue.
- **Diagnose safely:** Compare dataset digests, split lineage, approved purpose/permissions and training config.
- **Contain / immediate mitigation:** Stop training/release of suspect artifact; quarantine outputs.
- **Recovery and fallback:** Rebuild eligible dataset and rerun training/independent evaluation; review exposure. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Immutable dataset manifest, approved source/rights and separated holdout; access control.
- **Architectural alternative:** Prompt/RAG solution if tuning data rights or quality insufficient.
- **Verification challenge:** Introduce unapproved test record into training manifest; verify blocked.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T34-05 · P0 incident interview — Fine-tuned model memorizes sensitive training examples

**Question:** You own this architecture. Symptom: Synthetic canary secret extractable; memorization tests fail. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Sensitive training data, inadequate curation, overfitting or weak policy.

- **Impact / blast radius:** All consumers of affected model; privacy/IP leakage.
- **Diagnose safely:** Use authorized privacy evaluation and synthetic canaries; identify model/data versions, access scope.
- **Contain / immediate mitigation:** Disable affected model route; preserve evidence and involve privacy/security owner.
- **Recovery and fallback:** Retrain from approved minimized data or revert base model; verify memorization and quality tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Data classification, minimization, memorization/adversarial eval, release gates and access restrictions.
- **Architectural alternative:** RAG with controlled retrieval for changing/private facts.
- **Verification challenge:** Test synthetic memorization canary, require no disclosure under permitted evaluation.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T34-06 · P1 incident interview — Fine-tuned artifact incompatible with serving runtime

**Question:** You own this architecture. Symptom: Load errors, unknown architecture, tokenization mismatch or GPU OOM. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Wrong tokenizer/config/quantization or unsupported serving engine.

- **Impact / blast radius:** Deployment rollout; endpoint unavailable or wrong outputs.
- **Diagnose safely:** Inspect model/config/tokenizer digest, runtime version, GPU resources and load logs.
- **Contain / immediate mitigation:** Stop canary, keep known-good deployment online.
- **Recovery and fallback:** Build supported artifact and validate load, output schema, latency and quality before promotion. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bundle tokenizer/runtime metadata and compatibility test; staged rollout.
- **Architectural alternative:** Managed supported model deployment or prior base model.
- **Verification challenge:** Deploy incompatible tokenizer/model format in staging; assert gating.
- **Risk / governance:** Supply-chain risk. Review ATLAS model and software supply-chain compromise behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Compare hypothetical eval datasets and model release gates; simulate tokenizer incompatibility and memorization canary with synthetic data.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- [B10 — Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.

### Videos, series and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V21 — AWS — Amazon Bedrock: Scaling Generative AI Applications](https://aws.amazon.com/video/watch/4e9bab90da9/) — Scaling inference and provider capacity.
- [V15 — Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Technical documentation / papers

- [R39 — Google Cloud GKE inference networking](https://docs.cloud.google.com/architecture/networking-for-ai-inference-gke) — GPU inference network design.
- [R40 — AWS architecting generative AI for production](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/preprod-architecting.html) — Production GenAI workload architecture.
- [R41 — Azure AI architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern) — Production AI workload architecture.
- [R22 — Kubernetes troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/) — Read-only diagnosis and debugging workflow.
- [R25 — GitHub Actions workflow troubleshooting](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows) — CI/CD logs and failure handling.

[Week 10 full bibliography](../BIBLIOGRAPHY.md#week-10) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
