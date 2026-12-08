# Topic 29 · Multi-region reliability and DR

[Course index](../README.md) · [Week 11](../weeks/week-11.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

High availability avoids interruption; DR restores after disruptive loss. RTO = target recovery time, RPO = tolerable data loss interval. Failover with state requires writer fencing and approved model/data location.

**Architecture use case:** Keep regional failures from destroying availability or authoritative records.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/29-multi-region-availability-and-disaster-recovery/gcp.md) · [Diagram](../../patterns/29-multi-region-availability-and-disaster-recovery/gcp.svg) | [Blueprint](../../patterns/29-multi-region-availability-and-disaster-recovery/aws.md) · [Diagram](../../patterns/29-multi-region-availability-and-disaster-recovery/aws.svg) | [Blueprint](../../patterns/29-multi-region-availability-and-disaster-recovery/azure.md) · [Diagram](../../patterns/29-multi-region-availability-and-disaster-recovery/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/29-multi-region-availability-and-disaster-recovery/README.md) · [Incident runbook](../../incidents/patterns/29-multi-region-availability-and-disaster-recovery.md) · [Fault-location image](../../incidents/patterns/29-multi-region-availability-and-disaster-recovery.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Regional standby application | Cloud Run in secondary region | ECS Fargate in secondary region | Container Apps in secondary region |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Secondary model endpoint | Second eligible Gemini/model deployment | Alternate Bedrock model / regional endpoint | Alternate Foundry model deployment |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Object store | Cloud Storage | S3 | Blob Storage |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T29-01 · Worked architecture scenario

**Question:** Primary fails, secondary replica 7 minutes behind; business RPO 1 min and RTO 15 min. Can fail over now?

**Model answer:** RPO not met by lagged replica; promoting may lose >1 min committed data. Assess authoritative log/writer state, fence old writer and recover missing records if possible; communicate RPO breach risk, choose approved read-only/degraded mode. RTO pressure doesn't justify silent loss or split brain. Validate standby model quota/capability/residency + DNS/policy. Test and reconcile before write promotion.

### T29-02 · Principal / staff-level design

**Question:** Active-active read and single-writer across regions for 99.95% availability, but data-residency constraints and correlated provider failure. Explain trade-offs.

**Model answer:** Define SLO by eligible requests, 99.95% time-based 30 days permits approximately 21.6 min downtime, not necessarily request budget. Independent cells, health checks, local model endpoints, approved replicated state, fenced write owner, RPO per store. Synchronous cross-region replication increases latency and may fail if partition; asynchronous risks RPO. Plan degraded reads and fail-closed restricted data, drills including model capacity, routing, backup and identity. Multi-cloud only if measured requirement justifies operational costs.

### T29-03 · Tricky interview question

**Question:** Replicas are backups?

**Model answer:** No. Replication can copy corruption/deletion; backups with independent version/retention and tested restoration serve different purpose. RTO/RPO must be measured in restore exercises.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T29-04 · P0 incident interview — Regional failover creates split-brain writes

**Question:** You own this architecture. Symptom: Both regions accept writes, conflicting versions or replication errors. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No fencing or incorrectly promoted secondary while primary still writable.

- **Impact / blast radius:** Authoritative business records across primary and secondary.
- **Diagnose safely:** Inspect writer epoch/fencing token, DB role/replication state, conflict records and timestamps.
- **Contain / immediate mitigation:** Stop writes on both uncertain paths; establish authoritative owner, preserve logs.
- **Recovery and fallback:** Reconcile records with domain owners, promote verified writer, restore replication and validate integrity. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Single-writer fencing, explicit failover state, tested replication and conflict policy.
- **Architectural alternative:** Active/passive write with read-only replicas.
- **Verification challenge:** Partition network while primary remains up; prove secondary cannot write without fencing.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T29-05 · P1 incident interview — DR destination lacks approved model capacity or residency

**Question:** You own this architecture. Symptom: Standby app healthy but model unavailable, incompatible or prohibited region. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** DR plan covered compute only; quota, model, data policy not prevalidated.

- **Impact / blast radius:** Regional outage traffic may not safely recover.
- **Diagnose safely:** Check destination model health/quota/capability, approved data location and state readiness.
- **Contain / immediate mitigation:** Do not route restricted data to unapproved region; shed load or offer safe read-only/partial fallback.
- **Recovery and fallback:** Activate allowed standby if tested; otherwise restore primary and communicate degraded service. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Reserve approved capacity, failover exercise with actual model/data paths and policy.
- **Architectural alternative:** Regional active/passive with queued processing; local inference.
- **Verification challenge:** Simulate region loss and unavailable standby model; prove fail-closed routing.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T29-06 · P1 incident interview — Backup restoration or replication fails RPO/RTO

**Question:** You own this architecture. Symptom: Restore test missing objects, version lag exceeds goal, corrupted manifest. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Backups unverified, deletion/retention misconfigured or replication lag.

- **Impact / blast radius:** Tenant documents/artifacts or entire regional cell.
- **Diagnose safely:** Compare backup timestamp, object versions/checksums, replication status and restore test.
- **Contain / immediate mitigation:** Stop risky changes; preserve last known-good data/backup, isolate affected recovery path.
- **Recovery and fallback:** Restore to new approved environment, validate manifests and application consistency before promotion. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Periodic timed restore, immutable backup as appropriate, documented RPO/RTO and backups separate from replicas.
- **Architectural alternative:** Backup-and-restore tier for lower-criticality data.
- **Verification challenge:** Restore selected dataset from backup and measure actual RTO/RPO.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Simulate region/network partition, stale replica and standby model quota exhaustion; draw safe failover decision and RPO.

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
