# Topic 27 · Self-hosted GPU inference

[Course index](../README.md) · [Week 10](../weeks/week-10.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Model weights, activations, KV cache, batch/context and runtime overhead determine VRAM. GPU utilization alone does not capture TTFT/tokens/sec or queue pressure. Own inference trades control for operations.

**Architecture use case:** Serve open-weight models in owned infrastructure for control and tuning.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/gcp.md) · [Diagram](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/gcp.svg) | [Blueprint](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/aws.md) · [Diagram](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/aws.svg) | [Blueprint](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/azure.md) · [Diagram](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/README.md) · [Incident runbook](../../incidents/patterns/27-self-hosted-gpu-inference-on-kubernetes.md) · [Fault-location image](../../incidents/patterns/27-self-hosted-gpu-inference-on-kubernetes.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Inference routing | GKE Gateway / inference scheduler | EKS ALB + inference scheduler | AKS ingress + inference scheduler |
| Owned inference runtime | GKE GPU node pools + vLLM / Triton | EKS GPU node groups + vLLM / Triton | AKS GPU node pools + vLLM / Triton |
| Versioned artifacts | Artifact Registry + Cloud Storage | ECR + S3 | Container Registry + Blob Storage |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Object store | Cloud Storage | S3 | Blob Storage |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T27-01 · Worked architecture scenario

**Question:** 7B parameters at FP16 vs 4-bit raw weights; is 8GB GPU enough?

**Model answer:** FP16 ≈14GB decimal raw weights, 4-bit ≈3.5GB lower bound (actual quant metadata/activations/KV/fragmentation overhead). 8GB may load some quantized model but cannot guarantee target context/concurrency. Benchmark with actual architecture, runtime, context lengths and batch. Use admission/context caps, warm pools, dynamic batching and measured GPU memory; avoid claim based on weights only.

### T27-02 · Principal / staff-level design

**Question:** 100 concurrent streams, variable context from 1k to 64k, p95 TTFT 1s. Design scheduler/scale.

**Model answer:** Use token/KV-aware queue and admission, separate long/short workloads, batching trade-off, max input/output/context, prefix cache with isolation, warm capacity and autoscaling based on queue and memory/throughput. Model parallelism or quantization only after quality/latency tests; reserve capacity for critical sessions, reject oversized load. Canary signed model/runtime digest; fallback approved managed endpoint only if residency/capability permits.

### T27-03 · Tricky interview question

**Question:** GPU utilization 95% means system is efficient?

**Model answer:** Not necessarily. It can be saturated with growing queue and unacceptable latency; examine tokens/sec per GPU, TTFT, memory, throughput per successful task and fairness. Conversely low utilization may reflect idle KV capacity or bottleneck elsewhere.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T27-04 · P1 incident interview — GPU inference OOM or crash loops

**Question:** You own this architecture. Symptom: CUDA OOM, OOMKilled, pod restarts, queue age increases. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Context/batch too large, KV cache or fragmentation; undersized memory, bad configuration.

- **Impact / blast radius:** Model replica pool, latency and GPU queue.
- **Diagnose safely:** Check pod events/container logs, GPU memory and utilization, input length/batch distribution; distinguish host OOM from GPU allocation error.
- **Contain / immediate mitigation:** Cap request context and batch, remove unhealthy replica from traffic; avoid automatic mass restarts.
- **Recovery and fallback:** Restore compatible runtime/model settings, warm replicas and load-test; ramp traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Token-aware admission and scheduling, memory capacity benchmark, warm pool and safety margin.
- **Architectural alternative:** Quantized model, model parallelism or managed inference if quality/latency fit.
- **Verification challenge:** Send long-context/burst workload; prove bounded acceptance and no crash cascade.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T27-05 · P1 incident interview — Inference router overloads one GPU replica while others idle

**Question:** You own this architecture. Symptom: Uneven queue/TTFT/GPU utilization, sticky routing creates hotspots. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Request-count balancing rather than token/KV-aware scheduling, cold replica.

- **Impact / blast radius:** Specific model endpoint, shared latency SLO.
- **Diagnose safely:** Inspect per-pod queue, token distribution, health and model warm status.
- **Contain / immediate mitigation:** Shed load on hot replicas; stop traffic to cold/unhealthy nodes; balance eligible requests.
- **Recovery and fallback:** Bring warm healthy replicas online, tune routing/batching; validate p95/throughput. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Token-aware routing, max inflight, readiness and autoscaling on queue/KV pressure.
- **Architectural alternative:** Managed endpoint or simpler round-robin for uniform small requests.
- **Verification challenge:** Mix long and short requests; check fairness and tail latency.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T27-06 · P0 incident interview — Unapproved model weights or container image deployed

**Question:** You own this architecture. Symptom: Artifact digest/signature mismatch, unexpected model behavior or dependency CVE. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Mutable tags, untrusted model download, compromised build or permission.

- **Impact / blast radius:** All inference requests using compromised artifact; IP/security risk.
- **Diagnose safely:** Compare pinned digest, model/license manifest, signed provenance and release audit.
- **Contain / immediate mitigation:** Stop routing to suspect replicas, quarantine image/weights, isolate network and investigate.
- **Recovery and fallback:** Rebuild trusted signed artifacts, roll back to verified model, test quality/security. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Immutable digest/pinned dependencies, artifact signature, SBOM, restricted registry and review.
- **Architectural alternative:** Managed approved model endpoint when supply chain control is impractical.
- **Verification challenge:** Attempt deploy unapproved digest in test; verify release gate denies.
- **Risk / governance:** Supply-chain risk. Review ATLAS model and software supply-chain compromise behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

## 5. Hands-on challenge and success criteria

Measure short/long mixed synthetic workload, deliberately exceed context budget, compare TTFT/p99 and memory; use mock if GPU unavailable.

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
