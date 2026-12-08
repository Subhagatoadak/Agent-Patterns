# Topic 28 · LLMOps release and evaluation

[Course index](../README.md) · [Week 10](../weeks/week-10.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Version model, prompt, tool schema, policy, retrieval index and data manifest as compatible bundle. Offline eval, shadow/canary, release gates and rollback are distinct; golden test set not training data.

**Architecture use case:** Promote prompts, models, retrieval indexes and agents through controlled stages.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/28-llmops-release-and-evaluation-pipeline/gcp.md) · [Diagram](../../patterns/28-llmops-release-and-evaluation-pipeline/gcp.svg) | [Blueprint](../../patterns/28-llmops-release-and-evaluation-pipeline/aws.md) · [Diagram](../../patterns/28-llmops-release-and-evaluation-pipeline/aws.svg) | [Blueprint](../../patterns/28-llmops-release-and-evaluation-pipeline/azure.md) · [Diagram](../../patterns/28-llmops-release-and-evaluation-pipeline/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/28-llmops-release-and-evaluation-pipeline/README.md) · [Incident runbook](../../incidents/patterns/28-llmops-release-and-evaluation-pipeline.md) · [Fault-location image](../../incidents/patterns/28-llmops-release-and-evaluation-pipeline.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| Delivery pipeline | Cloud Build / Cloud Deploy / GitHub Actions | CodeBuild / CodePipeline / GitHub Actions | Azure Pipelines / GitHub Actions |
| Versioned artifacts | Artifact Registry + Cloud Storage | ECR + S3 | Container Registry + Blob Storage |
| Training / fine-tuning | Vertex AI custom training / supported tuning | SageMaker AI training / supported Bedrock customization | Azure ML jobs / supported Foundry fine-tuning |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Human approval | Cloud Run approval app + Workflows callback | Approval app + Step Functions task token | Approval app + Durable Functions external event |
| Versioned contract/agent registry | Cloud SQL + Artifact Registry | Aurora / DynamoDB + ECR | Azure PostgreSQL + Container Registry |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T28-01 · Worked architecture scenario

**Question:** Release changes prompt and tool schema; quality improves 4%, but denied-tool test fails in canary. Deploy?

**Model answer:** No. Security gate is hard constraint independent of mean quality. Pause rollout, isolate affected route, rollback compatible bundle not prompt alone. Compare regression by task/tenant, schema tests, adversarial test, evidence and cost; fix contract and rerun independent eval. Promote gradually only after all gates pass.

### T28-02 · Principal / staff-level design

**Question:** Design safe model release across multiple providers, dynamic model updates and separate data/index versions.

**Model answer:** Immutable release manifest, model capability and version registry (pin where supported, monitor aliases), golden+holdout+adversarial tests, schema/permission conformance, shadow no side effects, canary isolated tenant cohort, rollback/kill switch and migration compatibility. Track quality, latency, token cost, fairness and safety. Provider drift can occur without your release; synthetic monitors and quarantine route. Test backup/restore/index rollback without exposing revoked data.

### T28-03 · Tricky interview question

**Question:** If temperature=0 output is exactly reproducible across model upgrades and runtimes?

**Model answer:** No. Model versions, hardware, sampling implementation, input order, retrieval and deployment changes may affect output. Version and assess deterministic constraints; store approved minimal evidence, not claim byte-identical text.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T28-04 · P1 incident interview — Evaluation gate misses regression or leaks test set

**Question:** You own this architecture. Symptom: Golden-set scores high yet independent sample fails; leakage suspected. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Test dataset used for prompt/model tuning, contaminated evaluator or poor coverage.

- **Impact / blast radius:** New release appears healthy but quality/safety regresses.
- **Diagnose safely:** Review dataset lineage and split, run independent holdout by task and subgroup; inspect evaluator versions.
- **Contain / immediate mitigation:** Halt rollout/auto-promotion; return to known-good release.
- **Recovery and fallback:** Fix evaluation split, rerun independent and adversarial suites; promote only approved thresholds. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Immutable holdout, blind evaluation and deterministic checks, reproducible versioned reports.
- **Architectural alternative:** Human review sampling and canary before broader rollout.
- **Verification challenge:** Intentionally overfit development cases; verify holdout detects regression.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T28-05 · P1 incident interview — Release changes model/prompt/index independently and breaks compatibility

**Question:** You own this architecture. Symptom: Schema failures, retrieval dimension mismatch or response drift after rollout. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Non-atomic deployment, incompatible version matrix or rollback missing data schema.

- **Impact / blast radius:** Affected intent versions and dependent users.
- **Diagnose safely:** Inspect release bundle version, deployment manifests and active index/model hashes.
- **Contain / immediate mitigation:** Pause promotion, pin known-compatible bundle; avoid unsafe partial rollback.
- **Recovery and fallback:** Roll back entire compatible contract or migrate controlled; rerun integration tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned release manifest, compatibility tests, atomic routing/promotion and rollback plan.
- **Architectural alternative:** Blue/green equivalent complete stacks for complex releases.
- **Verification challenge:** Deploy incompatible schema in canary, require auto-stop and rollback.
- **Risk / governance:** Supply-chain risk. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T28-06 · P0 incident interview — CI/CD credential compromise or unapproved release

**Question:** You own this architecture. Symptom: Unexpected workflow actor, unsigned build, secret access or unauthorized branch change. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Long-lived deploy token, overly broad workflow permissions, untrusted dependency.

- **Impact / blast radius:** Build supply chain and deployed workloads.
- **Diagnose safely:** Review audit trail, workflow run provenance, branch approvals, identity scopes and artifact hashes.
- **Contain / immediate mitigation:** Suspend affected deployment pipeline; revoke exposed credentials; quarantine artifacts.
- **Recovery and fallback:** Rebuild from reviewed commit in clean pipeline, restore scoped credentials and compare deployed digests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** OIDC short-lived deploy identity, protected branches, approvals, signed artifact, least privilege.
- **Architectural alternative:** Manual controlled release for high-risk changes.
- **Verification challenge:** Attempt unapproved pipeline identity and artifact; require denial.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Build release manifest and hypothetical gate thresholds; inject schema incompatibility and evaluation leakage, show halt and rollback.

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
