# Interview assessment, answer framework and deliberate practice

[Course index](README.md)

## 7-part answer structure for architecture interviews

1. Clarify business requirements, intended use, users, throughput/latency/quality, privacy/data and failure constraints.
2. Define authority and contracts: request/response/state/identity, data source-of-truth, versioned plan, tool permissions.
3. Draw component responsibilities, control/data/assurance planes and dependencies. Map to GCP, AWS and Azure equally; state semantic differences.
4. Quantify capacity, quotas/TPM, storage, queue, scaling and costs, state assumptions and measurements needed; distinguish average vs tail.
5. Identify failure modes and blast radius. Diagnose with evidence/read-only commands; decide immediate mitigation, safe fallback, architectural alternatives and risk. Never blindly retry unknown writes.
6. Explain security/governance applicability, permission boundaries, data minimization/retention, negative tests and evidence; frameworks are not certifications.
7. Defend alternative trade-offs, migration/rollback, recovery verification, owner and residual risk. Say what you cannot guarantee and how you would test.

## Score yourself (0–100)

| Criterion | Points | Principal-level evidence |
|---|---:|---|
| Requirements and assumptions | 10 | Clarifies contradictory goals, measurable SLO and business invariant |
| Architecture and contracts | 15 | Identifies data authority, trust/control plane and dependencies |
| Cloud neutrality and component choices | 10 | All 3 viable mappings, real semantic gaps and trade-off |
| Scalability, cost and NFR | 20 | Correct units, token/DB/queue/bottleneck math, p95/p99, measured assumptions |
| Incidents, mitigation, fallback, alternatives | 20 | Fault containment, uncertain-side-effect safety, recovery test, safe degradation |
| Security, governance and evidence | 15 | ACL/region/identity, threat/risk control, legal applicability and independent verification |
| Communication and ADR | 10 | Direct recommendation, rejected option, residual risk and testable next decision |

90+: strong senior/principal practice answer; 75–89: solid design with gaps to challenge; 60–74: revise capacity/failure/security; below 60: revisit concepts. This is a practice rubric, not certification or an interview outcome prediction.

## Daily schedule

- 20–30 min read one topic and redraw architecture; 20 min answer 1–2 scenario questions without notes; 20 min work incident/command diagnosis and verify why unsafe commands are unsafe; 15 min score and write a revised answer.
- Weekly: all three cloud mappings, one design simulation, principal case and follow-up, capacity worksheet, ADR, gap register and postmortem template.
- Review wrong answers using a separate file of personal notes, repeating at 1, 3, 7 and 14 days. If time limited, prioritize unknown failure cases and architecture challenge over memorizing vendors.
- Practice simulated interviews: 45 min architecture whiteboard, 15 min cross-questions; interviewer changes requirement or introduces a failure. Defend fallback and alternative rather than repeating original diagram.
- Hands-on: use local synthetic mocks or explicitly authorized cloud sandboxes and budget limits. Never trigger production incidents or run destructive commands without control owner approval.

## Principal interview cross-question framework

For any solution, ask: What if throughput doubles? Model quota halves? One tenant floods? One region lost? Data rights revoked while cache warm? Worker commits but response lost? Judge approves false claim? Primary and fallback share failure domain? Cost estimate differs from billing? What is safe failure/alternate architecture? Which evidence verifies recovery? Use these probes to challenge every design.
