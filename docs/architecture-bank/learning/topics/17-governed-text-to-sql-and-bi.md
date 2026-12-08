# Topic 17 · Governed text-to-SQL and BI

[Course index](../README.md) · [Week 06](../weeks/week-06.md) · [Master question bank](../MASTER-QUESTION-BANK.md)

## 1. Core mental model

Natural language may propose query; deterministic semantic contract, AST validation and least privileged account constrain execution. Query result validation checks business grain, units, metric definition and freshness.

**Architecture use case:** Generate constrained analytical queries over business data.

Learn the invariant first: what is authoritative, what may fail, how to verify the outcome, when fallback is allowed, and which requirement drives the technology choice. Service choices are implementation options, not identical APIs or guarantees.

## 2. Architecture views and all three cloud options

| GCP | AWS | Azure |
|---|---|---|
| [Blueprint](../../patterns/17-governed-text-to-sql-and-bi/gcp.md) · [Diagram](../../patterns/17-governed-text-to-sql-and-bi/gcp.svg) | [Blueprint](../../patterns/17-governed-text-to-sql-and-bi/aws.md) · [Diagram](../../patterns/17-governed-text-to-sql-and-bi/aws.svg) | [Blueprint](../../patterns/17-governed-text-to-sql-and-bi/azure.md) · [Diagram](../../patterns/17-governed-text-to-sql-and-bi/azure.svg) |

[Logical overview, gaps, alternatives and NFRs](../../patterns/17-governed-text-to-sql-and-bi/README.md) · [Incident runbook](../../incidents/patterns/17-governed-text-to-sql-and-bi.md) · [Fault-location image](../../incidents/patterns/17-governed-text-to-sql-and-bi.svg)

| Functional responsibility | Google Cloud | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Data catalog and lineage | Dataplex Universal Catalog | Glue Data Catalog / DataZone | Microsoft Purview |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Registered tool adapter | Private Cloud Run service | Private ECS/Lambda adapter | Private Container Apps adapter |
| Analytics lake / warehouse | BigQuery + Cloud Storage | S3 + Glue / Athena / Redshift | ADLS + Fabric / Synapse |
| Evaluator / verifier | Cloud Run + approved model endpoint | ECS/Lambda + approved Bedrock model | Container Apps + approved model deployment |
| Content / output validation | Model safety filters + application validator | Bedrock Guardrails + schema validator | Azure AI Content Safety + schema validator |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |

**Comparative exercise:** design the same business contract on each cloud. Compare IAM, private networking, region/model availability, quotas, retries/delivery semantics, storage consistency, scalability and costs in current docs. No cloud is a default winner. Draw the control plane, data plane and failure domains; distinguish optional and required dependencies. Use actual benchmark measurements to pick alternatives.

## 3. Worked scenario, principal-level questions and interview traps

### T17-01 · Worked architecture scenario

**Question:** Executive asks 'sales last quarter by country'; dataset has line items + order totals and USD/local currencies. How prevent wrong SQL?

**Model answer:** Clarify sales definition, fiscal quarter, currency conversion and grain. Use approved metric registry and schema relationships; generate or precompile parameterized read-only SQL, AST allowlist and mandatory row/column policy. Validate totals vs known report and units; cap query bytes/time/rows. Do not run model text directly, use read-only identity independently. Return cited metric/version or ask if ambiguous.

### T17-02 · Principal / staff-level design

**Question:** Design analytics AI for 50 tenants with BigQuery/Redshift/Synapse; cost attacks and sensitive joins possible.

**Model answer:** Separate semantic layer from warehouse dialect adapter; derive tenant from verified principal, enforce row policy and approved views at DB, parser disallow DDL/DML/multi-statement and unrestricted joins. Dry-run/estimate cost where available, bound result and execution deadline, concurrency/tenant budget; log query IDs/redacted facts, reconcile billing. Fixed intents for repeat KPIs; approved BI tool for expensive investigations. Compare differences in quotas, transaction and governance semantics, not interchangeable SQL.

### T17-03 · Tricky interview question

**Question:** Read-only DB role means any SELECT is safe?

**Model answer:** No. SELECT can expose restricted rows, costly scans, sensitive joins or side-effecting functions depending privileges. Use authorized views, RLS/column controls, AST, function allowlist, cost/time and data minimization.

## 4. Incident-driven interview drills

Attempt the question without reading the answer; explain the trust boundary and the precise cause before choosing a command or mitigation. The incidents are synthetic learning scenarios, not observed production failures. Use [cloud diagnostics](../../incidents/CLOUD-DIAGNOSTICS.md) and [operating-system troubleshooting questions](../OPS-ERRORS.md).

