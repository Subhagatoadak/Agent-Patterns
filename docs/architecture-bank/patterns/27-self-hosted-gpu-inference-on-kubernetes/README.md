# 27 · Self-hosted GPU inference on Kubernetes

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Enterprise platform & operations  
**Use case:** Serve open-weight models in owned infrastructure for control and tuning.

## Architecture intent

Pin model weights, license, image and hardware; dynamic batching, KV-cache and token-aware autoscaling; separate CPU gateway and GPU pools.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → API ingress → Inference routing → Owned inference runtime.
2. Versioned artifacts → Owned inference runtime.
3. Owned inference runtime → Telemetry and alarms.
4. Owned inference runtime → Content / output validation → User / client.
5. Inference routing → Policy decision service.
6. Owned inference runtime → Object store.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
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

## Gap analysis and failure modes

OOM, cold start, eviction, GPU starvation and queue buildup; set max context, admission control, warm capacity and model rollback.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Managed APIs for variable demand; managed dedicated model endpoints for operational simplicity; quantization after quality test.

## NFR and verification plan

- TTFT, tokens/sec/GPU, GPU memory, request queue wait, p99, cost/1k tokens.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/27-self-hosted-gpu-inference-on-kubernetes.md)
- [Incident location and blast-radius image](../../incidents/patterns/27-self-hosted-gpu-inference-on-kubernetes.svg)
