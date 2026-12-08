# 17 · Governed text-to-SQL and BI — incident runbook

[Incident library](../README.md) · [Architecture overview](../../patterns/17-governed-text-to-sql-and-bi/README.md) · [GCP blueprint](../../patterns/17-governed-text-to-sql-and-bi/gcp.md) · [AWS blueprint](../../patterns/17-governed-text-to-sql-and-bi/aws.md) · [Azure blueprint](../../patterns/17-governed-text-to-sql-and-bi/azure.md)

Severity is illustrative: P0 indicates critical security, integrity or safety risk needing immediate escalation; P1 major service/data impact; P2 contained degradation. Actual severity depends on observed scope, service objectives, risk and organization policy. All cases are hypothetical, not a record of real outages.

![Governed text-to-SQL and BI incident location and blast radius](17-governed-text-to-sql-and-bi.svg)

Architecture arrows in the original provider diagrams establish the dependency topology; the incident map identifies likely fault component, observed impact and containment. Actual dependency propagation must be verified by traces and deployment topology.

## 17-01 — Generated SQL bypasses read-only scope

**Initial severity: P0** · **Fault location:** Policy decision service  
**Cloud-specific component options:** GCP: Cloud Run policy service (OPA / custom) · AWS: ECS/Lambda policy service (OPA / custom) · Azure: Container Apps policy service (OPA / custom)

**Blast radius:** Warehouse, business records or cross-tenant rows.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | DML/DDL or disallowed join reaches execution logs. |
| Likely root causes | Raw SQL executed without AST/identity enforcement; model controls schema. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect query ID, parsed syntax, database role, row-level policy and touched tables. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Disable SQL tool, revoke overbroad role; contain affected workload and preserve evidence. |
| Mitigate and recover | Reconcile writes/access, restore approved read-only role, validate AST/entitlement tests. |
| Prevent recurrence | Read-only identity plus parser allowlist, parameterized intents, query limit and deny multi-statement. |
| Architectural alternative | Curated semantic layer or parameterized KPI templates. |
| Learning / verification exercise | Generate synthetic DROP/UPDATE and prohibited join; prove denied before execution. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Sensitive information disclosure; vector/embedding weaknesses where relevant.
- MITRE ATLAS — Review ATLAS credential, privilege abuse and exfiltration behaviors. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 17-02 — Model-generated query exhausts warehouse capacity

**Initial severity: P1** · **Fault location:** Analytics lake / warehouse  
**Cloud-specific component options:** GCP: BigQuery + Cloud Storage · AWS: S3 + Glue / Athena / Redshift · Azure: ADLS + Fabric / Synapse

**Blast radius:** Shared warehouse and analytics users, cost spike.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Bytes scanned/runtime, slots or concurrency high; queued queries. |
| Likely root causes | Cartesian join, unbounded scans or missing partition predicate. These are hypotheses, not proof. |
| Diagnose and isolate | Inspect query plan/estimate, bytes, partition pruning, query ID and tenant budget. Use the [databases diagnosis recipe](../CLOUD-DIAGNOSTICS.md#databases) for authorized read-only checks. |
| Immediate containment | Cancel safe read-only expensive query via approved procedure; limit new submissions. |
| Mitigate and recover | Rewrite query with required filters, verify result and cost estimate; restore traffic. |
| Prevent recurrence | Dry-run/cost caps, required partition predicate, max result/time, rate limits. |
| Architectural alternative | Pre-aggregated metric tables and BI semantic layer. |
| Learning / verification exercise | Submit query with broad date range and cartesian join; assert budget rejection. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Unbounded consumption.
- MITRE ATLAS — Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## 17-03 — Semantically wrong metric with syntactically valid SQL

**Initial severity: P1** · **Fault location:** Evaluator / verifier  
**Cloud-specific component options:** GCP: Cloud Run + approved model endpoint · AWS: ECS/Lambda + approved Bedrock model · Azure: Container Apps + approved model deployment

**Blast radius:** Downstream decisions based on wrong numbers.

| Phase | Incident-specific runbook |
|---|---|
| Detect / symptom | Totals mismatch known report, denominator or currency/period inconsistent. |
| Likely root causes | Ambiguous business definition, wrong join grain or unsupported transformation. These are hypotheses, not proof. |
| Diagnose and isolate | Compare generated SQL AST and result to authoritative metric spec/golden dataset; inspect grain, units and period. Use the [policy-evaluation diagnosis recipe](../CLOUD-DIAGNOSTICS.md#policy-evaluation) for authorized read-only checks. |
| Immediate containment | Suppress unverified metric, return uncertainty or approved report. |
| Mitigate and recover | Correct semantic contract; retest metric reproducibility and reconcile affected outputs. |
| Prevent recurrence | Versioned metrics registry, grain/units checks, deterministic validator and gold suite. |
| Architectural alternative | Typed intent with precompiled SQL. |
| Learning / verification exercise | Ask ambiguous revenue by currency/grain; require clarification or approved definition. |

**Release/recovery gate:** confirm affected data/state and scope, compare incident-specific signals against baseline, repeat the verification exercise and applicable negative authorization/quality checks; obtain incident owner approval before restoring full traffic. Record rollback/fallback version, evidence, unresolved gaps and residual risk. If effects are uncertain, reconcile instead of retrying.

**Framework mapping (candidate controls, applicability must be assessed):**
- NIST AI RMF — Measure/Manage (trace and test impact, containment and residual risk); Govern/Map for ownership and context. NIST SP 800-61r3 / CSF 2.0 incident-response practices guide evidence, prioritization, recovery and improvement.
- TOGAF — implementation governance (G), change management (H), update baseline/target gap and ADR; revisit data/application/technology decisions (C/D) as needed.
- OWASP — Misinformation; validation and grounding.
- MITRE ATLAS — Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Do not assign a technique ID without checking the current matrix.
- Law/privacy — Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability. See [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md) for applicability.

## Post-incident actions

Use the [response lifecycle and postmortem template](../RESPONSE-LIFECYCLE.md). Use a [gap register](../../templates/GAP-REGISTER.md) and [ADR](../../templates/ADR.md) for structural alternatives. See [official incident references](../SOURCES.md), [governance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md), and the [original architecture source catalog](../../sources/README.md).