### T17-04 · P0 incident interview — Generated SQL bypasses read-only scope

**Question:** You own this architecture. Symptom: DML/DDL or disallowed join reaches execution logs. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Raw SQL executed without AST/identity enforcement; model controls schema.

- **Impact / blast radius:** Warehouse, business records or cross-tenant rows.
- **Diagnose safely:** Inspect query ID, parsed syntax, database role, row-level policy and touched tables.
- **Contain / immediate mitigation:** Disable SQL tool, revoke overbroad role; contain affected workload and preserve evidence.
- **Recovery and fallback:** Reconcile writes/access, restore approved read-only role, validate AST/entitlement tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Read-only identity plus parser allowlist, parameterized intents, query limit and deny multi-statement.
- **Architectural alternative:** Curated semantic layer or parameterized KPI templates.
- **Verification challenge:** Generate synthetic DROP/UPDATE and prohibited join; prove denied before execution.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### T17-05 · P1 incident interview — Model-generated query exhausts warehouse capacity

**Question:** You own this architecture. Symptom: Bytes scanned/runtime, slots or concurrency high; queued queries. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Cartesian join, unbounded scans or missing partition predicate.

- **Impact / blast radius:** Shared warehouse and analytics users, cost spike.
- **Diagnose safely:** Inspect query plan/estimate, bytes, partition pruning, query ID and tenant budget.
- **Contain / immediate mitigation:** Cancel safe read-only expensive query via approved procedure; limit new submissions.
- **Recovery and fallback:** Rewrite query with required filters, verify result and cost estimate; restore traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Dry-run/cost caps, required partition predicate, max result/time, rate limits.
- **Architectural alternative:** Pre-aggregated metric tables and BI semantic layer.
- **Verification challenge:** Submit query with broad date range and cartesian join; assert budget rejection.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### T17-06 · P1 incident interview — Semantically wrong metric with syntactically valid SQL

**Question:** You own this architecture. Symptom: Totals mismatch known report, denominator or currency/period inconsistent. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Ambiguous business definition, wrong join grain or unsupported transformation.

- **Impact / blast radius:** Downstream decisions based on wrong numbers.
- **Diagnose safely:** Compare generated SQL AST and result to authoritative metric spec/golden dataset; inspect grain, units and period.
- **Contain / immediate mitigation:** Suppress unverified metric, return uncertainty or approved report.
- **Recovery and fallback:** Correct semantic contract; retest metric reproducibility and reconcile affected outputs. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned metrics registry, grain/units checks, deterministic validator and gold suite.
- **Architectural alternative:** Typed intent with precompiled SQL.
- **Verification challenge:** Ask ambiguous revenue by currency/grain; require clarification or approved definition.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## 5. Hands-on challenge and success criteria

Test unsafe DDL, expensive Cartesian join, ambiguous fiscal quarter, incorrect aggregation and tenant predicate.

- Define expected throughput, p95/p99, correctness, security and cost constraints before testing.
- Run a baseline and 2×/10× illustrative load, then at least one dependency fault, bad input and permission/ACL test where applicable. Use mock models/synthetic data to avoid unnecessary spend and exposure.
- Explain bottleneck and blast radius; compare bounded retry, fail-fast, safe degradation, fallback and architectural alternative. No production changes required.
- Submit diagram, capacity worksheet, ADR, gap register, test evidence and postmortem. Use [NFR mastery](../SCALABILITY-ROBUSTNESS.md), [design review](../../templates/DESIGN-REVIEW.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).

## 6. Read and watch (topic-linked)

### Books

- [B01 — Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- [B04 — Petrov, Alex. Database Internals. O’Reilly.](https://www.oreilly.com/library/view/database-internals/9781492040330/) — Storage engines, indexing, transactions and distributed consistency.

### Videos, series and courses

- [V01 — Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- [V05 — AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- [V11 — Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- [V18 — CMU 15-445/645 Intro to Database Systems — official schedule](https://15445.courses.cs.cmu.edu/fall2026/schedule.html) — Database internals, indexing, transactions and lecture materials.

### Technical documentation / papers

- [R24 — PostgreSQL monitoring statistics documentation](https://www.postgresql.org/docs/current/monitoring-stats.html) — Connections, wait events and activity.
- [R27 — Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- [R28 — AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- [R29 — Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

[Week 06 full bibliography](../BIBLIOGRAPHY.md#week-06) · [Original official cloud reference catalog](../../sources/README.md). Some courses or books may require account/purchase; direct video series/portal links are labeled. Verify current provider details before implementation.
