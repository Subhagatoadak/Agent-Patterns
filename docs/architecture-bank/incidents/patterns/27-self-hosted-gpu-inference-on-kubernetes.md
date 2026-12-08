# 27 · Self-hosted GPU inference on Kubernetes — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/README.md) · [GCP blueprint](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/gcp.md) · [AWS blueprint](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/aws.md) · [Azure blueprint](../../patterns/27-self-hosted-gpu-inference-on-kubernetes/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Self-hosted GPU inference on Kubernetes incident location and blast radius](27-self-hosted-gpu-inference-on-kubernetes.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 27-01 — GPU inference OOM or crash loops

**Initial severity: P1** · **Fault location:** Owned inference runtime  
**Cloud-specific component options:** GCP: GKE GPU node pools + vLLM / Triton · AWS: EKS GPU node groups + vLLM / Triton · Azure: AKS GPU node pools + vLLM / Triton

**Blast radius:** Model replica pool, latency and GPU queue.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | CUDA OOM, OOMKilled, pod restarts, queue age increases. |
| Likely root causes | Context/batch too large, KV cache or fragmentation; undersized memory, bad configuration. These are hypotheses, not proof. |
| Diagnose and isolate | Check pod events/container logs, GPU memory and utilization, input length/batch distribution; distinguish host OOM from GPU allocation error. Use the [gpu-kubernetes diagnosis recipe](../CLOUD-DIAGNOSTICS.md#gpu-kubernetes) for authorized read-only checks. |
| Immediate containment | Cap request context and batch, remove unhealthy replica from traffic; avoid automatic mass restarts. |
| Mitigate and recover | Restore compatible runtime/model settings, warm replicas and load-test; ramp traffic. |
| Prevent recurrence | Token-aware admission and scheduling, memory capacity benchmark, warm pool and safety margin. |
| Architectural alternative | Quantized model, model parallelism or managed inference if quality/latency fit. |
| Learning / verification exercise | Send long-context/burst workload; prove bounded acceptance and no crash cascade. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 27-02 — Inference router overloads one GPU replica while others idle

**Initial severity: P1** · **Fault location:** Inference routing  
**Cloud-specific component options:** GCP: GKE Gateway / inference scheduler · AWS: EKS ALB + inference scheduler · Azure: AKS ingress + inference scheduler

**Blast radius:** Specific model endpoint, shared latency SLO.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Uneven queue/TTFT/GPU utilization, sticky routing creates hotspots. |
| Likely root causes | Request-count balancing rather than token/KV-aware scheduling, cold replica. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect per-pod queue, token distribution, health and model warm status. Use the [gpu-kubernetes diagnosis recipe](../CLOUD-DIAGNOSTICS.md#gpu-kubernetes) for authorized read-only checks. |
| Immediate containment | Shed load on hot replicas; stop traffic to cold/unhealthy nodes; balance eligible requests. |
| Mitigate and recover | Bring warm healthy replicas online, tune routing/batching; validate p95/throughput. |
| Prevent recurrence | Token-aware routing, max inflight, readiness and autoscaling on queue/KV pressure. |
| Architectural alternative | Managed endpoint or simpler round-robin for uniform small requests. |
| Learning / verification exercise | Mix long and short requests; check fairness and tail latency. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 27-03 — Unapproved model weights or container image deployed

**Initial severity: P0** · **Fault location:** Versioned artifacts  
**Cloud-specific component options:** GCP: Artifact Registry + Cloud Storage · AWS: ECR + S3 · Azure: Container Registry + Blob Storage

**Blast radius:** All inference requests using compromised artifact; IP/security risk.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Artifact digest/signature mismatch, unexpected model behavior or dependency CVE. |
| Likely root causes | Mutable tags, untrusted model download, compromised build or permission. These are hypotheses, not proof. |
| Diagnose and isolate | Compare pinned digest, model/license manifest, signed provenance and release audit. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Stop routing to suspect replicas, quarantine image/weights, isolate network and investigate. |
| Mitigate and recover | Rebuild trusted signed artifacts, roll back to verified model, test quality/security. |
| Prevent recurrence | Immutable digest/pinned dependencies, artifact signature, SBOM, restricted registry and review. |
| Architectural alternative | Managed approved model endpoint when supply chain control is impractical. |
| Learning / verification exercise | Attempt deploy unapproved digest in test; verify release gate denies. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Supply-chain risk.
- MITRE ATLAS — Review ATLAS model and software supply-chain compromise behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
