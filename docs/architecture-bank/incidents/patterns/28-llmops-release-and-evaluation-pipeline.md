# 28 · LLMOps release and evaluation pipeline — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/28-llmops-release-and-evaluation-pipeline/README.md) · [GCP blueprint](../../patterns/28-llmops-release-and-evaluation-pipeline/gcp.md) · [AWS blueprint](../../patterns/28-llmops-release-and-evaluation-pipeline/aws.md) · [Azure blueprint](../../patterns/28-llmops-release-and-evaluation-pipeline/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![LLMOps release and evaluation pipeline incident location and blast radius](28-llmops-release-and-evaluation-pipeline.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 28-01 — Evaluation gate misses regression or leaks test set

**Initial severity: P1** · **Fault location:** Evaluator / verifier  
**Cloud-specific component options:** GCP: Cloud Run + approved model endpoint · AWS: ECS/Lambda + approved Bedrock model · Azure: Container Apps + approved model deployment

**Blast radius:** New release appears healthy but quality/safety regresses.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Golden-set scores high yet independent sample fails; leakage suspected. |
| Likely root causes | Test dataset used for prompt/model tuning, contaminated evaluator or poor coverage. These are hypotheses, not proof. |
| Diagnose and isolate | Review dataset lineage and split, run independent holdout by task and subgroup; inspect evaluator versions. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Halt rollout/auto-promotion; return to known-good release. |
| Mitigate and recover | Fix evaluation split, rerun independent and adversarial suites; promote only approved thresholds. |
| Prevent recurrence | Immutable holdout, blind evaluation and deterministic checks, reproducible versioned reports. |
| Architectural alternative | Human review sampling and canary before broader rollout. |
| Learning / verification exercise | Intentionally overfit development cases; verify holdout detects regression. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk; Misinformation; validation and grounding.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 28-02 — Release changes model/prompt/index independently and breaks compatibility

**Initial severity: P1** · **Fault location:** Versioned contract/agent registry  
**Cloud-specific component options:** GCP: Cloud SQL + Artifact Registry · AWS: Aurora / DynamoDB + ECR · Azure: Azure PostgreSQL + Container Registry

**Blast radius:** Affected intent versions and dependent users.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Schema failures, retrieval dimension mismatch or response drift after rollout. |
| Likely root causes | Non-atomic deployment, incompatible version matrix or rollback missing data schema. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect release bundle version, deployment manifests and active index/model hashes. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Pause promotion, pin known-compatible bundle; avoid unsafe partial rollback. |
| Mitigate and recover | Roll back entire compatible contract or migrate controlled; rerun integration tests. |
| Prevent recurrence | Versioned release manifest, compatibility tests, atomic routing/promotion and rollback plan. |
| Architectural alternative | Blue/green equivalent complete stacks for complex releases. |
| Learning / verification exercise | Deploy incompatible schema in canary, require auto-stop and rollback. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Supply-chain risk.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 28-03 — CI/CD credential compromise or unapproved release

**Initial severity: P0** · **Fault location:** Delivery pipeline  
**Cloud-specific component options:** GCP: Cloud Build / Cloud Deploy / GitHub Actions · AWS: CodeBuild / CodePipeline / GitHub Actions · Azure: Azure Pipelines / GitHub Actions

**Blast radius:** Build supply chain and deployed workloads.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Unexpected workflow actor, unsigned build, secret access or unauthorized branch change. |
| Likely root causes | Long-lived deploy token, overly broad workflow permissions, untrusted dependency. These are hypotheses, not proof. |
| Diagnose and isolate | Review audit trail, workflow run provenance, branch approvals, identity scopes and artifact hashes. Use the [release-evidence diagnosis recipe](../CLOUD-DIAGNOSTICS.md#release-evidence) for authorized read-only checks. |
| Immediate containment | Suspend affected deployment pipeline; revoke exposed credentials; quarantine artifacts. |
| Mitigate and recover | Rebuild from reviewed commit in clean pipeline, restore scoped credentials and compare deployed digests. |
| Prevent recurrence | OIDC short-lived deploy identity, protected branches, approvals, signed artifact, least privilege. |
| Architectural alternative | Manual controlled release for high-risk changes. |
| Learning / verification exercise | Attempt unapproved pipeline identity and artifact; require denial. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
