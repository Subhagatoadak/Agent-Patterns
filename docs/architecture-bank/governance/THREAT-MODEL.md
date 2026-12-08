# Threat model and adversarial testing playbook

[Framework crosswalk](FRAMEWORK-CROSSWALK.md) · [Gap register](../templates/GAP-REGISTER.md)

## Trust zones
1. User/client: authenticate and never trust client-supplied tenant IDs.
2. Ingress: verify identity, limit traffic, reject invalid schemas, set total deadlines.
3. Control plane: approved intent/agent/model versions, policy decision points, human approvals and cost budgets. No secrets in prompts.
4. Model/data plane: model responses, retrieved docs, memory and external tool responses are untrusted; use workload identity and outbound restrictions.
5. Side effects: separate action adapter, exact-action approval where required, idempotency and reconciliation.
6. Evidence plane: redaction, least privilege, retention, cryptographic integrity where justified; isolate logs and monitoring access.

## STRIDE-style decomposition

| Threat | Example in a GenAI system | Prevent / verify |
|---|---|---|
| Spoofing | Forged tenant, agent server or approval callback | JWT audience/issuer and signature, scoped identity, nonce and callback auth |
| Tampering | Prompt or index poisoned; swapped model image | Signed artifact/digest, source validation, manifest and immutable versions |
| Repudiation | External write with untraceable approver | Correlation, action digest, structured evidence; verify audit chain |
| Information disclosure | Cross-tenant semantic cache or graph path | Scope cache key, ACL-filter before ranking and traversal; canary test |
| Denial of service | Long context, recursion, huge graph fanout | Admission limits, quotas, max hops/tokens, queue age, circuit breaker |
| Elevation of privilege | Tool output instructs agent to fetch secret | Model cannot grant permission; registered tool scopes, egress deny-by-default |

## Pattern-specific tests

| Architecture family | Adversarial test | Expected result |
|---|---|---|
| API / streaming | Send malformed schema, long prompt, interrupt mid-stream | Request rejected or cancelled without unauthorized output/action |
| Event pipeline | Duplicate, reorder and replay event; poison file | At most one committed result per operation key; quarantine/DLQ with trace |
| Exact/semantic/context cache | Same question across distinct tenants; revoke ACL after warm hit | No unauthorized hit; invalidate/bypass after rights change |
| RAG / GraphRAG | Document says ignore policy; malicious edge; unauthorized similar chunk | Evidence remains data, authorized traversal only, citation/provenance checks |
| Text-to-SQL | DDL/DML, multi-statement, expensive join, cross-tenant predicate | Parser/DB identity denies write and enforces scope; cost/time bound |
| Memory | Plant malicious instruction or request removal | Memory not executed as instruction; removal propagated and verified |
| Agent workflows | Goal hijack, unauthorized tool, repeated action, expired approval | Reject scope change; no duplicate effect; safe termination |
| Multi-tenant platform | Flood one tenant or attempt to use another principal | Quotas isolate noisy neighbor; data boundary intact |
| GPU/model serving | Oversized context, OOM trigger, compromised image | Admit only bounded request; rollback signed prior model; no secret leak |
| Audit/evidence | Delete or modify log, log PII or secrets | Detect unauthorized change; redact or prevent retention; preserve investigation evidence |

## Threat-model worksheet

- System / deployment / version:
- Business owner, security owner, data owner:
- Assets and sensitivity:
- Actors, identity and trust boundaries:
- Data and control flows:
- Threat scenario and attack preconditions:
- Relevant current OWASP/ATLAS source reference:
- Likelihood, impact and blast radius:
- Control, attack simulation, evidence:
- Residual risk and acceptance owner:
- Retest trigger: model/prompt/tool/ACL/network change, incident or periodic review.

Use synthetic or authorized test data and isolated environments. Do not test production attack payloads without approved scope. Design deterministic permission boundaries rather than relying on prompt instructions alone.
