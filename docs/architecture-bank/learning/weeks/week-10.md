# Week 10 · GPU inference, model lifecycle and LLMOps

[Course index](../README.md) · [Study roadmap](../../LEARNING-PATH.md)

## Study goal

Token-aware scheduling, resource sizing, version compatibility, data rights and production release. Understand architecture independent of provider and translate to GCP, AWS and Azure equally. Study all three using the same requirements, test plan and metrics.

## Topics and detailed lessons

- [Topic 27 — Self-hosted GPU inference on Kubernetes](../topics/27-self-hosted-gpu-inference-on-kubernetes.md) · [Architecture](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/README.md) · [Incidents](../../incidents/patterns/27-self-hosted-gpu-inference-on-kubernetes.md)
- [Topic 28 — LLMOps release and evaluation pipeline](../topics/28-llmops-release-and-evaluation-pipeline.md) · [Architecture](../../patterns/28-llmops-release-and-evaluation-pipeline/README.md) · [Incidents](../../incidents/patterns/28-llmops-release-and-evaluation-pipeline.md)
- [Topic 34 — Model fine-tuning and deployment](../topics/34-model-fine-tuning-and-deployment.md) · [Architecture](../../patterns/34-model-fine-tuning-and-deployment/README.md) · [Incidents](../../incidents/patterns/34-model-fine-tuning-and-deployment.md)

## Study sequence (suggested 5 sessions)

1. **Concepts:** read the linked chapters; write the core contract and architecture responsibilities from memory.
2. **Design:** draw all three provider blueprints using equivalent requirements, then compare real semantic/operational gaps. Include network, IAM, encryption, quotas, data stores and dependency behavior.
3. **Engineering:** derive workload sizing, SLOs, costs and scale bottlenecks; complete the lab with mock/authorized systems. See [scalability and robustness](../SCALABILITY-ROBUSTNESS.md).
4. **Failure:** attempt the incident questions and practical error drills; locate fault, inspect signals, choose mitigation, fallback and alternative; preserve security and state invariants.
5. **Review:** answer the principal scenario without notes, defend trade-offs under follow-up, compare answer, record an ADR and evidence in gap register.

## Weekly scenario review

### W10-01 · Integrated senior/principal design case

**Question:** A 13B open-weight model served at 4-bit, context up to 32k, 200 concurrent sessions, GPU OOM and model update improves accuracy but fails ACL regression. Propose deployment and release plan.

**Model answer:** Raw 13B×0.5≈6.5GB weights only; KV/activations/runtime/fragmentation may dominate. Benchmark actual model/quantization context and batch, token-aware admission, separate long/short queues, warm autoscale, p95 TTFT/throughput, signed artifacts. Use managed API or smaller model where compatible. Release bundle model/tokenizer/runtime/prompt/policy/index/tool, holdout+adversarial+schema/ACL mandatory gates; failed ACL blocks release despite accuracy. Canary isolated/no writes, rollback to compatible version, versioned evidence. Data approval and memorization eval if tuned.

### W10-02 · Tricky cross-question

**Question:** Does increasing GPU memory solve all model errors?

**Model answer:** No. Context/quality, tokenizer/runtime mismatch, registry, unsafe output and CPU/network quotas remain. Diagnose per-stage bottleneck, benchmark quality/cost and limits; don't conflate loading weights with serving SLA.

## Deliverable and scoring

Create GPU memory/throughput model, release manifest, independent eval, canary, rollback and runtime diagnostics.

Use [assessment rubric and interview answer structure](../ASSESSMENT.md). Score requirement clarification, architecture/dataflow, quantitative reasoning, cloud-neutral mapping, reliability, security/governance and verification. Do not present a generic service list as a solution.

## Weekly bibliography

### Books

- [B09 — Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- [B10 — Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.
- [B08 — Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.

### Video series, recordings and courses

- [V02 — Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- [V21 — AWS — Amazon Bedrock: Scaling Generative AI Applications](https://aws.amazon.com/video/watch/4e9bab90da9/) — Scaling inference and provider capacity.
- [V15 — Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- [V19 — The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

### Primary docs and papers

- [R39 — Google Cloud GKE inference networking](https://docs.cloud.google.com/architecture/networking-for-ai-inference-gke) — GPU inference network design.
- [R40 — AWS architecting generative AI for production](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/preprod-architecting.html) — Production GenAI workload architecture.
- [R41 — Azure AI architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern) — Production AI workload architecture.
- [R22 — Kubernetes troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/) — Read-only diagnosis and debugging workflow.
- [R25 — GitHub Actions workflow troubleshooting](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows) — CI/CD logs and failure handling.

[Full bibliographic index](../BIBLIOGRAPHY.md#week-10)
