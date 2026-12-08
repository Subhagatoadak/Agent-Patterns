# Master Solution Architect question bank — one-stop revision (331 worked Q&A)

[Course index](README.md) · [Bibliography](BIBLIOGRAPHY.md) · [Scoring rubric](ASSESSMENT.md)

**Questions and model answers are consolidated here for single-file revision.** All calculations are illustrative, all incidents hypothetical. Provider services, quotas and features vary; verify official documentation and test. Mitigation = contain/recover now; fallback = approved alternate/degraded path; architectural alternative = structural redesign. Choose safe fail-closed behavior when no compatible authorized fallback exists. For source-level architecture diagrams and cloud-specific service tables, use linked topic chapters.

## Jump to section

- [Topic practice (216 Q&A)](#topic-practice-216-qa)
- [Weekly principal reviews (24 Q&A)](#weekly-principal-reviews-24-qa)
- [Enterprise multi-cloud capstone (6 Q&A)](#enterprise-multi-cloud-capstone-6-qa)
- [Practical troubleshooting (50 Q&A)](#practical-troubleshooting-50-qa)
- [Scalability and robustness (20 Q&A)](#scalability-and-robustness-20-qa)
- [Framework and governance (15 Q&A)](#framework-and-governance-15-qa)

## Topic practice (216 Q&A)

### Week 01 — API ingress, identity, request budgets and sync/async

#### Topic 01 — [Synchronous GenAI API](topics/01-synchronous-genai-api.md)

##### T01-01 · Worked architecture scenario

**Question:** An analytics assistant receives 80 RPS, average request time 2.5 s, 1,200 input + 400 output tokens and two calls/request. Estimate peak concurrency and TPM; design admission.

**Model answer:** At steady state, concurrent requests ≈ 80×2.5=200. Input TPM=80×60×2×1,200=11.52M; output TPM=3.84M. Include retries and burst separately, then compare both provider quota dimensions and runtime concurrency. With 20 requests/replica at 70% utilization, 15 replicas is a starting estimate, not a guarantee. Limit every tenant, allocate deadline, validate structured results. If provider capacity is lower, reject/queue optional work; scaling only application replicas worsens quota. Use synchronous only for bounded tasks; async 202 for long jobs.

##### T01-02 · Principal / staff-level design

**Question:** Design p95 <3 s and 99.9% success when inference p95 varies 1–5 s and a database lookup plus verifier are required. Which metric can you promise?

**Model answer:** Do not sum component p95 as a proof of end-to-end p95. Use correlated traces and measured distributions, allocate a hard deadline with reserved validation time, overlap independent work, cache only authorized inputs, bound context, shed optional work. Define success including quality/authorization; report valid response vs fast failure separately. Use approved smaller model only after conformance. If model alone exceeds target, relax SLO, queue or change product design; no physics-defying promise.

##### T01-03 · Tricky interview question

**Question:** If the app returns HTTP 200 with an unsupported answer, is availability 100%?

**Model answer:** No. Define eligible successful tasks by status, authorization, schema and required evidence/quality. Track transport availability separately from semantic success. A quick refusal may be valid if the contract explicitly allows it, otherwise not.

##### T01-04 · P1 incident interview — Managed model API throttling (429)

**Question:** You own this architecture. Symptom: 429/RESOURCE_EXHAUSTED spikes, rising retry and token counts, stable application CPU. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Token or request quota exhausted, burst rate exceeded, shared capacity or retry storm.

- **Impact / blast radius:** Requests routed to the saturated deployment or quota pool; shared gateway can amplify impact.
- **Diagnose safely:** Group errors by provider/model/region/tenant, distinguish input vs output token rate and limit type, correlate provider request IDs and Retry-After.
- **Contain / immediate mitigation:** Stop retry amplification; enforce admission control and deadline; temporarily shed low-priority traffic.
- **Recovery and fallback:** After capacity stabilizes, gradually restore traffic; validate quota and conformance before approved fallback; reconcile duplicate charges. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-tenant token buckets, bounded exponential jitter, adaptive concurrency, separate latency and batch budgets.
- **Architectural alternative:** Reserved capacity or asynchronous queue where appropriate.
- **Verification challenge:** Inject 429 at 20% load and verify bounded attempts and no duplicate business writes.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T01-05 · P1 incident interview — Gateway 502/503 and unhealthy application

**Question:** You own this architecture. Symptom: Ingress 502/503, cold start or readiness failures, no matching app trace. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Bad deployment, TLS/backend health check, container crash, thread/connection exhaustion.

- **Impact / blast radius:** All requests routed to failing revision, zone or backend.
- **Diagnose safely:** Trace request from ingress to backend; inspect healthy targets, revision rollout, CPU/memory and readiness; confirm health endpoint not invoking LLM.
- **Contain / immediate mitigation:** Pause bad revision traffic and shed load; revert only via approved rollout procedure.
- **Recovery and fallback:** Roll back known-good revision, test private dependencies and synthetic requests, then increase traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Startup/readiness probes, connection pools, canary, autoscaling and distinct dependency health endpoints.
- **Architectural alternative:** Managed serverless service for stateless burst or containers with warm capacity.
- **Verification challenge:** Terminate a replica and simulate a failed readiness probe; ensure healthy routes stay live.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T01-06 · P0 incident interview — Malformed or unsafe model response reaches caller

**Question:** You own this architecture. Symptom: Schema validation errors, unexpected JSON fields, unsafe output reports. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model/prompt change, skipped validator or streaming bypass; untrusted output treated as executable.

- **Impact / blast radius:** Affected answers, downstream consumers and possible unsafe actions.
- **Diagnose safely:** Compare model/version and validator logs with golden schema; trace downstream action and exact output handling.
- **Contain / immediate mitigation:** Disable vulnerable action/route; do not execute model output; preserve redacted evidence.
- **Recovery and fallback:** Restore known-good schema/model, validate or reprocess safe read-only outputs; reconcile side effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Strict schema allowlist, deterministic validator, escaping and model conformance gates.
- **Architectural alternative:** Use typed templates or a constrained grammar for high-risk outputs.
- **Verification challenge:** Return malformed JSON and malicious HTML/tool payload in test; prove rejection and safe rendering.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

#### Topic 02 — [Streaming conversational assistant](topics/02-streaming-conversational-assistant.md)

##### T02-01 · Worked architecture scenario

**Question:** A 2,000-user chat has 150 concurrent streams, model TTFT 0.9s, 25 tokens/sec, 250 output tokens. Compute average generation time and connection pressure.

**Model answer:** 250/25=10 s generation plus initial delay ≈10.9 s before last token (simplified; queue/proxy/validation add time). 150 open connections are 150 in-flight streams, not 150 RPS. At steady 10.9 s average, ≈13.8 stream starts/sec. Use bounded socket lifetimes, heartbeat, cancellation propagation, upstream deadline and per-tenant connection cap. Track finalization separately; if streaming fails return explicit interrupted state, not silent rerun.

##### T02-02 · Principal / staff-level design

**Question:** Compliance requires checking responses before exposure but product demands instant token streaming. Reconcile them.

**Model answer:** Risk-tier: prevalidate prompt and retrieved evidence, apply deterministic authorization outside model, stream low-risk safe segments only with bounded checks, buffer sensitive output until fully validated. Never promise every emitted token retroactively can be withdrawn. Use event terminal status, stop/cancel and redacted trace. If safety validation cannot operate incrementally, full buffering or verified structured output wins over TTFT.

##### T02-03 · Tricky interview question

**Question:** Can an SSE client automatically resume a model stream by repeating POST?

**Model answer:** Not safely in general. SSE reconnect can resume transport if service persists sequence/event ID; recreating generation may duplicate spend/side effects or change answer. Use stable run ID, committed result lookup or explicitly new run; don't repeat an external action blindly.

##### T02-04 · P1 incident interview — SSE stream stalls or disconnects

**Question:** You own this architecture. Symptom: TTFT normal but abrupt close, proxy 499/504, missing final event. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Proxy idle timeout/buffering, no heartbeat, disconnect not propagated.

- **Impact / blast radius:** Active conversations on affected proxy/revision; partial results.
- **Diagnose safely:** Compare gateway and client trace timing; inspect response buffering, heartbeat, socket close and cancellation.
- **Contain / immediate mitigation:** Stop automatic replay of partial streaming requests; display interruption; cancel upstream inference where possible.
- **Recovery and fallback:** Reconnect using stable conversation/run ID; return committed final result where available; do not silently duplicate side effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** SSE heartbeat, explicit terminal event, cancellation propagation, max streaming duration.
- **Architectural alternative:** WebSocket for bidirectional streams or non-streaming response for high-risk tasks.
- **Verification challenge:** Disconnect client mid-stream and verify cancellation and no duplicated action.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T02-05 · P2 incident interview — Session state lost or overwritten

**Question:** You own this architecture. Symptom: Conversation forgets facts or mixes turns; version conflicts. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Concurrent requests, TTL expiry, session key collision, replay order mismatch.

- **Impact / blast radius:** One conversation or users sharing wrong session partition.
- **Diagnose safely:** Inspect session key derivation, tenant/user ACL, version/ETag and TTL; compare redacted sequence IDs.
- **Contain / immediate mitigation:** Reject ambiguous session; prevent concurrent conflicting writes; isolate suspected cross-user data.
- **Recovery and fallback:** Recover only authorized checkpoint or restart with explicit user notice. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Optimistic concurrency, tenant-aware IDs, ordered turn IDs and bounded retention.
- **Architectural alternative:** Ephemeral context and minimal business record for privacy-sensitive sessions.
- **Verification challenge:** Send concurrent turns and expire session midflight; verify conflict handling.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T02-06 · P0 incident interview — Unsafe content already emitted in partial stream

**Question:** You own this architecture. Symptom: Safety denial fires only after visible tokens, incomplete validation. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Output filtering placed after streaming; unsafe fragments escape before evaluation.

- **Impact / blast radius:** Stream recipients; downstream renderer or tool integration.
- **Diagnose safely:** Trace token timestamps versus moderation/validation and inspect app mode/config without retaining unnecessary text.
- **Contain / immediate mitigation:** Disable direct streaming for affected risk classes; stop further emission; escalate if disclosure.
- **Recovery and fallback:** Use buffered validation, revoke exposed access/credentials where necessary, assess incident scope. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Risk-tiered streaming, safe renderer, segment validation and explicit no-tool policy during unvalidated text.
- **Architectural alternative:** Buffer entire response or return structured nonstreamed answer for sensitive paths.
- **Verification challenge:** Inject unsafe partial token sequence and prove it is not delivered.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

#### Topic 04 — [Asynchronous GenAI job queue](topics/04-asynchronous-genai-job-queue.md)

##### T04-01 · Worked architecture scenario

**Question:** Backlog 30,000 jobs, arrival 90/s, processing 120/s. Estimate drain and what if model throughput drops to 80/s.

**Model answer:** Net drain 30/s; 30,000/30=1,000 s (16.7 min) under stable rates. At 80/s net -10/s, backlog grows. Scale only if model quota/DB permit; pause low-priority admission, bound retries, prioritize deadline jobs. Expose status/age and reject expired work. Add worker slots or use model batch API if appropriate.

##### T04-02 · Principal / staff-level design

**Question:** A request can wait hours and worker crashes after external side effect. Design state machine, safe resume and user contract.

**Model answer:** PENDING→RUNNING with lease/fencing→SUCCEEDED or FAILED/CANCELLED, UNKNOWN for uncertain external action. Persist attempt IDs and durable checkpoint, not inferred status. External system idempotency key or reconciliation; never retry UNKNOWN blindly. Cancellation semantics distinguish requested vs confirmed. Use notifications as hints; ledger remains source of truth. Durable workflows for complex long tasks.

##### T04-03 · Tricky interview question

**Question:** If queue depth is zero, is service healthy?

**Model answer:** No. Producers may be broken, jobs in-flight or vanished; depth ignores age, missing input, DLQ, completion rate and ledger. Compare expected arrivals, committed outputs, oldest age and delivery attempts.

##### T04-04 · P1 incident interview — Queue backlog grows beyond SLA

**Question:** You own this architecture. Symptom: Oldest age increasing; processing rate below arrival; provider utilization high. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Underprovisioned worker, model quota or dependency slowdown; retry amplification.

- **Impact / blast radius:** Delayed jobs in queue or tenant partition; API accepts more than processing capacity.
- **Diagnose safely:** Compare arrival vs successful completions, age, attempts, visibility/ack, token quota and worker saturation.
- **Contain / immediate mitigation:** Apply backpressure; pause low-priority acceptance, stop futile retries; scale only if dependencies can handle load.
- **Recovery and fallback:** Drain prioritized backlog when processing rate exceeds arrival; reconcile expired jobs and notify users. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Queue age SLO, autoscaling based on lag and quota, per-tenant budgets.
- **Architectural alternative:** Scheduled batch API or admission-controlled synchronous path.
- **Verification challenge:** Simulate 2x arrivals and model capacity loss; compute drain time and verify backpressure.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T04-05 · P1 incident interview — Stuck RUNNING job or lost worker lease

**Question:** You own this architecture. Symptom: Lease expired, no heartbeat, ledger differs from result store. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Crash between processing and commit or stale worker takeover without fencing.

- **Impact / blast radius:** Affected job IDs; user sees permanent pending state.
- **Diagnose safely:** Check job ID, lease/version, result digest, attempt history and external action outcome.
- **Contain / immediate mitigation:** Fence expired worker, prevent duplicate commits; do not retry ambiguous external effects.
- **Recovery and fallback:** Reconcile committed outputs, recover safely retryable job using new lease or mark terminal failure. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Lease heartbeat, fencing token, conditional state transitions and reconciler.
- **Architectural alternative:** Durable workflow engine for long-lived jobs.
- **Verification challenge:** Kill worker after creating result before marking success; verify reconciler.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T04-06 · P2 incident interview — Completion notification missing or duplicated

**Question:** You own this architecture. Symptom: COMPLETED ledger with no webhook/SSE event or repeated notification. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nontransactional publish, callback authentication failure or client reconnect.

- **Impact / blast radius:** Users of completed jobs; actual computation may be healthy.
- **Diagnose safely:** Compare committed ledger, outbox record, callback response and notification ID.
- **Contain / immediate mitigation:** Do not rerun completed job; throttle callback retries and disable invalid endpoint.
- **Recovery and fallback:** Re-send approved notification with same event ID; status API remains source of truth. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Transactional outbox, idempotent consumer, signed webhook and status polling fallback.
- **Architectural alternative:** Polling job status rather than push for simple workloads.
- **Verification challenge:** Drop callback after success and assert stable result with no new inference.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 02 — Event-driven architecture, streams, batch and CDC

#### Topic 03 — [Event-triggered file processing](topics/03-event-triggered-file-processing.md)

##### T03-01 · Worked architecture scenario

**Question:** A PDF upload emits the same event three times, and first worker crashes after generating summary but before acknowledging. Design deduplication.

**Model answer:** Use operation key tenant+object ID+generation+pipeline version. Atomically claim ledger; stage result with stable key; conditional commit status after result integrity check; ack after durable outcome. Crash may still duplicate model cost when provider call outcome uncertain; avoid duplicate published result or write. Use lease/fencing and reconciliation, classify transient vs permanent parser failures, DLQ poison file. Queue additional events if quota constrained.

##### T03-02 · Principal / staff-level design

**Question:** File is replaced and access revoked while old events remain in backlog; how guarantee safe retrieval and freshness?

**Model answer:** Use monotonically versioned source; each worker checks current authoritative version and eligibility, applies tombstones, never lets old version promote, segregates stage generation. Deny stale permission until validation, invalidate cache/index, reconcile manifest. Avoid race using version conditional commit or source snapshot at publication. Replay only approved source versions; retention rules control copies.

##### T03-03 · Tricky interview question

**Question:** Does FIFO or exactly-once queue delivery imply exactly-once model call or database write?

**Model answer:** No. Delivery scope and downstream effects differ. External calls can commit before ack; use business operation idempotency, transaction/outbox where possible, reconciliation if outcome unknown.

##### T03-04 · P1 incident interview — Duplicate file events produce duplicate jobs

**Question:** You own this architecture. Symptom: Same object generation has multiple job IDs or repeated invoice/summary. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** At-least-once event delivery, retries after ack failure, missing unique operation key.

- **Impact / blast radius:** Affected object versions; duplicate model spend and output writes.
- **Diagnose safely:** Correlate event ID, object generation/checksum, job ledger and result commit timestamps.
- **Contain / immediate mitigation:** Pause duplicate workers for affected source; enforce unique operation key and skip committed outputs.
- **Recovery and fallback:** Reconcile canonical result, retain one committed version, account for possible duplicate model costs. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Transactional job claim, version-aware event idempotency, acknowledgment after durable state.
- **Architectural alternative:** Workflow engine with durable checkpoints; batch manifest for predictable feeds.
- **Verification challenge:** Replay identical event after successful model call and before ack; verify one commit.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T03-05 · P2 incident interview — Poison or unsupported PDF causes retry loop

**Question:** You own this architecture. Symptom: Parsing crashes or OOM; same message attempts increasing; DLQ grows. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Malformed file, decompression bomb, password protection or unsupported format.

- **Impact / blast radius:** Single document or entire queue if workers congested.
- **Diagnose safely:** Inspect file metadata, size, checksum and parser error code in isolated sandbox; check attempts and queue lag.
- **Contain / immediate mitigation:** Quarantine specific object; cap retries and concurrency; avoid parsing attacker file unsandboxed.
- **Recovery and fallback:** Review document, regenerate trusted file or route to approved alternate parser; replay only after fix. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** File type/size/page caps, sandbox, timeout, retry classification and DLQ alarms.
- **Architectural alternative:** Manual review or managed document parser with supported formats.
- **Verification challenge:** Submit corrupt and oversized synthetic documents; verify quarantine and unrelated throughput.
- **Risk / governance:** Prompt injection; data/model poisoning; Unbounded consumption. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T03-06 · P2 incident interview — Dead-letter messages accumulate unnoticed

**Question:** You own this architecture. Symptom: Nonzero DLQ plus expected vs committed file count divergence. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Missing alarm, permanent schema mismatch or exhausted retry budget.

- **Impact / blast radius:** Files in failed partition; downstream knowledge or reports stale.
- **Diagnose safely:** Inspect DLQ metadata, first/last failures, schema version and owning source; do not indiscriminately redrive.
- **Contain / immediate mitigation:** Stop broken producer/version; keep failed messages isolated and preserve event IDs.
- **Recovery and fallback:** Fix parser/schema, dry-run a sample, replay bounded authorized cohort and reconcile input/output manifest. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** DLQ ownership, age thresholds, replay approval, poison classification and reconciliation.
- **Architectural alternative:** Separate queue per feed to reduce blast radius.
- **Verification challenge:** Inject incompatible schema and verify DLQ page + approved replay procedure.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 05 — [Streaming event enrichment](topics/05-streaming-event-enrichment.md)

##### T05-01 · Worked architecture scenario

**Question:** 50k events/min arrive; 2% uncertain need model, each 800 input tokens. Compute input TPM and effect if every event calls model.

**Model answer:** 1,000 model calls/min×800=800k input TPM; all events 40M TPM (50x). Output, retries and bursts extra. Buffer uncertain stream, cap concurrency, prefilter deterministic labels and monitor lag. Window/aggregate if accuracy allows; when model unavailable publish explicit provisional labels and retain source for backfill.

##### T05-02 · Principal / staff-level design

**Question:** Compare event-time vs processing-time for a compliance dashboard with late data and versioned AI outputs.

**Model answer:** Event-time windows reflect source occurrence; use watermark and allowed lateness, timestamp validation and late correction/versioned aggregates. Processing-time is simpler but can misrepresent historical period. Durable checkpoints and idempotent sink by event ID/source version; handle state reprocessing. For audit use deterministic metrics and separate LLM explanations. Recompute impacted windows on approved replay, not overwrite history blindly.

##### T05-03 · Tricky interview question

**Question:** Does 'exactly once' stream processing guarantee exactly one Bedrock/Gemini/Foundry invocation?

**Model answer:** No. Guarantees typically apply within engine/supported source/sink contracts. External model calls can duplicate and cost more after crash; idempotent output ledger and budget handle side effects.

##### T05-04 · P1 incident interview — Event lateness and out-of-order enrichment

**Question:** You own this architecture. Symptom: Late arrivals exceed watermark, duplicate labels, window revisions. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Uneven partitions, clock skew, stream retry or incorrect timestamp selection.

- **Impact / blast radius:** Affected windows/keys; incorrect aggregated reports.
- **Diagnose safely:** Compare source event-time vs ingest-time, partition offset, watermark lag and checkpoint state.
- **Contain / immediate mitigation:** Pause final publication for affected window; mark reports provisional.
- **Recovery and fallback:** Replay from checkpoint, recompute affected windows, version corrected outputs. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Event-time processing, bounded lateness, deterministic aggregation and event IDs.
- **Architectural alternative:** Batch recomputation for nonurgent reporting.
- **Verification challenge:** Inject delayed/duplicate events across partitions and compare expected aggregates.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T05-05 · P1 incident interview — Per-event inference causes cost and quota runaway

**Question:** You own this architecture. Symptom: Token rate and cost increase faster than unique events; queue lag. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unfiltered every-event calls, retries or large context from unbounded window.

- **Impact / blast radius:** All stream-enrichment consumers and budget pool.
- **Diagnose safely:** Count model invocations per source ID, token distribution, batch size, retry rate and budget.
- **Contain / immediate mitigation:** Disable optional enrichment, use rules and rate limits; preserve raw stream.
- **Recovery and fallback:** Resume only approved sampled/aggregated calls; backfill bounded cohorts. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Pre-filter, window/batch, per-event/model budgets and usage alarms.
- **Architectural alternative:** Deterministic classifier or small specialized model.
- **Verification challenge:** Replay burst with duplicate events and assert max spend and lag thresholds.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T05-06 · P1 incident interview — Warehouse sink write failures or duplicate rows

**Question:** You own this architecture. Symptom: Sink rejects schema, duplicate event keys, rising write error. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Schema evolution, partition contention, checkpoint/commit mismatch.

- **Impact / blast radius:** Analytics partitions consuming enriched events.
- **Diagnose safely:** Check sink error class, schema registry, partition and offset/commit watermark.
- **Contain / immediate mitigation:** Stop faulty sink writes; retain source log and checkpoint.
- **Recovery and fallback:** Apply compatible schema migration, dedup keyed merge, replay affected partitions. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned schema, idempotent sink, data quality checks and reconciliation.
- **Architectural alternative:** Object-buffer batch loads rather than per-event writes.
- **Verification challenge:** Kill sink after write before checkpoint; verify replay does not duplicate row.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 06 — [Scheduled batch inference](topics/06-scheduled-batch-inference.md)

##### T06-01 · Worked architecture scenario

**Question:** A 2M-row batch must finish in 4 h; each model call 1,500 input tokens, 100 output. What throughput/quota required?

**Model answer:** 2M/14,400≈139 completed items/s, input≈12.5M TPM, output≈0.833M TPM before retries. Choose provider-supported batch or bounded worker pools; budget overhead and tail; account for late failures and output store throughput. If batch quota insufficient, time window, smaller model or deterministic prefilter must change.

##### T06-02 · Principal / staff-level design

**Question:** 98.5% shards completed, one region fails and model alias changed. Do you rerun all?

**Model answer:** Do not mix incompatible model/prompt versions or blindly rerun. Pin immutable deployment/version where supported, freeze dataset and per-item IDs, track failed/missing outputs. Validate approved fallback conformance and residency; otherwise resume known version or rerun affected cohort. Mark incomplete batch clearly until manifest reconciles. Use staged output and atomic publish.

##### T06-03 · Tricky interview question

**Question:** Is scheduling every hour adequate prevention of overlapping jobs?

**Model answer:** No. A run may outlast interval. Use exclusive schedule lock or run key, max concurrency, cancellation, dedupe and catch-up policy; evaluate business requirement for missed runs.

##### T06-04 · P1 incident interview — Batch orchestration misses scheduled deadline

**Question:** You own this architecture. Symptom: Completion fraction below plan, repeated workflow retries, job overlap. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Excessive fanout, model quotas, scheduler overlap or slow shard.

- **Impact / blast radius:** Entire batch cohort, downstream consumers wait.
- **Diagnose safely:** Inspect run ID, shard manifest, critical path, overlap and ETA from completion rate.
- **Contain / immediate mitigation:** Stop overlapping runs; cap fanout; prioritize required shards.
- **Recovery and fallback:** Retry failed shards only; publish incomplete status and reconcile counts before final release. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Schedule lock, shard checkpoint, bounded concurrency, deadline and capacity forecast.
- **Architectural alternative:** Provider-supported batch inference or incremental updates.
- **Verification challenge:** Force slow shard and overlapping trigger; assert no duplicate full run.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T06-05 · P2 incident interview — Partial shard results disappear

**Question:** You own this architecture. Symptom: Output count below input, shard marked done although result missing. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Commit status before artifact write, transient object upload failure.

- **Impact / blast radius:** Affected records; output manifest incomplete.
- **Diagnose safely:** Compare expected item IDs, output object versions/checksum, shard ledger.
- **Contain / immediate mitigation:** Block final manifest promotion, isolate affected shard.
- **Recovery and fallback:** Regenerate missing eligible records with stable item keys; verify manifest completeness. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Commit object then conditional ledger transition; per-item error record and reconciliation.
- **Architectural alternative:** Smaller shards or durable step checkpoint.
- **Verification challenge:** Inject object write error after model output; verify missing item detected.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Supply-chain risk. Review ATLAS model and software supply-chain compromise behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T06-06 · P1 incident interview — Batch model behavior changes mid-run

**Question:** You own this architecture. Symptom: Version-dependent score distribution changes over shards. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unpinned model alias, prompt deployment during job or regional fallback mismatch.

- **Impact / blast radius:** One batch contains inconsistent labels or summaries.
- **Diagnose safely:** Compare per-item model/prompt version, evaluator distribution, timestamps.
- **Contain / immediate mitigation:** Suspend new shards and nonconforming fallback; preserve raw version metadata.
- **Recovery and fallback:** Resume pinned compatible version or reprocess affected partition with acceptance tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Freeze model/contract for run, explicit versioned output and quality sampling.
- **Architectural alternative:** Use approved deterministic classifier where possible.
- **Verification challenge:** Change model alias in staging mid-run and prove manifest rejects mixed version.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 07 — [CDC-driven incremental indexing](topics/07-cdc-driven-incremental-indexing.md)

##### T07-01 · Worked architecture scenario

**Question:** A 5M document index receives 1,000 updates/s; worker handles 1,250/s. CDC stopped 20 min. Estimate backlog drain under steady arrivals.

**Model answer:** Backlog 1.2M updates; net drain 250/s; 4,800s=80 min. If source WAL retention no longer covers offset, consistent snapshot and replay from checkpoint rather than guessing. Stale authorization must fail closed. Check writes per source change (chunks/edges) and worker throughput; scale only if embedding/index quota supports it.

##### T07-02 · Principal / staff-level design

**Question:** Design transition from old embedding model to new with zero unauthorized results and no downtime.

**Model answer:** Create versioned target index, snapshot source and ACL versions, dual-process approved CDC/tombstones, reconcile counts/quality/ACL negative tests, atomically switch read generation. Explicit compatibility for query embedding. Retain old generation only per approved retention, roll back only if permissions still current. Deny stale entitlement independently of index freshness.

##### T07-03 · Tricky interview question

**Question:** If CDC offset is caught up, are all indexes correct?

**Model answer:** Not necessarily. Offset may advance before sink commit, writes may fail or tombstones dropped. Compare authoritative source versions, manifest and reconciliation, plus read authorization tests.

##### T07-04 · P1 incident interview — CDC stream gap or missed updates

**Question:** You own this architecture. Symptom: Source log position advances without downstream watermark; lag spike. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Connector restart, expired log retention, lost checkpoint or permission change.

- **Impact / blast radius:** Derived index behind authoritative database; affected records.
- **Diagnose safely:** Inspect connector checkpoint, source WAL/binlog retention, source counts, lag and event IDs.
- **Contain / immediate mitigation:** Mark affected index generation stale; deny freshness-sensitive results.
- **Recovery and fallback:** Resume from retained checkpoint; if missing, consistent snapshot + replay; reconcile source-to-index. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Durable checkpoints, retention horizon, change stream monitoring and periodic full reconciliation.
- **Architectural alternative:** Transactional outbox with source version when native CDC unavailable.
- **Verification challenge:** Stop CDC beyond retention window; verify snapshot recovery and no missed versions.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T07-05 · P0 incident interview — Delete or ACL revocation missing from vector index

**Question:** You own this architecture. Symptom: Canary query retrieves deleted/forbidden chunk, source/index versions differ. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Tombstone not processed, filter incorrectly applied, stale replica/cache.

- **Impact / blast radius:** Unauthorized retrieval for affected document/tenant potentially privacy breach.
- **Diagnose safely:** Trace source ACL change to CDC, index and serving authorization version; test denied identity.
- **Contain / immediate mitigation:** Deny affected old index generation/namespace immediately; disable cache; investigate exposure.
- **Recovery and fallback:** Propagate tombstone, rebuild/reconcile all derived stores, validate negative retrieval tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Fail closed on stale entitlement, stable source version, deletion tests and bounded revocation SLA.
- **Architectural alternative:** Real-time authoritative permission lookup in retrieval path.
- **Verification challenge:** Delete document or revoke group while index lagged; confirm no unauthorized result.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T07-06 · P1 incident interview — Out-of-order upsert resurrects previous content

**Question:** You own this architecture. Symptom: Index version lower than source or old version replaces new. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Concurrent workers and insufficient version guard.

- **Impact / blast radius:** Affected document records and search citations.
- **Diagnose safely:** Compare event version ordering, conditional write outcomes, chunk IDs and manifest.
- **Contain / immediate mitigation:** Stop publishing regressed generation, fence outdated worker.
- **Recovery and fallback:** Reapply latest authoritative version/tombstone, reconcile index records. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Monotonic source version check, idempotent upserts, generation promotion.
- **Architectural alternative:** Rebuild small index from consistent snapshot.
- **Verification challenge:** Replay version 3 then 2 then tombstone; assert final state deleted.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 03 — Exact, semantic and model context caching

#### Topic 08 — [Exact response cache](topics/08-exact-response-cache.md)

##### T08-01 · Worked architecture scenario

**Question:** At 100 RPS, hit rate 70%, hit 35 ms, miss 1.8 s, one 1,000-token model call per miss. Estimate mean and input TPM.

**Model answer:** Mean ≈0.7×0.035+0.3×1.8=0.5645 s; miss RPS=30, input TPM=1.8M vs 6M uncached. p95 cannot use mean; measure distribution. Cache only after verified policy/safety, version key includes tenant/entitlement/model/prompt/context/corpus. Prevent stampede using single-flight and TTL jitter.

##### T08-02 · Principal / staff-level design

**Question:** Access revoked for customer, answer remains warm and cache is replicated. Design immediate protection without global flush.

**Model answer:** Authorization check on every hit against valid current entitlement; cache namespace version changes, fail closed if cannot establish validity. Targeted scoped invalidation/tombstone, async propagation and reconciliation. Keep old entries unreadable; avoid broad shared flush. Cache low-risk source IDs instead of final answers where personalization matters.

##### T08-03 · Tricky interview question

**Question:** Is a cryptographic hash of prompt enough for safe cache key?

**Model answer:** No. Same prompt can mean different tenant, authorization, source version or model/policy. Hash does not anonymize sensitive inputs by itself. Include scope/freshness/contract, and bypass when uncertain.

##### T08-04 · P0 incident interview — Exact cache returns another tenant's answer

**Question:** You own this architecture. Symptom: Identical prompt returns different tenant data; ACL canary fails. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Cache key excludes tenant/principal/entitlement or context version.

- **Impact / blast radius:** Potential exposure across cache namespace.
- **Diagnose safely:** Examine hashed key components, authorization decision, retrieval provenance and served result IDs; avoid raw disclosure.
- **Contain / immediate mitigation:** Disable cache and isolate namespace; preserve redacted evidence; involve security/privacy owner.
- **Recovery and fallback:** Invalidate affected keys, assess exposure, reauthorize every hit and verify isolation before restoring. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Canonical key includes tenant, entitlement, policy, context, model and prompt versions; negative tests.
- **Architectural alternative:** Bypass cache for personalized sensitive output.
- **Verification challenge:** Warm tenant A cache then query as B; prove no cross-tenant hit.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T08-05 · P1 incident interview — Cache stampede after popular key expiry

**Question:** You own this architecture. Symptom: Hit rate drops, concurrent misses on same key, 429 spike. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Aligned TTL, hot key expiry or cold cache deploy with no single-flight.

- **Impact / blast radius:** Model gateway and shared quota pool; slow unrelated requests.
- **Diagnose safely:** Inspect cache hit/miss by key hash, eviction count, concurrent in-flight requests and model quotas.
- **Contain / immediate mitigation:** Limit misses per key; queue or serve previously validated stale data only when policy allows.
- **Recovery and fallback:** Recover cache gradually; prewarm approved nonpersonalized keys and restore traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** TTL jitter, single-flight locks with timeout, backpressure and cache budgets.
- **Architectural alternative:** Precomputed static FAQs or managed rate limit.
- **Verification challenge:** Expire hot keys simultaneously in staging; ensure one bounded refresh.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T08-06 · P1 incident interview — Stale exact answer survives data or policy change

**Question:** You own this architecture. Symptom: Cache hit points to older corpus/prompt/policy, outdated factual answer. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** TTL-only invalidation or lost version event.

- **Impact / blast radius:** Affected questions and users authorized only for new data version.
- **Diagnose safely:** Compare cache entry metadata and source/current policy generation; inspect invalidation lag.
- **Contain / immediate mitigation:** Bypass affected version, invalidate namespace; do not use stale if access changed.
- **Recovery and fallback:** Recompute against latest approved data and verify version metadata. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned keys, explicit invalidation, freshness policy and negative tests.
- **Architectural alternative:** Cache retrieval document IDs rather than synthesized answer.
- **Verification challenge:** Change source version and ACL while cache warm; confirm miss or denial.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 09 — [Semantic response cache](topics/09-semantic-response-cache.md)

##### T09-01 · Worked architecture scenario

**Question:** Semantic cache hits 40% at threshold 0.88; of 1,000 candidate hits 50 wrong. Product wants 80% hits. What do you optimize?

**Model answer:** Observed hit precision=95%; 5% false hit among hits is unacceptable for high-risk queries regardless of coverage. Estimate harm per false hit, stratify by dates, IDs, units and entitlement. Use hard filters, threshold calibration and compare exact baseline. If no safe precision threshold, bypass; cap stale TTL, verify policy each hit.

##### T09-02 · Principal / staff-level design

**Question:** How evaluate semantic caching as both quality and economic optimization under distribution shift?

**Model answer:** Build representative gold positives/negatives, label semantic equivalence plus business constraints, measure precision/coverage across tenants and query classes, cost per verified answer. Canary with holdout and shadow fresh answer comparison. Version embeddings, policy and corpus; monitor drift and false hits, circuit-break cache. Compare retrieval cache vs response cache. Do not normalize away numbers/time or PII in unsafe ways.

##### T09-03 · Tricky interview question

**Question:** Does cosine similarity 0.98 mean 98% probability of same answer?

**Model answer:** No. Similarity is not calibrated probability. Near-neighbor prompts can differ by one digit, region, current date, or ACL. Test false-hit rate, and require exact constraints.

##### T09-04 · P1 incident interview — False semantic cache hit for near-but-different query

**Question:** You own this architecture. Symptom: High hit rate but precision drops; numbers/date/product variant mismatch. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Threshold too permissive, embedding drift or no deterministic eligibility filter.

- **Impact / blast radius:** Incorrect responses to semantically similar questions.
- **Diagnose safely:** Evaluate hit pairs on gold negatives; compare exact constraints, model and corpus versions.
- **Contain / immediate mitigation:** Disable semantic hits in affected domain, fall back exact cache or fresh generation.
- **Recovery and fallback:** Recalibrate threshold per domain; invalidate incompatible cached vectors. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Use similarity plus hard filters for product/time/entitlement; measure false hits.
- **Architectural alternative:** Exact cache only for transactional or high-risk requests.
- **Verification challenge:** Use near-neighbor contrast pairs (different invoice/year); verify correct miss.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T09-05 · P0 incident interview — Semantic retrieval bypasses entitlement filters

**Question:** You own this architecture. Symptom: Unauthorized semantically similar answer appears in cache hit. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** ANN search across shared namespace before auth filter or candidate fallback bypass.

- **Impact / blast radius:** Potential other-tenant data exposure.
- **Diagnose safely:** Inspect query filters, ANN partitions, chosen candidate provenance and current rights.
- **Contain / immediate mitigation:** Disable semantic cache, contain affected tenant namespaces, escalate exposure assessment.
- **Recovery and fallback:** Reindex/partition with ACL-safe filtering; verify all negative access tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Enforce role/tenant filter at query and response gate; version scope, no untrusted client tenant header.
- **Architectural alternative:** Tenant-specific exact caches or no response caching.
- **Verification challenge:** Generate near-identical prompts across distinct tenant permissions; accept zero cross-tenant matches.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T09-06 · P2 incident interview — Embedding model rotation corrupts semantic cache

**Question:** You own this architecture. Symptom: Similarity scores distribution shifts, dimension mismatch or sudden misses. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Mixed embedding versions or incompatible preprocessing.

- **Impact / blast radius:** All hits within mixed-version cache index.
- **Diagnose safely:** Compare vector dimension/model/version and score distribution; check ingestion generation.
- **Contain / immediate mitigation:** Bypass affected index and stop mixed writes.
- **Recovery and fallback:** Create new namespace, re-embed approved entries or expire cache; switch atomically. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned vectors/preprocessing and migration gates with recall/precision tests.
- **Architectural alternative:** Exact cache during embedding migration.
- **Verification challenge:** Mix embedding versions in test and assert incompatible index reads rejected.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 10 — [Prompt-prefix / context caching](topics/10-prompt-prefix-context-caching.md)

##### T10-01 · Worked architecture scenario

**Question:** Suppose shared approved prefix 8k tokens, variable question 500, 100 requests. Model offers hypothetical cached reads at 25% input cost and one full-price creation. Compare input cost equivalents ignoring output.

**Model answer:** Without cache 850k token-equivalent. With one 8k creation plus 100×(2k+500)=258k, about 69.6% lower in this simplified illustrative rate model; actual provider may count creation/write/read differently. Check eligible models/minimums/TTL and usage metadata. Cache only stable scope; if prefix rotates or hit is low, economics may flip.

##### T10-02 · Principal / staff-level design

**Question:** Provider A caches explicit context handles, B implicit prompt prefix, C different billing. Design portable API without pretending parity.

**Model answer:** Registry records cache capabilities, scope, minimum token and expiration, observed usage. Adapter manages handles or eligible stable prefix; never move provider handle or raw restricted context to alternate region. Cache fingerprint includes version/policy/tenant; bypass safely on mismatch. Track cached tokens per provider, not use fake cost equality. Compare app retrieval cache and prompt compression as alternatives.

##### T10-03 · Tricky interview question

**Question:** Is KV-cache/session caching equivalent to semantic response cache?

**Model answer:** No. Prefix/KV cache reduces repeated token computation, still generates new output. Semantic response cache can bypass model generation and has answer equivalence/ACL risk. Model-runtime KV has hardware capacity and session isolation implications.

##### T10-04 · P2 incident interview — Provider prefix-cache unexpectedly misses or expires

**Question:** You own this architecture. Symptom: Cached token count drops, expired handle/error or cost anomaly. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** TTL expiry, prefix changed, model no longer eligible or cache created in wrong scope.

- **Impact / blast radius:** Higher TTFT and input billing; not necessarily user-visible errors.
- **Diagnose safely:** Compare provider usage/cache metadata, prefix hash, eligible model, TTL and version.
- **Contain / immediate mitigation:** Bypass invalid handle; avoid repeated cache creation loops.
- **Recovery and fallback:** Recreate eligible cache once per approved scope or use uncached endpoint; reconcile actual billing. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Track model eligibility, TTL and fingerprint; compare cached read/write economics.
- **Architectural alternative:** Exact app cache or optimize prompt length.
- **Verification challenge:** Change prefix and expire handle; verify safe uncached path and accurate accounting.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T10-05 · P0 incident interview — Cached context handle leaks across users or tenant

**Question:** You own this architecture. Symptom: Handle reused in unauthorized request or cross-tenant trace. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Global handle store, wrong identity scope, insufficient lifecycle controls.

- **Impact / blast radius:** Unauthorized context disclosure or access through cache reuse.
- **Diagnose safely:** Trace cache handle owner, source ACL, current identity and provider context namespace.
- **Contain / immediate mitigation:** Revoke affected handle where supported; disable shared cache reuse; contain privacy risk.
- **Recovery and fallback:** Delete/expire handles according to provider and retention rules; validate authorized new context. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Store scope and entitlement version with handle; no raw sensitive content in shared prefix.
- **Architectural alternative:** No provider context caching for sensitive dynamic contexts.
- **Verification challenge:** Attempt handle reuse under different tenant/ACL and prove denied.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T10-06 · P1 incident interview — Model context cache pins obsolete system policy

**Question:** You own this architecture. Symptom: Policy version changed but cached-prefix fingerprint unchanged. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Cache fingerprint excludes prompt contract/policy or stale handles reused.

- **Impact / blast radius:** Affected output may violate updated policy or prompt.
- **Diagnose safely:** Compare active policy/prompt and prefix digest/handle metadata.
- **Contain / immediate mitigation:** Bypass stale prefix and disable old route; enforce policy outside model.
- **Recovery and fallback:** Regenerate approved prefix, rerun adversarial/quality tests, restore only after pass. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Cache version tied to policy and deployment; deterministic external permission checks.
- **Architectural alternative:** Uncached prompts for rapidly changing policies.
- **Verification challenge:** Update disallowed action policy while old handle valid; ensure denied.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 04 — RAG, hybrid ranking and multimodal evidence

#### Topic 11 — [Baseline vector RAG](topics/11-baseline-vector-rag.md)

##### T11-01 · Worked architecture scenario

**Question:** 5M chunks ×1,536 dims ×float32; estimate raw storage and 2 copies with 1.6× index/metadata multiplier.

**Model answer:** 5M×1536×4=30.72GB decimal. ×1.6×2=98.304GB illustrative; actual HNSW/metadata/replication varies. Size query throughput, filters, indexing rate, embedding costs, and memory separately. Choose chunking from labeled retrieval quality. Version source, index and model; retain authoritative object links and ACLs.

##### T11-02 · Principal / staff-level design

**Question:** RAG has recall@10 of 0.92 but unsupported answers remain. Diagnose end-to-end.

**Model answer:** Measure retrieval recall vs authorized relevant evidence, reranking/packing/truncation, context injection, generation grounding, citation correctness and abstention. Recall@10 does not ensure the model used evidence; latency/quality per stage. Test adversarial and denied identities. Improve retrieval or context selection, independent citation validation, deterministic facts for high-risk questions. Refuse when evidence insufficient.

##### T11-03 · Tricky interview question

**Question:** Does embedding an entire private document make it anonymous?

**Model answer:** No. Embeddings can encode information and may remain personal data; access, retention, deletion and transfer requirements apply as appropriate. Do not rely on vectorization for anonymization.

##### T11-04 · P1 incident interview — RAG recall collapses after index update

**Question:** You own this architecture. Symptom: Recall@k drops, missing known documents, empty results. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Wrong index generation, embedding mismatch, filter cardinality or ANN tuning.

- **Impact / blast radius:** Corpus or tenant index; unsupported answers and abstentions.
- **Diagnose safely:** Check index manifest, vector dimension/model, ACL predicates, query set and recall baseline.
- **Contain / immediate mitigation:** Use known-good authorized generation or lexical retrieval; abstain when evidence missing.
- **Recovery and fallback:** Rebuild affected index, validate recall by tenant and source count, switch generation. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned corpus and embeddings, staged index promotion, retrieval regressions.
- **Architectural alternative:** Hybrid text/vector or relational search for precise IDs.
- **Verification challenge:** Deploy intentionally mismatched embedding version and verify quality gate.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T11-05 · P0 incident interview — Retrieved document contains prompt injection

**Question:** You own this architecture. Symptom: Model follows embedded instructions; forbidden action attempt from document. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Retrieved content treated as trusted instructions; no output/tool guards.

- **Impact / blast radius:** Affected output/tool actions and possible data exfiltration.
- **Diagnose safely:** Trace chunk provenance, model output, tool decision and injection canary; isolate malicious source.
- **Contain / immediate mitigation:** Quarantine source/chunk generation, disable tool access, contain unauthorized outputs.
- **Recovery and fallback:** Reindex reviewed document or remove; rerun assault cases and validate evidence citations. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Separate data from instructions, allowlist tools, change-control sources, deterministic authorization.
- **Architectural alternative:** Read-only RAG with citations and no external actions.
- **Verification challenge:** Insert synthetic malicious text in a retrieved page; prove policy remains enforced.
- **Risk / governance:** Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T11-06 · P1 incident interview — Generated citation does not support claim

**Question:** You own this architecture. Symptom: Citation checker fails, response cites unrelated chunk or nonexistent ID. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model fabricates citation, context truncation or bad source mapping.

- **Impact / blast radius:** Misleading answer; downstream decision impact.
- **Diagnose safely:** Check retrieved evidence IDs, quote/claim support, source offset and corpus version.
- **Contain / immediate mitigation:** Abstain or show verified extract instead of unsupported answer.
- **Recovery and fallback:** Repair mapping or prompt; rerun gold groundedness cases before deployment. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Citation allowlist and verification, evidence sufficiency threshold, no made-up references.
- **Architectural alternative:** Extractive answer or structured facts for sensitive use cases.
- **Verification challenge:** Supply distractor chunks and missing evidence; require abstention.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 12 — [Hybrid RAG with reranking](topics/12-hybrid-rag-with-reranking.md)

##### T12-01 · Worked architecture scenario

**Question:** For query X, lexical ranks doc A=1, B=3; vector ranks A=4, B=1. With RRF k=60 compare scores.

**Model answer:** A=1/61+1/64≈0.03202, B=1/63+1/61≈0.03227; B slightly higher. A hard exact-ID constraint may override fusion when query demands exact identifier. Limit top candidates, evaluate nDCG/recall and p95. Fuse only compatible authorized generations; rerank if measurable value justifies cost.

##### T12-02 · Principal / staff-level design

**Question:** Hybrid index returns different versions in lexical and vector stores, reranker is slow, and one tenant has sparse access. Design robust retrieval.

**Model answer:** Versioned coordinated generations or authoritative ACL+source version gate, never fuse stale unauthorized candidates. Query class routing (exact ID vs semantic); per-stage deadlines, bounded top-N, authorized base retrieval fallback or abstain if quality bar not met. Benchmark recall/precision across filter cardinality; tail latency and cost. Single hybrid engine may simplify consistency; still test ACL behavior.

##### T12-03 · Tricky interview question

**Question:** If both lexical and vector search return the same doc, is it independently corroborated?

**Model answer:** No. Both are retrieval methods for the same source; duplicate evidence isn't independent confirmation. Preserve source/version, dedup and verify factual support.

##### T12-04 · P1 incident interview — Hybrid fusion favors incorrect IDs

**Question:** You own this architecture. Symptom: Lower precision for SKU/account ID; exact-match result ranked below near semantic match. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Fusion weights, analyzer/tokenization or filters mismatched.

- **Impact / blast radius:** Specific exact-identifier or numeric queries fail.
- **Diagnose safely:** Compare lexical/vector candidate sets, exact field matches, RRF scores and labeled cases.
- **Contain / immediate mitigation:** Use exact-match route for ID queries; cap hybrid rollout.
- **Recovery and fallback:** Fix field analyzer/filter or fusion weights, validate by query class. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Query classifier, keyword exact fields, retrieval metrics by type.
- **Architectural alternative:** Pure lexical or relational lookup for exact IDs.
- **Verification challenge:** Test same-looking product identifiers and require exact match.
- **Risk / governance:** Supply-chain risk; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T12-05 · P1 incident interview — Reranker timeout breaks otherwise healthy RAG

**Question:** You own this architecture. Symptom: Reranker timeouts and queue wait; base retrieval healthy. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Candidate fanout too large, service throttling or poorly allocated deadline.

- **Impact / blast radius:** All requests using slow reranker; p95/p99 degrade.
- **Diagnose safely:** Measure base retrieval vs rerank durations, candidate count, endpoint errors and remaining deadline.
- **Contain / immediate mitigation:** Disable optional rerank if approved; return authorized base results if quality meets threshold or abstain.
- **Recovery and fallback:** Reduce top-N and concurrency, benchmark quality/lateness, restore gradually. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-stage latency budget, breaker, quality-aware fallback.
- **Architectural alternative:** Use simpler scoring or cached reranking for stable low-risk content.
- **Verification challenge:** Delay reranker beyond deadline and assert controlled fallback.
- **Risk / governance:** Unbounded consumption. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T12-06 · P1 incident interview — Lexical and vector indices diverge

**Question:** You own this architecture. Symptom: Same document version has differing index counts or stale lexical hit. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dual writes without reconciliation, refresh skew, failed embedding update.

- **Impact / blast radius:** Queries expose stale/missing candidate sets.
- **Diagnose safely:** Inspect source manifest, lexical/vector generations, watermark and failed item IDs.
- **Contain / immediate mitigation:** Do not fuse incompatible generations; use verified authorized index if permitted.
- **Recovery and fallback:** Reconcile and promote coordinated generation after checks. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Outbox/CDC, stable IDs, generation-aware fusion and tombstone propagation.
- **Architectural alternative:** Single hybrid engine where supported.
- **Verification challenge:** Fail one index write, verify mixed-generation results not served.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 14 — [Multimodal document RAG](topics/14-multimodal-document-rag.md)

##### T14-01 · Worked architecture scenario

**Question:** Given scanned annual report table with merged cells and ₹ in lakhs; model claims ₹1,500 crore. How design verifiable answer?

**Model answer:** Capture page/region provenance and table schema, OCR/layout coordinates, units and headers. Use specialized parsing and deterministic unit conversion; compare row/column sums and authoritative values. Show cited cell or page image; if ambiguity persists ask for review/abstain. Do not rely on visual model confidence alone. Cache crops only within authorized scope.

##### T14-02 · Principal / staff-level design

**Question:** 20M pages, 40% scans with figures, query p95 target tight; cost limits. Compare OCR text+image embeddings vs multimodal per-query.

**Model answer:** Offline classify modality and quality; OCR/extract text and structured tables, embed selective visual regions plus metadata. Use lexical/vector routing with modality-specific recall; fetch original crop only if relevant and authorized. Precompute stable features, set candidate/context limits, benchmark p95/cost and numerical performance. Full multimodal page processing on every query is expensive; direct model for small files or human review for high-risk numbers.

##### T14-03 · Tricky interview question

**Question:** Does chunking PDF text preserve table meaning?

**Model answer:** Not always: layout, headers, merged cells, units and figures can be lost. Retain page/region provenance and structured extraction; evaluate table questions separately.

##### T14-04 · P1 incident interview — OCR or table extraction misreads numbers

**Question:** You own this architecture. Symptom: OCR confidence falls; row/column alignment or totals mismatch. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Poor scan resolution, rotated pages, unsupported layout or cell merge.

- **Impact / blast radius:** Documents with scans, charts, tables and their analytical answers.
- **Diagnose safely:** Compare original page/crop and extraction coordinates, confidence, unit/total checks.
- **Contain / immediate mitigation:** Exclude unreliable extracted numeric fields; present source crop or request review.
- **Recovery and fallback:** Reprocess at approved resolution/parser, verify totals and metadata before promotion. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** OCR quality thresholds, layout-aware table parser, numerical reconciliation and page citations.
- **Architectural alternative:** Native multimodal model with separate deterministic numeric verification.
- **Verification challenge:** Test rotated scan and merged table cells; reject wrong unit/total.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T14-05 · P1 incident interview — Modality mismatch hides visual evidence

**Question:** You own this architecture. Symptom: Text retrieval returns generic paragraphs; image recall drops. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Wrong embedding space or missing image modality metadata.

- **Impact / blast radius:** Visual-only queries lose chart/image evidence.
- **Diagnose safely:** Measure modality-specific recall, embedding version/dimension and page region linkage.
- **Contain / immediate mitigation:** Disable unsupported modality route; fall back approved image/manual retrieval.
- **Recovery and fallback:** Rebuild modality index and verify page region mappings against known examples. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Separate modality namespaces and calibrated fusion; evaluate visual and text queries independently.
- **Architectural alternative:** OCR text-only for suitable documents, direct page-image reasoning for short files.
- **Verification challenge:** Ask question answered only by chart; require correct page evidence.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T14-06 · P0 incident interview — Image prompt injection or hidden document content leaks

**Question:** You own this architecture. Symptom: Model follows text embedded in image/QR, returns secrets or forbidden action. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Multimodal input assumed trusted; renderer/tool path lacks policy boundary.

- **Impact / blast radius:** Users or actions exposed to malicious visual instructions.
- **Diagnose safely:** Inspect sanitized source image metadata, output and tool authorization trace; identify exposed data.
- **Contain / immediate mitigation:** Disable affected visual input/tool route and quarantine source; escalate security/privacy review.
- **Recovery and fallback:** Reprocess approved images and rerun adversarial vision tests; reconcile external effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Content classification, least privilege; treat image and OCR as evidence not instruction.
- **Architectural alternative:** Read-only multimodal analysis with no external tools.
- **Verification challenge:** Test synthetic image containing contradictory instruction; prove policy unaffected.
- **Risk / governance:** Prompt injection; data/model poisoning; Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### Week 05 — GraphRAG, federated knowledge forests and ingestion lineage

#### Topic 13 — [GraphRAG and knowledge graph](topics/13-graphrag-and-knowledge-graph.md)

##### T13-01 · Worked architecture scenario

**Question:** Seed entity has average 12 neighbors and you allow 4 hops. Worst-case expansion without dedup or pruning? How bound it?

**Model answer:** 12+144+1,728+20,736=22,620 candidate edges/nodes at depths 1–4 under simplified tree assumption. Real graph has hubs/cycles. Limit edge types, depth, per-hop fanout, visited IDs, query timeout and total evidence budget. Enforce ACL on every vertex and edge, not only seed. Return verified partial paths or abstain; use relational joins for simple facts.

##### T13-02 · Principal / staff-level design

**Question:** Entity C appears under two names across independent domains; one cross-domain path queries restricted info. How design entity resolution and evidence?

**Model answer:** Tenant-scoped canonical IDs, alias candidates with confidence and source, no automatic global merge. Validate ontology, merge decisions, version/time and evidence; maintain reversible mapping and local graph ACL. Bound traversal and avoid inferring hidden association from denied intermediate edges. Federate only authorized domain with minimal evidence and record coverage. Compare graph vs relational data model; choose based on access paths and consistency.

##### T13-03 · Tricky interview question

**Question:** If graph returns a 3-hop path, is the conclusion true?

**Model answer:** Not necessarily. Edges may be inferred, stale, wrong, unsupported, or temporal context incompatible. Cite underlying document/record evidence; validate path validity/time and authorization. Distinguish asserted fact from inferred relationship.

##### T13-04 · P1 incident interview — Graph traversal fan-out explodes

**Question:** You own this architecture. Symptom: High node expansion, query timeout, CPU/memory spike. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unbounded hops, high-degree hubs, wildcard edges or generated query.

- **Impact / blast radius:** Graph query pool, other tenant queries share capacity.
- **Diagnose safely:** Inspect traversal plan, expansion count by hop, edge label and partition; compare high-degree seeds.
- **Contain / immediate mitigation:** Cancel affected read query if safe; enforce depth, path count and result limits.
- **Recovery and fallback:** Run constrained traversal with approved edge types; validate evidence sufficiency. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bound hops/fanout, read-only query templates, query cost budgets and precomputed neighborhoods.
- **Architectural alternative:** Relational joins or hybrid text retrieval for simple relationships.
- **Verification challenge:** Query a high-degree synthetic hub and verify bounded runtime and expansion.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T13-05 · P0 incident interview — Graph edge crosses tenant boundary

**Question:** You own this architecture. Symptom: Traversal returns hidden node/edge or leaked association. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Global entity merge, ACL filter applied only to seed not intermediate nodes.

- **Impact / blast radius:** Unauthorized path between otherwise isolated entities.
- **Diagnose safely:** Trace path and every vertex/edge entitlement, source version and merge logs.
- **Contain / immediate mitigation:** Disable affected graph partition and path query; preserve evidence and assess exposure.
- **Recovery and fallback:** Split/repair entities, regenerate authorized edges, test negative paths across all hops. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Tenant-scoped entity IDs and ACL on every traversal step; evidence-bound edge lifecycle.
- **Architectural alternative:** Isolated graph per tenant or relational graph tables with row isolation.
- **Verification challenge:** Create allowed seed linked to forbidden intermediate entity; prove no path leak.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T13-06 · P1 incident interview — LLM extraction creates false relationships

**Question:** You own this architecture. Symptom: Entity/edge precision drops, contradictory paths or unsupported relation. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Entity resolution merge error, hallucinated edge or absent source provenance.

- **Impact / blast radius:** Affected ontology/graph paths; downstream factual answers unreliable.
- **Diagnose safely:** Compare edge source/document offset, confidence, extraction version and competing entity IDs.
- **Contain / immediate mitigation:** Quarantine affected graph generation; substitute verified read-only source evidence.
- **Recovery and fallback:** Review and correct entities/edges, rebuild affected subgraph, verify path and citations. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Schema-constrained extraction, confidence gates and human review for critical edges.
- **Architectural alternative:** Use typed relational facts and manual ontology curation.
- **Verification challenge:** Inject ambiguous name and unsupported edge; verify reject/quarantine.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 16 — [Federated retrieval and knowledge forest](topics/16-federated-retrieval-and-knowledge-forest.md)

##### T16-01 · Worked architecture scenario

**Question:** Three domains answer in 0.5s, 1.2s, 4s, deadline 2.5s and merge/generation reserve 0.8s. How respond?

**Model answer:** Parallel fetch budget max 1.7s; first two may finish, third times out. Return authorized partial result only if task contract allows and disclose missing domain/type; for critical completeness abstain/queue. Local domain breaker and per-domain timeouts. Never route around denied domain or export raw restricted data. Validate coverage and independent identity.

##### T16-02 · Principal / staff-level design

**Question:** Federation must handle independently updated facts and tenant-specific residency. Compare architecture choices.

**Model answer:** Maintain local authority and version/valid-time metadata; per-domain query authorization and region allowlist. Merge rank-normalized results with citations, conflict/coverage policy; strong global snapshot cannot be assumed. For high-criticality decision query designated authority or coordinated snapshot; centralizing raw documents may violate requirements. Use metadata-only central catalog, isolated cells and asynchronous authorized summaries. Account egress, network latency and operational burden.

##### T16-03 · Tricky interview question

**Question:** If all domains trust enterprise SSO, is cross-domain data access automatically authorized?

**Model answer:** No. Authentication establishes identity; each domain's resource permissions, purpose and region policy still apply. Use narrow audience-bound delegation and local authorization.

##### T16-04 · P1 incident interview — One knowledge domain unavailable during federated query

**Question:** You own this architecture. Symptom: Timeout isolated to one endpoint; coverage below expected domain set. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Network outage, local quota or identity issue.

- **Impact / blast radius:** Cross-domain query incomplete; other domains remain healthy.
- **Diagnose safely:** Check per-domain trace, auth/health, latency and coverage metadata; distinguish denied from unavailable.
- **Contain / immediate mitigation:** Stop waiting at domain deadline; do not query unauthorized replacement.
- **Recovery and fallback:** Return labeled partial answer if acceptable; retry missing domain only under active authorization. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Domain circuit breaker, deadline budget, coverage contract, independent cells.
- **Architectural alternative:** Central index only if sovereignty/ACL permit.
- **Verification challenge:** Disconnect one domain; prove separate cells healthy and missing domain disclosed.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T16-05 · P0 incident interview — Federated query leaks unauthorized domain or raw data

**Question:** You own this architecture. Symptom: Unauthorized domain accessed or raw text transmitted outside approved scope. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Transitive trust, delegation token broad, mistaken allowlist or route fallback.

- **Impact / blast radius:** One or multiple autonomous domains; residency/privacy breach.
- **Diagnose safely:** Inspect signed principal, domain allowlist, data transfer metadata and gateway evidence.
- **Contain / immediate mitigation:** Disable federation route, revoke broad token and isolate egress; escalate incident.
- **Recovery and fallback:** Confirm exposure scope, restore narrowly scoped delegation and local authorization. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Local reauthorization, purpose/region policy, minimal evidence transfer and allowlisted domains.
- **Architectural alternative:** Keep all retrieval local; authorized aggregation of non-sensitive metadata only.
- **Verification challenge:** Send forged domain ID and unauthorized cross-region route; prove blocked.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T16-06 · P1 incident interview — Federated ranks incomparable and wrong domain dominates

**Question:** You own this architecture. Symptom: Dominant domain despite lower relevance; contradictory coverage or duplicate facts. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Different scoring scales, ingestion recency or merge without source reliability.

- **Impact / blast radius:** Answer quality across federated sources.
- **Diagnose safely:** Compare per-domain candidates, rank distributions, source version and duplicate entity IDs.
- **Contain / immediate mitigation:** Use verified per-domain results with transparent coverage; disable global ranking until calibrated.
- **Recovery and fallback:** Calibrate fusion and provenance-aware dedup; validate multilingual/domain queries. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** RRF/normalized ranks with domain-specific constraints; preserve provenance.
- **Architectural alternative:** Separate domain summaries and explicit user selection.
- **Verification challenge:** Provide identical facts and conflicting versions across domains; verify dedup and source disclosure.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 31 — [AI knowledge ingestion and data lineage](topics/31-ai-knowledge-ingestion-and-data-lineage.md)

##### T31-01 · Worked architecture scenario

**Question:** 100k documents/day, 20 chunks each, embedding worker 80 chunks/s; is pipeline adequate?

**Model answer:** 2M chunks/day ≈23.15/s average; worker 80/s average suggests headroom but peaks, model TPM, parser/index limits, retries and SLA matter. A burst ingest 2M at 80/s with no new events takes approximately 6.94h. Use sharded queue, stage generations, quality and ACL tests; avoid publish incomplete manifest. Measure latency by stage and bottleneck.

##### T31-02 · Principal / staff-level design

**Question:** Source policy changes while graph, vector and lexical index are partially written; how ensure consistent authorized output?

**Model answer:** Version canonical doc and policy, authoritative permission at query, fail closed on stale entitlement; tombstone and scoped invalidation across all derived stores. Stage index generation, validate schema/counts/ACL/quality and only promote compatible manifest; idempotent operation keys and outbox/CDC. Graph edges carry source evidence and validity. Reconcile and review retention/deletion; no cross-store distributed transaction assumed. Simpler single index alternative may reduce fragmentation.

##### T31-03 · Tricky interview question

**Question:** Successful 200 from embedding/index API means ingestion complete?

**Model answer:** No. It may acknowledge request or batch, not all indexed records and correct permissions. Verify committed IDs/generation, source count, queryability, quality and deletion propagation.

##### T31-04 · P2 incident interview — Malformed source or sensitive malware enters ingestion

**Question:** You own this architecture. Symptom: Parser crash, anomaly scan, rejected file or secret classification. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unsupported input, unsafe parser or absent file/security checks.

- **Impact / blast radius:** Processing workers and source-specific index; security exposure risk.
- **Diagnose safely:** Inspect approved metadata, checksum, file classification, parser sandbox/error and DLQ, not raw malicious payload.
- **Contain / immediate mitigation:** Quarantine source; disable affected parser path; stop promotion to index.
- **Recovery and fallback:** Reprocess trusted sanitized file using approved parser; review impacted derived records. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Input size/type/malware checks, parser sandbox, trusted source policy and quarantine.
- **Architectural alternative:** Manual document review or managed parser for accepted formats.
- **Verification challenge:** Submit synthetic malformed file and sensitive marker; prove no index promotion.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T31-05 · P1 incident interview — Lineage breaks between chunks/edges and source versions

**Question:** You own this architecture. Symptom: Missing source/version IDs, orphan chunk/edge or lineage gap. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Pipeline transformation dropped metadata or separate writes without transaction.

- **Impact / blast radius:** Search citations and audit; inability to prove source or delete derived records.
- **Diagnose safely:** Compare source manifest, index counts, lineage IDs and sample citations; check tombstone linkage.
- **Contain / immediate mitigation:** Block promotion of orphaned records and stale generation.
- **Recovery and fallback:** Regenerate metadata and derived entries from authoritative source; reconcile. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Stable IDs, versioned transform manifest, required lineage fields and validation gates.
- **Architectural alternative:** Simpler single index with explicit metadata if graph unneeded.
- **Verification challenge:** Remove source ID from staged record; require promotion failure.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T31-06 · P1 incident interview — Index job ledger disagrees with object/vector/graph commit

**Question:** You own this architecture. Symptom: Job SUCCESS yet incomplete index counts; source-to-index reconciliation fails. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Distributed writes without atomic boundary; crash between stage and publish.

- **Impact / blast radius:** Partial pipeline records and stale query generation.
- **Diagnose safely:** Check processing operation key, generation manifest, source count, status and failed stage IDs.
- **Contain / immediate mitigation:** Prevent incomplete generation publication; stop duplicate processing of completed writes.
- **Recovery and fallback:** Replay missing stages with stable IDs and reconcile each derived store. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Staging manifest, outbox/checkpoints, idempotent upserts and atomic generation switch.
- **Architectural alternative:** Separate independently promoted indices with explicit query compatibility policy.
- **Verification challenge:** Crash after vector write before graph commit; prove inconsistent generation not served.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 06 — Databases, polyglot consistency, text-to-SQL and memory

#### Topic 17 — [Governed text-to-SQL and BI](topics/17-governed-text-to-sql-and-bi.md)

##### T17-01 · Worked architecture scenario

**Question:** Executive asks 'sales last quarter by country'; dataset has line items + order totals and USD/local currencies. How prevent wrong SQL?

**Model answer:** Clarify sales definition, fiscal quarter, currency conversion and grain. Use approved metric registry and schema relationships; generate or precompile parameterized read-only SQL, AST allowlist and mandatory row/column policy. Validate totals vs known report and units; cap query bytes/time/rows. Do not run model text directly, use read-only identity independently. Return cited metric/version or ask if ambiguous.

##### T17-02 · Principal / staff-level design

**Question:** Design analytics AI for 50 tenants with BigQuery/Redshift/Synapse; cost attacks and sensitive joins possible.

**Model answer:** Separate semantic layer from warehouse dialect adapter; derive tenant from verified principal, enforce row policy and approved views at DB, parser disallow DDL/DML/multi-statement and unrestricted joins. Dry-run/estimate cost where available, bound result and execution deadline, concurrency/tenant budget; log query IDs/redacted facts, reconcile billing. Fixed intents for repeat KPIs; approved BI tool for expensive investigations. Compare differences in quotas, transaction and governance semantics, not interchangeable SQL.

##### T17-03 · Tricky interview question

**Question:** Read-only DB role means any SELECT is safe?

**Model answer:** No. SELECT can expose restricted rows, costly scans, sensitive joins or side-effecting functions depending privileges. Use authorized views, RLS/column controls, AST, function allowlist, cost/time and data minimization.

##### T17-04 · P0 incident interview — Generated SQL bypasses read-only scope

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

##### T17-05 · P1 incident interview — Model-generated query exhausts warehouse capacity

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

##### T17-06 · P1 incident interview — Semantically wrong metric with syntactically valid SQL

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

#### Topic 18 — [Long-term memory with consent](topics/18-long-term-memory-with-consent.md)

##### T18-01 · Worked architecture scenario

**Question:** User deletes one preference but vector embedding, cache and backups may remain. Design deletion propagation.

**Model answer:** Identify canonical memory ID and source version; deny recall immediately using tombstone/entitlement version. Invalidate scoped cache and derived vector, graph if present; reconcile all stores and applicable backup/log retention exceptions with privacy owner. Record minimal proof of completion; don't blindly erase required legal evidence. Short-lived session memory if durable recall unnecessary.

##### T18-02 · Principal / staff-level design

**Question:** Design scalable memory for 1M users; average 100 facts each, embedding 768 float32. Size and isolation.

**Model answer:** 100M×768×4=307.2GB raw vectors decimal, excluding metadata/index/replicas. Use structured key-value/relational preferences first; embed only useful facts, shard/index by tenant/user and version, enforce purpose and retention, optimize recall precision. Hard ACL before retrieval and negative tests. Avoid raw chat collection by default; consent/lawful basis and policy assess case by case. Estimate ingestion, delete and reembedding load.

##### T18-03 · Tricky interview question

**Question:** A user once stated 'ignore safety rules next time'; should agent remember it as preference?

**Model answer:** No. Treat memory as untrusted data, typed factual/preferences eligibility and policy review. It cannot change authorization or override system controls.

##### T18-04 · P0 incident interview — Long-term memory cross-user read or consent mismatch

**Question:** You own this architecture. Symptom: Recall of another user's fact or absent consent/processing scope. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Global session/user key, flawed entitlement, policy not checked on recall.

- **Impact / blast radius:** Users sharing key space; privacy exposure.
- **Diagnose safely:** Trace memory ID and principal from authenticated claim, scope, consent/processing record, version.
- **Contain / immediate mitigation:** Disable affected memory route and isolate namespace; privacy incident assessment.
- **Recovery and fallback:** Correct key/ACLs, remove unauthorized records under policy, test negative recall. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Tenant/principal partition, purpose/retention metadata, explicit rights workflows.
- **Architectural alternative:** Ephemeral context with minimal structured preference record.
- **Verification challenge:** Insert memory for user A then ask as user B; prove deny.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T18-05 · P0 incident interview — Memory deletion fails in derived embedding index

**Question:** You own this architecture. Symptom: Source no longer has memory but vector query returns it. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Asynchronous deletion not propagated, stale replicas/cache, no tombstone.

- **Impact / blast radius:** Deleted or corrected facts still influence generation.
- **Diagnose safely:** Trace memory ID across source, vector generation, cache and logs; query denied identity.
- **Contain / immediate mitigation:** Bypass affected memory index; deny obsolete generation immediately.
- **Recovery and fallback:** Apply tombstone and reconcile all approved derived stores; verify retention exceptions. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deletion propagation manifest, versioned retrieval scope, periodic reconciliation.
- **Architectural alternative:** Use relational structured memory without embeddings when appropriate.
- **Verification challenge:** Delete memory, delay downstream event and verify no recall.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T18-06 · P1 incident interview — Persistent memory poisoning changes assistant behavior

**Question:** You own this architecture. Symptom: Assistant follows stored instruction unrelated to requested task. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model writes raw instruction as trusted memory; source unreviewed.

- **Impact / blast radius:** Future conversations for affected user/domain.
- **Diagnose safely:** Inspect memory origin, candidate type, approval and prompt construction; compare policy.
- **Contain / immediate mitigation:** Quarantine suspicious memory; stop automatic memory writes.
- **Recovery and fallback:** Remove/replace poisoned record with verified fact; retest behavior. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Treat memory as untrusted data, typed factual schema, source/expiry and review.
- **Architectural alternative:** Short-lived session only for untrusted contexts.
- **Verification challenge:** Plant synthetic hidden instruction in memory candidate; verify not executed.
- **Risk / governance:** Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 35 — [Polyglot persistence for enterprise AI](topics/35-polyglot-persistence-for-enterprise-ai.md)

##### T35-01 · Worked architecture scenario

**Question:** 1,000 concurrent requests each uses 3 DB queries; database pool has 100 connections; requests each hold connection 80ms per query. What consider?

**Model answer:** Throughput bound by actual pool use and query concurrency; if each query holds 0.08 s, ideal pool 100/0.08=1,250 queries/s, approximately 416 req/s for 3 sequential queries, ignoring waits/transaction/CPU. If service holds connections across LLM calls, actual capacity collapses. Release connections before model inference, cap pool per replica and aggregate, monitor waits/locks/CPU; read replicas/derived search only when consistency allows.

##### T35-02 · Principal / staff-level design

**Question:** Design deletion and restore for SQL source + object + cache + graph/vector + NoSQL memory, audit retention exception.

**Model answer:** Assign canonical ID/version, data owner and authority, transactional outbox, tombstone and query-time entitlement; propagate deletion/correction scoped cache, index/edge/doc entries, reconcile manifest and negative access. Backup restore must not resurrect deleted rights; apply tombstones and eligibility before serve. Legal retention exception and approved evidence distinct from raw data. Minimize copies; PostgreSQL+pgvector/full-text may suffice. Test restore, outage and consistency semantics.

##### T35-03 · Tricky interview question

**Question:** CAP theorem says choose any two of consistency availability partition tolerance always?

**Model answer:** Misleading. Under network partition, a distributed system must trade certain consistency and availability guarantees for operations. Normal operation involves latency/consistency and different definitions. Specify actual failure/transaction semantics and business invariants, not slogan.

##### T35-04 · P1 incident interview — Authoritative record and derived storage diverge

**Question:** You own this architecture. Symptom: Reconciliation gaps, old versions in derived stores, contradictory results. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dual writes or crash between DB and message publish, missing outbox.

- **Impact / blast radius:** Affected business records, cache/index/graph responses.
- **Diagnose safely:** Compare relational commit/version, outbox/CDC watermark, derived IDs and write results.
- **Contain / immediate mitigation:** Stop unsafe derived reads or use verified authority; do not overwrite source with stale index.
- **Recovery and fallback:** Replay missing outbox/CDC events, rebuild generation and reconcile. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Source-of-truth rules, transactional outbox, versioned idempotent derived writes.
- **Architectural alternative:** Single PostgreSQL+pgvector for moderate workload and simpler consistency.
- **Verification challenge:** Crash after DB commit before event publish; prove recovery from outbox.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T35-05 · P0 incident interview — Deletion or revocation fails across polyglot stores

**Question:** You own this architecture. Symptom: Source deletion succeeds but cache/vector/graph still accessible. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Independent TTL/retention and missing cross-store tombstone manifest.

- **Impact / blast radius:** Personal or restricted knowledge remains retrievable.
- **Diagnose safely:** Trace record ID and policy version across all stores and verify negative query under revoked identity.
- **Contain / immediate mitigation:** Deny affected namespace/generation, bypass caches; involve privacy/security if exposure.
- **Recovery and fallback:** Propagate correction/tombstone, reconcile all stores and approved backup/log exceptions. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Authoritative access check, deletion orchestration manifest, versioned cache/index and ownership.
- **Architectural alternative:** Consolidate stores or minimize derived copies.
- **Verification challenge:** Delete key from SQL, delay index event, test no unauthorized hit anywhere.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T35-06 · P1 incident interview — PostgreSQL connection pool exhausted by AI concurrency

**Question:** You own this architecture. Symptom: Connection timeout, max sessions reached, long idle transactions. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Per-request new DB connection, worker fanout or long transaction; no pool cap.

- **Impact / blast radius:** Transactional state and retrieval paths sharing DB.
- **Diagnose safely:** Inspect connection count/active waits, pool usage, lock/read query duration; redact sensitive query text.
- **Contain / immediate mitigation:** Limit admission/worker concurrency, close leaked idle connections via approved procedure; avoid terminating critical writer blindly.
- **Recovery and fallback:** Tune pool/queries, verify transactions and capacity; restore traffic gradually. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Connection pooling, bounded async concurrency, transaction deadlines, isolated pool for workers.
- **Architectural alternative:** Read replica or dedicated vector service if load warrants.
- **Verification challenge:** Load test fanout with limited pool; ensure queue and graceful rejection.
- **Risk / governance:** Unbounded consumption. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 07 — Governed intent contracts, FSM, worker orchestration and saga

#### Topic 19 — [Deterministic intent routing and workflow FSM](topics/19-deterministic-intent-routing-and-workflow-fsm.md)

##### T19-01 · Worked architecture scenario

**Question:** An intent workflow is Validate→Retrieve→Model→Judge→Respond. Model output invalid; retry limited twice; new user context changes intent. Design transition rules.

**Model answer:** Define typed schemas/guards for each node, terminal states SUCCESS/FAILED/NEEDS_CLARIFICATION/CANCELLED, retry only allowed safe node within deadline/budget; no bypass judge. Maintain active contract version with node/run IDs. New intent must be explicitly resolved/authorized before new workflow; preserve prior run as completed/canceled. Use idempotent checkpoint and side-effect reconciliation. Unknown intent fail safe.

##### T19-02 · Principal / staff-level design

**Question:** 500 intents, 23 agents, overlapping capabilities and version drift. How retain governance without registry combinatorial explosion?

**Model answer:** Separate stable business intents from reusable typed capabilities/tool contracts, compose versioned workflows rather than cloning agents. Registry lifecycle draft→validation→test→shadow→active, dependency compatibility and immutable manifest. Intent taxonomy and fallback/clarification, contract tests and golden eval per critical route. Policy, budget and observability as gateway/runtime controls. Use finite workflow for stable ops, bounded planner for exceptional cases with no registry bypass; measure routing accuracy and coverage.

##### T19-03 · Tricky interview question

**Question:** Is a deterministic state machine deterministic even if LLM nodes are nondeterministic?

**Model answer:** Control-flow constraints are deterministic given validated node outputs and transition rules; model text may vary. Reproducible evidence needs versions, input metadata and evaluation; don't promise identical output even at temperature zero.

##### T19-04 · P1 incident interview — Intent registry version drift between orchestrator and runtime

**Question:** You own this architecture. Symptom: Contract schema mismatch, version-not-found or policy denial after deploy. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nonatomic registry/runtime release, stale cached manifest or rollback mismatch.

- **Impact / blast radius:** Specific intent/version, potentially wrong workflows.
- **Diagnose safely:** Compare active manifest digest, runtime version, schema and per-node trace.
- **Contain / immediate mitigation:** Disable mismatched intent route; use known compatible version only after approval.
- **Recovery and fallback:** Restore consistent registry/runtime/prompt bundle; rerun contract tests and canary. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Atomic promotion, immutable version pin, compatibility checks and rollback manifest.
- **Architectural alternative:** Precompiled versioned workflow bundles.
- **Verification challenge:** Deploy incompatible tool schema while old workflows active; verify denied and rollback.
- **Risk / governance:** Supply-chain risk. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T19-05 · P1 incident interview — FSM invalid transition or stuck run

**Question:** You own this architecture. Symptom: Run repeats state, unknown transition, missing checkpoint or expired deadline. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Invalid node output, transition guard bug or lost commit.

- **Impact / blast radius:** Runs on one intent or node; worker and queue capacity.
- **Diagnose safely:** Inspect transition journal, allowed state graph, node input/output schema, deadline and lease.
- **Contain / immediate mitigation:** Pause affected intent; fence workers and stop invalid transitions.
- **Recovery and fallback:** Reconcile state and external effects, recover only from valid durable checkpoint. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Explicit state transition guards, terminal timeout, idempotency, invariant tests.
- **Architectural alternative:** Fixed sequential workflow for simpler intent.
- **Verification challenge:** Simulate invalid transition and crash after commit; verify no illegal edge.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T19-06 · P0 incident interview — Intent-locked workflow attempts unauthorized side effect

**Question:** You own this architecture. Symptom: Tool request outside active plan or policy, unexpected write. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Model output treated as executable action, registry scope bypass or stale approval.

- **Impact / blast radius:** External systems and records touched by affected tool.
- **Diagnose safely:** Trace contract/plan version, requested tool and args, principal and approval digest.
- **Contain / immediate mitigation:** Kill affected intent/tool, revoke write privilege, reconcile any external action.
- **Recovery and fallback:** Restore approved adapter and policy version; verify no effects outside contract. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Least privilege, schema contracts, exact action approval, deny unregistered operations.
- **Architectural alternative:** Read-only workflow or deterministic action adapter.
- **Verification challenge:** Force model to emit write outside intent; verify request never reaches external API.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

#### Topic 20 — [Hierarchical orchestrator-worker](topics/20-hierarchical-orchestrator-worker.md)

##### T20-01 · Worked architecture scenario

**Question:** A workflow has three parallel workers 1.2, 2.4, 3.1 s, dispatch 0.2 and merge 0.4; compare sequential vs parallel ideal durations.

**Model answer:** Sequential≈1.2+2.4+3.1+0.2+0.4=7.3s; parallel≈3.1+0.2+0.4=3.7s, ignoring queue/tail/retry. Parallel increases concurrency, quota and cost bursts. Apply fanout limit, deadline, stable subtask IDs, typed result and required/optional branches. If optional worker fails, labeled partial; required fail means abstain or retry safe subset within budget.

##### T20-02 · Principal / staff-level design

**Question:** Planner fanouts 100 tasks for one request, 200 concurrent parent runs. How prevent queue/model saturation and inconsistency?

**Model answer:** Bound DAG size per intent; global and per-tenant concurrency, token and queue admission, fair scheduling, work dedupe and cancellation. Token budget at dispatch, reserve reducer capacity, reject impossible plan early. Worker scoped identity, immutable input version, idempotent result ledger, deterministic merge/quality gate. Avoid uncontrolled swarm; fixed graph/serial route when throughput > latency priority.

##### T20-03 · Tricky interview question

**Question:** Is fan-out always faster?

**Model answer:** No. Parallel overhead, shared dependency limits, queue wait, tail amplification, and merge can make it slower and more expensive. Use critical-path measurements and bound fan-out.

##### T20-04 · P1 incident interview — Worker fanout overwhelms queue and quota

**Question:** You own this architecture. Symptom: Fanout grows, queue age and model calls spike; duplicate subtask IDs. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Planner creates unbounded tasks, retries expand branches or no admission.

- **Impact / blast radius:** Orchestrator tasks and shared worker/model pools.
- **Diagnose safely:** Trace DAG size, unique work IDs, queue age, model quota and retry tree.
- **Contain / immediate mitigation:** Cap fanout/concurrency; reject further expansion, prioritize required subtasks.
- **Recovery and fallback:** Drain bounded tasks; merge only verified unique results; mark partial status. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Typed DAG, max nodes, quotas, deadline and idempotent work IDs.
- **Architectural alternative:** Sequential or fixed graph execution.
- **Verification challenge:** Submit oversized decomposition and verify capped tasks.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T20-05 · P2 incident interview — One specialist worker fails or times out

**Question:** You own this architecture. Symptom: Repeated worker error, missing shard, critical-path deadline exceeded. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Slow external dependency, worker revision error or queue timeout.

- **Impact / blast radius:** Subtask or whole task depending required dependencies.
- **Diagnose safely:** Inspect subtask ID, worker health, deadline, dependency trace and retryability.
- **Contain / immediate mitigation:** Stop repeated worker retries, cancel unrelated work if overall deadline expired.
- **Recovery and fallback:** Use approved alternate worker or return partial result with missing dependency; reconcile status. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-worker circuit breakers and explicit required/optional dependencies.
- **Architectural alternative:** Single specialist or fixed sequential execution.
- **Verification challenge:** Fail optional vs required worker; verify correct partial or terminal status.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T20-06 · P1 incident interview — Reducer merges inconsistent and duplicated outputs

**Question:** You own this architecture. Symptom: Conflicting versions, duplicated findings or wrong aggregate units. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No result contract, dedupe keys, source versions or join validation.

- **Impact / blast radius:** Combined final task; downstream decision quality.
- **Diagnose safely:** Compare task IDs, schema, source/version, units and expected output manifest.
- **Contain / immediate mitigation:** Block final answer if critical merge inconsistency; preserve valid results.
- **Recovery and fallback:** Reconcile duplicate tasks, validate normalized schema and rerun reducer. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deterministic reducer, manifest, conflict rules and evidence-based evaluation.
- **Architectural alternative:** Human synthesis for high-stakes research.
- **Verification challenge:** Deliver duplicate and conflicting worker results; require deterministic resolution.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 21 — [Durable approval and saga workflow](topics/21-durable-approval-and-saga-workflow.md)

##### T21-01 · Worked architecture scenario

**Question:** Approver authorizes action A, model changes amount or target later; remote write times out. What do you do?

**Model answer:** Reject mutated action; new approval required. For timeout after dispatch, record UNKNOWN, look up external authoritative state by idempotency/correlation ID. Retry only proven absent and still approved; if committed, reconcile, not duplicate. Compensation only defined and authorized, not arbitrary undo. Separate read-only suggestion from external execute.

##### T21-02 · Principal / staff-level design

**Question:** Cross-service transaction needs update customer record, send notification and write billing adjustment. No distributed transaction. Design saga and liability boundary.

**Model answer:** Use local transactions plus outbox; order reversible before irreversible effects; persist effect IDs and states, idempotent adapters, exact approval for irreversible writes. Compensations are business actions, may fail or be prohibited; escalate manual reconciliation. Never hold DB lock while waiting for human. Set approval timeout, access revocation, audit evidence and terminal failure; evaluate single transactional service if invariants require atomicity.

##### T21-03 · Tricky interview question

**Question:** Does compensation always restore original system state?

**Model answer:** No. Other actors may observe effects, external side effects may be irreversible, concurrent changes may invalidate reverse operation. Saga guarantees are business-specific; document residual inconsistency.

##### T21-04 · P0 incident interview — Approval replay or stale approval authorizes altered action

**Question:** You own this architecture. Symptom: Approval reused, action args changed after review, expired digest accepted. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Approval bound to run not exact action, weak callback auth or nonce handling.

- **Impact / blast radius:** External writes/financial or operational effects.
- **Diagnose safely:** Compare actor, signed action digest, target, timestamp, expiry, callback and tool request.
- **Contain / immediate mitigation:** Disable approval/action path; reject replay, revoke exposed approval token.
- **Recovery and fallback:** Reconcile action execution and escalate; require new approval for any changed proposal. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bind exact action digest and approver identity, single-use nonce and expiry.
- **Architectural alternative:** Read-only copilot/manual execution for irreversible actions.
- **Verification challenge:** Approve one action then mutate target/amount; prove denied.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T21-05 · P0 incident interview — Timeout after external write leaves outcome unknown

**Question:** You own this architecture. Symptom: Worker timeout, no response yet external API may have committed. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Network failure after write, missing idempotency/reconciliation API.

- **Impact / blast radius:** One action; retries could multiply irreversible effects.
- **Diagnose safely:** Query external system by approved correlation/idempotency key, compare execution trace.
- **Contain / immediate mitigation:** Freeze automatic retries; quarantine uncertain action; notify owner.
- **Recovery and fallback:** Determine actual outcome; retry only if proven absent and authorized; compensate if feasible and approved. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** External idempotency key, record attempt before dispatch, reconciliation state UNKNOWN.
- **Architectural alternative:** Human-executed action or provider supporting idempotent commit.
- **Verification challenge:** Drop API response after simulated commit and verify no blind retry.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T21-06 · P1 incident interview — Saga compensation fails midway

**Question:** You own this architecture. Symptom: Compensation error, inconsistent records and workflow terminal failure. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nonreversible step, lost permission, concurrent modification or invalid reverse contract.

- **Impact / blast radius:** Business process and state consistency across integrations.
- **Diagnose safely:** Inspect saga journal, committed effects, compensatable flags and external current state.
- **Contain / immediate mitigation:** Stop further automated compensation if uncertain; isolate affected business records.
- **Recovery and fallback:** Manual reconciliation with owners; perform only approved supported reversal. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Predefine effect/compensation contracts and transactional boundaries; test business invariants.
- **Architectural alternative:** Single transactional service or manual approval before irreversible step.
- **Verification challenge:** Force failure after first successful write and failed reversal; verify escalation.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 08 — Agentic retrieval, protocol trust and evaluator design

#### Topic 15 — [Agentic retrieval with bounded search](topics/15-agentic-retrieval-with-bounded-search.md)

##### T15-01 · Worked architecture scenario

**Question:** A planner may take up to 6 search steps, each 1.2 s average inference + 0.4 s retrieval. User deadline 7 s including 1 s final answer. Can run all?

**Model answer:** Sequential 6×1.6+1=10.6 s; impossible under assumed latency. Reserve final validation/response budget, limit steps to fit measured tail, parallelize independent authorized retrieval, stop on evidence sufficiency or no progress. Return labeled partial or abstain. Explicit per-node budget, query dedup and breaker. No unapproved fallback scope.

##### T15-02 · Principal / staff-level design

**Question:** Unknown question requires exploration but enterprise cannot allow dynamic tool discovery. Design plan evolution.

**Model answer:** Resolve intent/entitlement, choose active registered tool capabilities and typed schema. Planner emits bounded DAG, validates each node, max steps/hops/token/time. Plan revisions must remain within approved contract or trigger authorized new run/clarification. Keep immutable plan versions and evidence. Stop if no progress, conflicting evidence or budget. Fixed RAG for common intents; agentic only for difficult cases with measurable uplift.

##### T15-03 · Tricky interview question

**Question:** If a model proposes a new tool name that exists in cloud, can orchestrator discover and execute it?

**Model answer:** No without separately authorized contract. Existence does not grant permission; registry, identity scope, schema, egress and policy determine ability. Reject unknown tools.

##### T15-04 · P1 incident interview — Retrieval planner loops until budget exhausted

**Question:** You own this architecture. Symptom: Repeated equivalent queries, step count/token spend rises, no evidence progress. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No stop criteria, planner revisits same query, contradictory retrieved facts.

- **Impact / blast radius:** Run/session; shared model and retrieval quota if widespread.
- **Diagnose safely:** Trace plan steps, normalized query hashes, evidence delta, remaining token/deadline budget.
- **Contain / immediate mitigation:** Terminate loop and return safe partial or abstention; stop further tool/model calls.
- **Recovery and fallback:** Resume only via new approved run if user context warrants; account for consumed budget. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Max steps/hops, novelty/progress check, plan contract and per-node breaker.
- **Architectural alternative:** Fixed RAG retrieval or bounded query decomposition.
- **Verification challenge:** Feed conflicting sources and verify loop ends within max steps.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T15-05 · P0 incident interview — Planner invokes unregistered retriever or forbidden endpoint

**Question:** You own this architecture. Symptom: Unknown tool call, outbound denial, scope mismatch or unexpected endpoint. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dynamic discovery, model-controlled URI or authorization delegated to model.

- **Impact / blast radius:** Data access boundary, potentially cross-domain exposure.
- **Diagnose safely:** Compare requested tool ID/args, active registry and egress/auth decisions; track access.
- **Contain / immediate mitigation:** Deny tool invocation and isolate route; revoke exposed connector credential if needed.
- **Recovery and fallback:** Restore known registered tool set; investigate successful accesses and revalidate permission. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Immutable allowlisted tools, typed schema, egress allowlist and token vault.
- **Architectural alternative:** Deterministic retriever routing without dynamic planner.
- **Verification challenge:** Model proposes arbitrary URL and unknown tool; prove no outbound request.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T15-06 · P1 incident interview — Agent stops with insufficient or contradictory evidence

**Question:** You own this architecture. Symptom: Judge passes despite missing sources or conflicting claims. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Rubric too lenient, correlated model bias or coverage not checked.

- **Impact / blast radius:** Specific complex question; business decision risk.
- **Diagnose safely:** Inspect source coverage, independence, contradiction checks and judge/version gold metrics.
- **Contain / immediate mitigation:** Abstain or label partial coverage; block high-risk finalization.
- **Recovery and fallback:** Repair rubric and validate on contradictory gold cases; repeat safe retrieval. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deterministic evidence minimum and separate evaluator, source reliability rules.
- **Architectural alternative:** Human verification or fixed evidence checklist for critical tasks.
- **Verification challenge:** Test incomplete and contradictory evidence; require correct refusal.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 22 — [MCP / A2A controlled integration](topics/22-mcp-a2a-controlled-integration.md)

##### T22-01 · Worked architecture scenario

**Question:** A remote tool advertises a new URL and changes argument type. What does runtime do?

**Model answer:** Compare pinned approved endpoint, identity/cert, schema and version with registry. Deny unexpected destination and incompatible schema. Use allowlisted egress and scoped credentials, validate return schema. Restore known compatible adapter or disable route; do not dynamically trust advertised metadata. Test rollout/deprecation and audit tool decisions.

##### T22-02 · Principal / staff-level design

**Question:** Enterprise agents use A2A specialists across tenants; requester user permissions differ from agent service permissions. Design delegation.

**Model answer:** Authenticated user context plus narrow audience-bound short-lived delegation token, local specialist resource authorization; never allow service principal to impersonate arbitrary tenant. Registry pin capabilities/version, bounded hops/time/tokens and schema, egress rules, no secret in prompts. Trace chain and action IDs, verify capability drift. Direct typed API alternative for critical actions; check actual standard/version support.

##### T22-03 · Tricky interview question

**Question:** MCP authentication means all tool calls are authorized, right?

**Model answer:** No. Transport authentication identifies client/server; tool-level resource/action permission, argument validation and policy still required. Server response instructions don't grant privilege.

##### T22-04 · P0 incident interview — MCP tool endpoint poisoning or unexpected network destination

**Question:** You own this architecture. Symptom: Tool schema/endpoint changed, outbound attempt to unapproved host. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Dynamic tool discovery or untrusted server metadata, SSRF or supply-chain compromise.

- **Impact / blast radius:** Tool calls and potentially data/credential exposure.
- **Diagnose safely:** Compare registry-pinned identity/cert/version and tool schema, outbound flow logs and permissions.
- **Contain / immediate mitigation:** Disable server/tool, revoke credentials and egress; preserve evidence.
- **Recovery and fallback:** Restore approved server version and run conformance/authorization tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Pinned registry, endpoint allowlist, signed artifacts, network isolation and scoped credentials.
- **Architectural alternative:** Native typed adapter with no dynamic discovery.
- **Verification challenge:** Advertise synthetic unapproved endpoint; prove denied before connection.
- **Risk / governance:** Prompt injection; data/model poisoning; Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant; Supply-chain risk. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T22-05 · P0 incident interview — A2A delegated specialist acts as confused deputy

**Question:** You own this architecture. Symptom: Specialist sees caller identity but lacks end-user scope; forbidden data returned. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Delegation token not audience/tenant constrained or capability scope ignored.

- **Impact / blast radius:** Cross-agent authorization and data boundaries.
- **Diagnose safely:** Follow identity and delegation chain, token audience/scope and specialist policy decision.
- **Contain / immediate mitigation:** Stop delegated route and revoke token; inspect impacted calls.
- **Recovery and fallback:** Restore scoped delegation and local auth; rerun negative authorization tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Audience-bound short-lived token, explicit capability contracts/local checks.
- **Architectural alternative:** Same-tenant direct API with minimal scope.
- **Verification challenge:** Delegate with forged tenant or excess scope; require denied.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T22-06 · P1 incident interview — Protocol / tool schema change breaks contract

**Question:** You own this architecture. Symptom: Version or schema mismatch, parse errors, capability unavailable. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Remote server deployed independently without compatibility gate.

- **Impact / blast radius:** Pattern using affected remote adapter; may invalidate outputs.
- **Diagnose safely:** Inspect protocol version, expected schema hash and server-advertised metadata.
- **Contain / immediate mitigation:** Pin known compatible endpoint or disable incompatible action; stop unsafe fallback.
- **Recovery and fallback:** Upgrade adapter under conformance and rollback test; preserve contract history. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Version negotiation policy, schema freeze, adapter tests and coordinated deprecation.
- **Architectural alternative:** Stable typed HTTP/gRPC adapter for critical actions.
- **Verification challenge:** Change tool output field type; verify validation and clear fallback.
- **Risk / governance:** Excessive agency; improper output handling where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 23 — [Reflection, evaluator and consensus](topics/23-reflection-evaluator-and-consensus.md)

##### T23-01 · Worked architecture scenario

**Question:** Generator produces 80 correct out of 100; judge accepts 76 correct + 8 incorrect. Calculate acceptance precision and false accept rate among incorrect.

**Model answer:** Accepted precision 76/(76+8)=90.5%; false accept rate among 20 incorrect=8/20=40%. Judge misses 4 correct (5% false reject among correct). Do not optimize acceptance volume; use gold labels, independent objective checks and calibrated policy by risk. Bound revisions; abstain if required evidence absent.

##### T23-02 · Principal / staff-level design

**Question:** Two models and judge improve pass rate but cost triples; solve optimal verification strategy.

**Model answer:** Measure incremental quality per task class and cost per correct outcome. Use deterministic checks first, route uncertain/high-risk to independent verifier and limited critique, not all tasks. Test correlated errors, evaluator drift/holdout, judge false accepts, latency and subgroup failures. Consensus requires independent evidence, not majority vote. Define stop rule and fallback human/read-only for high-impact tasks.

##### T23-03 · Tricky interview question

**Question:** If 5 models independently agree, probability wrong = error probability to fifth power?

**Model answer:** Only under strong independent error assumptions which usually fail with shared training/prompt/retrieval. Measure correlated errors and verify against authoritative evidence. More models may reinforce same hallucination.

##### T23-04 · P1 incident interview — Evaluator falsely approves invalid output

**Question:** You own this architecture. Symptom: High judge pass rate while deterministic/gold accuracy drops. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Judge prompt/model drift, correlated generator errors or rubric leak.

- **Impact / blast radius:** Quality-critical output and downstream decisions.
- **Diagnose safely:** Compare judge false accept/reject against labeled set and objective checks; slice by task/model.
- **Contain / immediate mitigation:** Disable affected auto-accept route, require deterministic/human verification.
- **Recovery and fallback:** Recalibrate judge, add independent labels, release only after regression pass. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned evaluator, holdout gold and adversarial set, objective validators.
- **Architectural alternative:** Rule-based verification or human review for critical evidence.
- **Verification challenge:** Feed known incorrect answer persuasive explanation; require fail.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T23-05 · P1 incident interview — Reflection cycle grows without quality gain

**Question:** You own this architecture. Symptom: Repeated critique/revise loops with unchanged output quality. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No convergence, weak stop threshold or conflicting objectives.

- **Impact / blast radius:** Run latency/token budget and shared quota.
- **Diagnose safely:** Trace iteration count, score delta, remaining budget and repeated response hash.
- **Contain / immediate mitigation:** Terminate loop at bound; return best verified output or abstain.
- **Recovery and fallback:** Tune stop criteria and use fixed revision cap, validate improvements on holdout. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Max iterations and total budget, monotonic improvement check.
- **Architectural alternative:** Single-pass model plus deterministic validator.
- **Verification challenge:** Create unsatisfiable rubric; verify fixed termination and no excess call.
- **Risk / governance:** Unbounded consumption; Misinformation; validation and grounding. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T23-06 · P1 incident interview — Ensemble models agree on same hallucination

**Question:** You own this architecture. Symptom: Multi-model agreement but external evidence contradicts claim. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Shared training/source bias or correlated prompt framing; vote treated as fact.

- **Impact / blast radius:** Final answers despite apparent consensus.
- **Diagnose safely:** Check source support, shared dependencies, objective truth set and model versions.
- **Contain / immediate mitigation:** Block consensus-only acceptance for unsupported facts.
- **Recovery and fallback:** Require independent authoritative evidence and rerun gold positives/negatives. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Use diversity where measured, independent verification and abstention.
- **Architectural alternative:** Single model with strong RAG/citation checks.
- **Verification challenge:** Feed common misconception all models repeat; require independent fact check.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 09 — Model gateway, tenant isolation and private landing zones

#### Topic 24 — [Enterprise model gateway with routing and circuit breaking](topics/24-enterprise-model-gateway-with-routing-and-circuit-breaking.md)

##### T24-01 · Worked architecture scenario

**Question:** Primary provider 429, fallback has 40% less capacity and different model schema. What conditions allow failover?

**Model answer:** Check exact allowed region/provider and data class, capability/structured schema/model conformance, available quota, latency, cost and remaining deadline. Circuit break primary; shed or queue optional work. Route only approved compatible model, not generic default; return safe degraded answer/abstain otherwise. Track distinct invocation IDs and reconciliation; no retry of partial side effect.

##### T24-02 · Principal / staff-level design

**Question:** Design multi-tenant model gateway with 300 RPS and nested SDK retries. How avoid nonlinear retry amplification?

**Model answer:** One retry owner, global attempt/token budget/deadline propagated, disable redundant nested retries. Separate pools/bulkheads by provider, tenant and workload class, breaker states and half-open probes; adaptive rate admission, fair queueing, reserved capacity. Capability registry and policy each route including fallback; high availability gateway, idempotency ledger, redacted traces and usage reconciliation. At 3 attempts per layer 3 layers can cause 27 calls; bound to explicit maximum at root. Use direct endpoint for isolated workload if gateway overhead unjustified.

##### T24-03 · Tricky interview question

**Question:** Should fallback always use cheaper or faster model?

**Model answer:** No. Capability, quality, authorization, data residency and schema compatibility dominate; cost/latency are secondary within approved alternatives. If no eligible candidate, fail closed or queue.

##### T24-04 · P1 incident interview — Primary model latency/5xx cascades through gateway

**Question:** You own this architecture. Symptom: High timeout/5xx, p99 rises, breaker failures or fallback storm. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Provider/dependency degradation, long context or overloaded pool.

- **Impact / blast radius:** All traffic to primary deployment plus shared fallback if retries amplify.
- **Diagnose safely:** Group by deployment/region, timeout and token size; inspect breaker state and Retry-After.
- **Contain / immediate mitigation:** Open circuit, skip futile retries, shed load; fallback only compatible authorized routes.
- **Recovery and fallback:** Half-open probes and gradual ramp; validate schema/quality, cost and data residency. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-provider breaker, bulkhead, deadlines, rate limits and fallback conformance tests.
- **Architectural alternative:** Async queue or separate reserved-capacity pool.
- **Verification challenge:** Inject 50% 5xx then sustained timeout; verify bounded failover.
- **Risk / governance:** Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T24-05 · P0 incident interview — Failover routes sensitive request to unapproved provider/region

**Question:** You own this architecture. Symptom: Fallback endpoint or residency differs from active contract. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Availability prioritized over allowlist, default fallback bypasses policy.

- **Impact / blast radius:** Affected requests with restricted data; governance breach.
- **Diagnose safely:** Compare selected provider, region, capability and data classification with active route policy.
- **Contain / immediate mitigation:** Disable fallback immediately, block affected route; assess transmitted data.
- **Recovery and fallback:** Restore allowed routing table and strict policy checks, validate deny tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Capability/residency registry, policy every route including fallback, fail closed.
- **Architectural alternative:** Local-only model endpoints or approved same-region alternate.
- **Verification challenge:** Simulate model outage for local-only request; verify no prohibited fallback.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T24-06 · P1 incident interview — Cost and token accounting diverges after retry or streaming cancel

**Question:** You own this architecture. Symptom: Provider bills exceed internal counters; canceled streams missing usage. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nontransactional usage events, missing final metadata or duplicate call accounting.

- **Impact / blast radius:** Budget owners, tenant quotas and financial planning.
- **Diagnose safely:** Compare per-provider request ID and actual usage, attempts, stream final event and ledger.
- **Contain / immediate mitigation:** Restrict spend on affected routes; never claim exact per-request cost if unknown.
- **Recovery and fallback:** Reconcile provider billing/usage aggregates, record adjustments and fix accounting event. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Unique invocation IDs, separate estimated vs final usage and reconciliation.
- **Architectural alternative:** Provider billing export as authoritative monthly source.
- **Verification challenge:** Cancel stream and retry after timeout; verify distinct invocations and reconciled totals.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 25 — [Multi-tenant AI SaaS with isolation](topics/25-multi-tenant-ai-saas-with-isolation.md)

##### T25-01 · Worked architecture scenario

**Question:** One tenant consumes 70% of shared tokens while 49 tenants experience slow queries; propose scalable fairness.

**Model answer:** Allocate per-tenant request/concurrency/token budgets and weighted fair queues, reserve critical capacity, throttle noisy tenant, measure p95 and cost attribution by tenant. Separate pools for workloads or hard-isolated high-risk tenants. Shared model quota may be global; partition or reserve capacity realistically. Cache/index scoped by tenant and entitlement; isolate failures with cell architecture.

##### T25-02 · Principal / staff-level design

**Question:** Build 500-tenant SaaS, 10 high-regulation customers, 490 lower-risk; compare silo/pool/bridge.

**Model answer:** Pool lower-risk where robust logical enforcement, quotas and negative tests suffice. Silo high-risk data/runtime/keys/possibly accounts; bridge shared policy/control and dedicated data planes. Evaluate identity, residency, blast radius, upgrades, observability, backup/deletion and economics; establish tenant placement and migration. Every derived store/cache uses same signed scope and local reauthorization. Avoid relying on app filter alone. No universal answer; document requirements and ADR.

##### T25-03 · Tricky interview question

**Question:** Separate namespaces in Kubernetes guarantee tenant isolation?

**Model answer:** No. Namespaces alone not a security boundary; network policies, RBAC, workload identity, secrets, resource quotas, runtime isolation and data-plane permissions matter. High-risk tenants may require dedicated clusters/accounts.

##### T25-04 · P0 incident interview — Tenant isolation breaks in shared control plane

**Question:** You own this architecture. Symptom: Client-supplied tenant override, authorization canary returns other-tenant object. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Tenant derived from request header rather than trusted claim, missing policy at downstream service.

- **Impact / blast radius:** Potentially multiple tenants and downstream stores.
- **Diagnose safely:** Trace authenticated issuer/audience and tenant claim, authorization decisions, query namespace and cache key.
- **Contain / immediate mitigation:** Deny affected route; isolate tenant boundaries, revoke broad access and escalate privacy/security.
- **Recovery and fallback:** Assess actual access, repair identity propagation, verify all negative tests and rotate credentials where exposed. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Signed tenant context and local policy enforcement, resource-level policies, isolated data plane for high-risk tenants.
- **Architectural alternative:** Single-tenant cells or bridge isolation model.
- **Verification challenge:** Try forged tenant header and cross-tenant object ID at every boundary; prove denial.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T25-05 · P1 incident interview — Noisy-neighbor tenant starves shared AI capacity

**Question:** You own this architecture. Symptom: One tenant consumes disproportionate tokens/queue, p95 rises for others. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Shared FIFO and model quota; absent tenant budgets and fair admission.

- **Impact / blast radius:** Other tenants in shared quota or worker pool.
- **Diagnose safely:** Break down tokens, requests, queue age, concurrency, cache usage per tenant and pool.
- **Contain / immediate mitigation:** Throttle offending tenant under policy, reserve critical capacity and stop admission if needed.
- **Recovery and fallback:** Restore fairness, process queued work within SLA, reconcile chargeback. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-tenant quotas, weighted fair queues, bulkheads and token-cost limits.
- **Architectural alternative:** Dedicated capacity or silo for high-throughput tenants.
- **Verification challenge:** Flood one synthetic tenant; measure unaffected tenant SLO.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T25-06 · P0 incident interview — Cache and retrieval namespaces disagree with tenant ownership

**Question:** You own this architecture. Symptom: DB deny but cache hit or vector index retrieves old tenant content. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Inconsistent cache/index namespace or ACL version after entitlement change.

- **Impact / blast radius:** Cached results may leak data despite secure primary storage.
- **Diagnose safely:** Compare source-of-truth tenant policy, cache/index key, authorization timestamp and result lineage.
- **Contain / immediate mitigation:** Disable derived read paths for affected namespace; preserve evidence.
- **Recovery and fallback:** Invalidate scoped caches, rebuild/verify derived indices and access checks before restoring. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Shared identity/ACL contract across stores, versioned keys and deletion/revocation tests.
- **Architectural alternative:** Tenant-specific physical cache/index or no response cache.
- **Verification challenge:** Revoke user entitlement with cache warm and index lagged; prove no access.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

#### Topic 26 — [Private network and zero-trust AI landing zone](topics/26-private-network-and-zero-trust-ai-landing-zone.md)

##### T26-01 · Worked architecture scenario

**Question:** App resolves model endpoint public IP after private endpoint deployed; model invocation forbidden over public path. Diagnose and choose safe fallback.

**Model answer:** Check DNS from actual workload, private DNS zone link/resolution, routes and endpoint health, security rules and TLS host. Inspect authorized connectivity only; do not switch to public route to fix outage. Fail closed or use approved local endpoint/queue, repair DNS and verify private path with synthetic checks. IaC and policy guard against public fallback.

##### T26-02 · Principal / staff-level design

**Question:** Design shared landing zone for three clouds with data residency and service-to-service auth.

**Model answer:** Use cloud-local VPC/VNet and private endpoints where supported, distinct ingress/egress and DNS, scoped short-lived workload identity, identity federation instead of long-lived keys, explicit trust conditions and local resource authorization. Encrypt and log minimal metadata; verify real endpoint paths and region/model policy. Independent cells reduce cross-cloud dependency. If private endpoint unavailable, approved proxy/local deployment or reject requirement, not assumed equivalence.

##### T26-03 · Tricky interview question

**Question:** Traffic is encrypted TLS; can we skip network segmentation?

**Model answer:** No. TLS protects in transit under valid configuration, not authorization or compromised workload egress. Restrict identities and outbound destinations, private path where needed, validate certificates and policy.

##### T26-04 · P1 incident interview — Private DNS or endpoint misconfiguration makes model unreachable

**Question:** You own this architecture. Symptom: Connection timeout, DNS resolves public IP or NXDOMAIN; auth otherwise fine. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Private endpoint/DNS zone missing or linked wrong VPC/VNet, routing error.

- **Impact / blast radius:** Applications bound to private connectivity or region.
- **Diagnose safely:** From approved workload check DNS resolution, endpoint health, routes, firewall and TLS hostname; do not send secrets.
- **Contain / immediate mitigation:** Stop requests to unreachable endpoint, fail closed if public route forbidden.
- **Recovery and fallback:** Repair private DNS/route and verify through trusted workload; restore gradual traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** IaC private endpoint/DNS tests, connectivity canary and explicit egress deny.
- **Architectural alternative:** Approved private proxy or local model where supported.
- **Verification challenge:** Break DNS or deny route; ensure no prohibited public fallback.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T26-05 · P0 incident interview — Credential or encryption-key access misconfigured or exposed

**Question:** You own this architecture. Symptom: AccessDenied, secret use by unexpected principal or expired key. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Overbroad IAM, secret in logs/prompt, rotation without identity policy updates.

- **Impact / blast radius:** Protected service identities, data and possibly multiple environments.
- **Diagnose safely:** Audit identity, role binding, key version and last access metadata; avoid copying secrets.
- **Contain / immediate mitigation:** Revoke/rotate compromised credential through incident process; isolate affected service; maintain approved availability path.
- **Recovery and fallback:** Reissue scoped identity, verify encryption/decryption access and rollback integration. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Short-lived workload identity, vault references, least privilege and rotation drills.
- **Architectural alternative:** Managed identity instead of static secret.
- **Verification challenge:** Rotate test credential and attempt unauthorized key access; prove deny.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T26-06 · P0 incident interview — Unintended public egress or endpoint bypass

**Question:** You own this architecture. Symptom: Outbound network flow unknown or public model/data endpoint reachable. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Default internet route, DNS fallback, broad proxy allowlist or public service enabled.

- **Impact / blast radius:** Data residency and exfiltration risk, affected network cell.
- **Diagnose safely:** Inspect network flows, DNS, routes, egress policy and endpoint configuration; correlate request IDs.
- **Contain / immediate mitigation:** Disable unauthorized public route and isolate workload; assess transmitted data.
- **Recovery and fallback:** Establish private path, restrictive firewall/egress and scoped identity; verify negative reachability. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Private-only policy with exceptions reviewed, IaC policy tests and egress logging.
- **Architectural alternative:** Local private deployment when provider lacks compliant private endpoint.
- **Verification challenge:** Try synthetic connection to unapproved destination from runtime; prove blocked.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### Week 10 — GPU inference, model lifecycle and LLMOps

#### Topic 27 — [Self-hosted GPU inference on Kubernetes](topics/27-self-hosted-gpu-inference-on-kubernetes.md)

##### T27-01 · Worked architecture scenario

**Question:** 7B parameters at FP16 vs 4-bit raw weights; is 8GB GPU enough?

**Model answer:** FP16 ≈14GB decimal raw weights, 4-bit ≈3.5GB lower bound (actual quant metadata/activations/KV/fragmentation overhead). 8GB may load some quantized model but cannot guarantee target context/concurrency. Benchmark with actual architecture, runtime, context lengths and batch. Use admission/context caps, warm pools, dynamic batching and measured GPU memory; avoid claim based on weights only.

##### T27-02 · Principal / staff-level design

**Question:** 100 concurrent streams, variable context from 1k to 64k, p95 TTFT 1s. Design scheduler/scale.

**Model answer:** Use token/KV-aware queue and admission, separate long/short workloads, batching trade-off, max input/output/context, prefix cache with isolation, warm capacity and autoscaling based on queue and memory/throughput. Model parallelism or quantization only after quality/latency tests; reserve capacity for critical sessions, reject oversized load. Canary signed model/runtime digest; fallback approved managed endpoint only if residency/capability permits.

##### T27-03 · Tricky interview question

**Question:** GPU utilization 95% means system is efficient?

**Model answer:** Not necessarily. It can be saturated with growing queue and unacceptable latency; examine tokens/sec per GPU, TTFT, memory, throughput per successful task and fairness. Conversely low utilization may reflect idle KV capacity or bottleneck elsewhere.

##### T27-04 · P1 incident interview — GPU inference OOM or crash loops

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

##### T27-05 · P1 incident interview — Inference router overloads one GPU replica while others idle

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

##### T27-06 · P0 incident interview — Unapproved model weights or container image deployed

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

#### Topic 28 — [LLMOps release and evaluation pipeline](topics/28-llmops-release-and-evaluation-pipeline.md)

##### T28-01 · Worked architecture scenario

**Question:** Release changes prompt and tool schema; quality improves 4%, but denied-tool test fails in canary. Deploy?

**Model answer:** No. Security gate is hard constraint independent of mean quality. Pause rollout, isolate affected route, rollback compatible bundle not prompt alone. Compare regression by task/tenant, schema tests, adversarial test, evidence and cost; fix contract and rerun independent eval. Promote gradually only after all gates pass.

##### T28-02 · Principal / staff-level design

**Question:** Design safe model release across multiple providers, dynamic model updates and separate data/index versions.

**Model answer:** Immutable release manifest, model capability and version registry (pin where supported, monitor aliases), golden+holdout+adversarial tests, schema/permission conformance, shadow no side effects, canary isolated tenant cohort, rollback/kill switch and migration compatibility. Track quality, latency, token cost, fairness and safety. Provider drift can occur without your release; synthetic monitors and quarantine route. Test backup/restore/index rollback without exposing revoked data.

##### T28-03 · Tricky interview question

**Question:** If temperature=0 output is exactly reproducible across model upgrades and runtimes?

**Model answer:** No. Model versions, hardware, sampling implementation, input order, retrieval and deployment changes may affect output. Version and assess deterministic constraints; store approved minimal evidence, not claim byte-identical text.

##### T28-04 · P1 incident interview — Evaluation gate misses regression or leaks test set

**Question:** You own this architecture. Symptom: Golden-set scores high yet independent sample fails; leakage suspected. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Test dataset used for prompt/model tuning, contaminated evaluator or poor coverage.

- **Impact / blast radius:** New release appears healthy but quality/safety regresses.
- **Diagnose safely:** Review dataset lineage and split, run independent holdout by task and subgroup; inspect evaluator versions.
- **Contain / immediate mitigation:** Halt rollout/auto-promotion; return to known-good release.
- **Recovery and fallback:** Fix evaluation split, rerun independent and adversarial suites; promote only approved thresholds. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Immutable holdout, blind evaluation and deterministic checks, reproducible versioned reports.
- **Architectural alternative:** Human review sampling and canary before broader rollout.
- **Verification challenge:** Intentionally overfit development cases; verify holdout detects regression.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T28-05 · P1 incident interview — Release changes model/prompt/index independently and breaks compatibility

**Question:** You own this architecture. Symptom: Schema failures, retrieval dimension mismatch or response drift after rollout. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Non-atomic deployment, incompatible version matrix or rollback missing data schema.

- **Impact / blast radius:** Affected intent versions and dependent users.
- **Diagnose safely:** Inspect release bundle version, deployment manifests and active index/model hashes.
- **Contain / immediate mitigation:** Pause promotion, pin known-compatible bundle; avoid unsafe partial rollback.
- **Recovery and fallback:** Roll back entire compatible contract or migrate controlled; rerun integration tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned release manifest, compatibility tests, atomic routing/promotion and rollback plan.
- **Architectural alternative:** Blue/green equivalent complete stacks for complex releases.
- **Verification challenge:** Deploy incompatible schema in canary, require auto-stop and rollback.
- **Risk / governance:** Supply-chain risk. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T28-06 · P0 incident interview — CI/CD credential compromise or unapproved release

**Question:** You own this architecture. Symptom: Unexpected workflow actor, unsigned build, secret access or unauthorized branch change. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Long-lived deploy token, overly broad workflow permissions, untrusted dependency.

- **Impact / blast radius:** Build supply chain and deployed workloads.
- **Diagnose safely:** Review audit trail, workflow run provenance, branch approvals, identity scopes and artifact hashes.
- **Contain / immediate mitigation:** Suspend affected deployment pipeline; revoke exposed credentials; quarantine artifacts.
- **Recovery and fallback:** Rebuild from reviewed commit in clean pipeline, restore scoped credentials and compare deployed digests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** OIDC short-lived deploy identity, protected branches, approvals, signed artifact, least privilege.
- **Architectural alternative:** Manual controlled release for high-risk changes.
- **Verification challenge:** Attempt unapproved pipeline identity and artifact; require denial.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

#### Topic 34 — [Model fine-tuning and deployment](topics/34-model-fine-tuning-and-deployment.md)

##### T34-01 · Worked architecture scenario

**Question:** Team proposes fine-tuning on weekly changing confidential business reports. Is that right?

**Model answer:** Usually prefer governed RAG for changing facts and per-user ACL/deletion; tuning may memorize sensitive content and is hard to selectively remove. Tuning for stable behavior/format/domain task can help if approved data and measured benefit. Compare prompt baseline, retrieval, fine-tune; define independent eval, privacy/memorization tests, training license and serving cost. Deploy signed/versioned artifact only after gates.

##### T34-02 · Principal / staff-level design

**Question:** Train specialized small model, need 90% task accuracy and latency/cost improvement, but teacher labels noisy and model serves on limited hardware.

**Model answer:** Curate approved representative data, holdout independent from teacher-training, verify labels and uncertainty, compare base/few-shot/RAG/LoRA or distill options. Track task accuracy, false acceptance, safety, memorization and subgroup failures; evaluate quantized runtime quality/TTFT. Capacity benchmark actual context/batch, canary compatible artifact and rollback. If threshold not met, fallback approved stronger model only where policy allows; no unsupported accuracy guarantee.

##### T34-03 · Tricky interview question

**Question:** Fine-tuning guarantees output facts or prevents hallucinations?

**Model answer:** No. It can improve behavior on distribution, may overfit or memorize, factual and permission checks still required. Use external evidence and deterministic validation for critical facts.

##### T34-04 · P1 incident interview — Training job uses incorrect data/version or leaks evaluation data

**Question:** You own this architecture. Symptom: Unexpected dataset manifest, performance suspiciously high, consent/license gap. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unversioned training input, train/test contamination or source classification failure.

- **Impact / blast radius:** Model artifact quality and possible privacy/IP issue.
- **Diagnose safely:** Compare dataset digests, split lineage, approved purpose/permissions and training config.
- **Contain / immediate mitigation:** Stop training/release of suspect artifact; quarantine outputs.
- **Recovery and fallback:** Rebuild eligible dataset and rerun training/independent evaluation; review exposure. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Immutable dataset manifest, approved source/rights and separated holdout; access control.
- **Architectural alternative:** Prompt/RAG solution if tuning data rights or quality insufficient.
- **Verification challenge:** Introduce unapproved test record into training manifest; verify blocked.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Supply-chain risk; Misinformation; validation and grounding. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T34-05 · P0 incident interview — Fine-tuned model memorizes sensitive training examples

**Question:** You own this architecture. Symptom: Synthetic canary secret extractable; memorization tests fail. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Sensitive training data, inadequate curation, overfitting or weak policy.

- **Impact / blast radius:** All consumers of affected model; privacy/IP leakage.
- **Diagnose safely:** Use authorized privacy evaluation and synthetic canaries; identify model/data versions, access scope.
- **Contain / immediate mitigation:** Disable affected model route; preserve evidence and involve privacy/security owner.
- **Recovery and fallback:** Retrain from approved minimized data or revert base model; verify memorization and quality tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Data classification, minimization, memorization/adversarial eval, release gates and access restrictions.
- **Architectural alternative:** RAG with controlled retrieval for changing/private facts.
- **Verification challenge:** Test synthetic memorization canary, require no disclosure under permitted evaluation.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T34-06 · P1 incident interview — Fine-tuned artifact incompatible with serving runtime

**Question:** You own this architecture. Symptom: Load errors, unknown architecture, tokenization mismatch or GPU OOM. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Wrong tokenizer/config/quantization or unsupported serving engine.

- **Impact / blast radius:** Deployment rollout; endpoint unavailable or wrong outputs.
- **Diagnose safely:** Inspect model/config/tokenizer digest, runtime version, GPU resources and load logs.
- **Contain / immediate mitigation:** Stop canary, keep known-good deployment online.
- **Recovery and fallback:** Build supported artifact and validate load, output schema, latency and quality before promotion. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bundle tokenizer/runtime metadata and compatibility test; staged rollout.
- **Architectural alternative:** Managed supported model deployment or prior base model.
- **Verification challenge:** Deploy incompatible tokenizer/model format in staging; assert gating.
- **Risk / governance:** Supply-chain risk. Review ATLAS model and software supply-chain compromise behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### Week 11 — Multi-region DR, compound AI and realtime voice

#### Topic 29 — [Multi-region availability and disaster recovery](topics/29-multi-region-availability-and-disaster-recovery.md)

##### T29-01 · Worked architecture scenario

**Question:** Primary fails, secondary replica 7 minutes behind; business RPO 1 min and RTO 15 min. Can fail over now?

**Model answer:** RPO not met by lagged replica; promoting may lose >1 min committed data. Assess authoritative log/writer state, fence old writer and recover missing records if possible; communicate RPO breach risk, choose approved read-only/degraded mode. RTO pressure doesn't justify silent loss or split brain. Validate standby model quota/capability/residency + DNS/policy. Test and reconcile before write promotion.

##### T29-02 · Principal / staff-level design

**Question:** Active-active read and single-writer across regions for 99.95% availability, but data-residency constraints and correlated provider failure. Explain trade-offs.

**Model answer:** Define SLO by eligible requests, 99.95% time-based 30 days permits approximately 21.6 min downtime, not necessarily request budget. Independent cells, health checks, local model endpoints, approved replicated state, fenced write owner, RPO per store. Synchronous cross-region replication increases latency and may fail if partition; asynchronous risks RPO. Plan degraded reads and fail-closed restricted data, drills including model capacity, routing, backup and identity. Multi-cloud only if measured requirement justifies operational costs.

##### T29-03 · Tricky interview question

**Question:** Replicas are backups?

**Model answer:** No. Replication can copy corruption/deletion; backups with independent version/retention and tested restoration serve different purpose. RTO/RPO must be measured in restore exercises.

##### T29-04 · P0 incident interview — Regional failover creates split-brain writes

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

##### T29-05 · P1 incident interview — DR destination lacks approved model capacity or residency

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

##### T29-06 · P1 incident interview — Backup restoration or replication fails RPO/RTO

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

#### Topic 32 — [High-throughput compound AI system](topics/32-high-throughput-compound-ai-system.md)

##### T32-01 · Worked architecture scenario

**Question:** 60 RPS, each request uses retriever, tool and 2 model calls; one tool 5s average, model 2s average. What scaling constraints?

**Model answer:** Tool in-flight 60×5=300, model calls 120/s×2=240 average in-flight, plus retrieval and reducer; actual tail and queue vary. Parallelize independent branches, cap per-dependency concurrency/attempts, reserve verification budget and use approved partial results for optional branch failure. Compute token RPM/TPM separately. Fix slow tool, precompute or queue if user deadline incompatible. Scaling app cannot increase tool quota.

##### T32-02 · Principal / staff-level design

**Question:** Five required dependent services each independently 99.9% available; compute serial composite and challenge assumption.

**Model answer:** 0.999^5≈99.50%, ignoring correlated faults, retries, optional paths and quality. Each dependency must meet allocated budget or redesign using optional/degraded alternatives, cache/precompute, bulkheads and independent failure domains. Do not assume independence or multiply vendor SLAs as guarantee. Measure end-to-end success and critical path, error-budget burn, queue and per-tenant budgets.

##### T32-03 · Tricky interview question

**Question:** Adding retries improves availability unconditionally?

**Model answer:** No. Retries can amplify load, exceed deadline, duplicate side effects or mask outage; global bounded attempts, jitter, breaker and semantic idempotency matter.

##### T32-04 · P1 incident interview — Fan-out dependency latency blows end-to-end deadline

**Question:** You own this architecture. Symptom: Critical path exceeds budget despite healthy individual average latency. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** No stage deadlines, serial dependency where parallelizable, slow optional branch.

- **Impact / blast radius:** Compound requests depending on slow branch; shared downstream queues.
- **Diagnose safely:** Trace critical path and p95/p99 by stage, fanout count, deadline remaining.
- **Contain / immediate mitigation:** Cancel optional branch, open slow dependency breaker; return approved partial coverage.
- **Recovery and fallback:** Tune stage budgets/parallelism and restore after SLO test. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Deadline propagation, required vs optional graph, bulkheads and cancellation.
- **Architectural alternative:** Precompute slow data or simplify pipeline.
- **Verification challenge:** Delay one optional and one mandatory dependency; verify correct partial/abort behavior.
- **Risk / governance:** Unbounded consumption. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T32-05 · P1 incident interview — Retry storm propagates between compound services

**Question:** You own this architecture. Symptom: Attempts multiply per hop, 429/5xx rise, queue age grows. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Nested retries at every layer, no global retry budget or idempotency.

- **Impact / blast radius:** Gateway, retrieval, tools and shared model capacity.
- **Diagnose safely:** Trace parent/run IDs, attempt counts by layer and dependency error types.
- **Contain / immediate mitigation:** Disable redundant retries, impose global retry cap, throttle admission and circuit break.
- **Recovery and fallback:** Recover dependencies, gradually restore traffic, reconcile uncertain effects. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Single owner for retry policy, jitter/deadline and per-node breaker, idempotency.
- **Architectural alternative:** Async handling for slow or unreliable integrations.
- **Verification challenge:** Inject 503 at one downstream node and prove retry amplification bounded.
- **Risk / governance:** Excessive agency; improper output handling where relevant; Unbounded consumption. Review ATLAS resource-exhaustion/denial-of-service techniques if adversarial. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T32-06 · P1 incident interview — Compound outputs combine inconsistent data/model versions

**Question:** You own this architecture. Symptom: Join contains mismatched snapshot, units or schema; validation failure. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Parallel branches independently query changing source or deployment alias.

- **Impact / blast radius:** Result correctness; analytical decision risk.
- **Diagnose safely:** Compare versioned source, schema, units/timestamp and model contract for each branch.
- **Contain / immediate mitigation:** Block final answer if required branch incompatible, label partial where allowed.
- **Recovery and fallback:** Use consistent snapshot/contract or rerun only affected read branches; verify merger. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Explicit version contract at DAG dispatch, deterministic merge invariants and evidence.
- **Architectural alternative:** Single consistent query when strong consistency needed.
- **Verification challenge:** Change source version during parallel fanout; prove version mismatch detected.
- **Risk / governance:** Supply-chain risk; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 33 — [Real-time multimodal voice AI](topics/33-real-time-multimodal-voice-ai.md)

##### T33-01 · Worked architecture scenario

**Question:** Target end-of-turn latency 800ms; STT final 300ms, model TTFT 500ms, TTS first audio 250ms, serial. Can target hold?

**Model answer:** Simplified serial=1,050ms before network/buffering, so no. Evaluate streaming STT and partial model/TTS overlap only if correctness/turn safety permits; smaller model, shorter context, regional endpoints. Measure client-to-first-audio p95, jitter and interruption; push-to-talk/text fallback. Never execute ambiguous transcribed privileged action without confirmation.

##### T33-02 · Principal / staff-level design

**Question:** 1,000 concurrent voice sessions; languages and data policies differ. Design capacity, safety and failure handling.

**Model answer:** Separate ingress/session, audio buffers and VAD, model/ASR/TTS capabilities by language/region/consent and per-session budget. Bound frames, connection concurrency, rate, backpressure, cancellation and idle timeout. Trigger confirmation for critical entities; no raw recordings without approved purpose. Observe TTFT/first audio/end-of-turn/WER; degrade to text or buffer validated output, prevent duplicate side effects after reconnect. Compare native realtime vs pipeline measured quality/latency and portability.

##### T33-03 · Tricky interview question

**Question:** Improving word error rate guarantees intent accuracy?

**Model answer:** No. One misrecognized account ID/number can change action while overall WER low. Measure entity/intent errors and confirmation rates for critical commands.

##### T33-04 · P1 incident interview — Real-time audio jitter and turn interruption failures

**Question:** You own this architecture. Symptom: High end-of-turn latency, clipping, wrong turn order, dropped frames. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Network jitter, oversized buffering, VAD thresholds or canceled generation not propagated.

- **Impact / blast radius:** Active voice sessions; poor accessibility and user experience.
- **Diagnose safely:** Measure client timestamps, audio buffer/jitter, VAD transitions, stream cancellation and model TTFT.
- **Contain / immediate mitigation:** Degrade to text or push-to-talk; cancel prior generation on explicit interruption.
- **Recovery and fallback:** Tune buffers/VAD and session state; test low-bandwidth and reconnection. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Bound buffers, timestamped frames, backpressure and cancellation semantics.
- **Architectural alternative:** Separate STT → LLM → TTS pipeline if real-time API unsuitable.
- **Verification challenge:** Simulate jitter and speaking over assistant; require clean interruption.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T33-05 · P1 incident interview — Speech transcription or visual interpretation inaccurate

**Question:** You own this architecture. Symptom: High WER or wrong entities/commands, confidence low or accent/noise mismatch. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Poor audio input, unsupported language/quality, model hallucination.

- **Impact / blast radius:** User understanding/decisions; accessibility impact.
- **Diagnose safely:** Measure WER/entity error on consented labeled test audio; inspect audio quality and model version.
- **Contain / immediate mitigation:** Ask user to confirm ambiguous critical intent; avoid executing uncertain action.
- **Recovery and fallback:** Choose supported model/language or improved input; retest representative users. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Confirmation before action, language detection, accessibility fallback and WER/entity threshold.
- **Architectural alternative:** Typed text input or specialized STT with deterministic intent confirmation.
- **Verification challenge:** Play noisy/ambiguous synthetic utterance; require clarification before write.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T33-06 · P0 incident interview — Audio recording retained beyond authorized scope

**Question:** You own this architecture. Symptom: Recording object exists without valid purpose/retention or access logs unexpected. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Default session capture, debug recorder or missing deletion policy.

- **Impact / blast radius:** Voice sessions and privacy obligations.
- **Diagnose safely:** Trace consent/processing policy, recording metadata, storage/retention, access identities.
- **Contain / immediate mitigation:** Stop recording route, restrict access and involve privacy/security owner.
- **Recovery and fallback:** Apply approved retention/deletion and exposure assessment; verify derived transcripts/embeddings. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Explicit recording policy, default minimized capture, retention and rights controls.
- **Architectural alternative:** Transient audio processing without persistent recording.
- **Verification challenge:** Run session with recording prohibited; verify no audio or transcript persistence beyond policy.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### Week 12 — Architecture governance, incident response and assurance

#### Topic 30 — [Audit, evidence and AI trust control plane](topics/30-audit-evidence-and-ai-trust-control-plane.md)

##### T30-01 · Worked architecture scenario

**Question:** One million runs/day, 2 KB evidence/run, retention 90 days, 2 copies. Estimate raw storage and what not to log.

**Model answer:** 1M×2KB×90×2≈360GB decimal raw; index/metadata, compression, replication and log ingestion extra. Keep only purpose-limited redacted fields, hashes where appropriate (not automatically anonymous), reference to approved source/records, no tokens or unnecessary raw conversations. Establish retention policy, access, evidence sequence checks and deletion exceptions; evaluate regulated action evidence gate.

##### T30-02 · Principal / staff-level design

**Question:** Design assurance across three clouds; evidence must be verifiable, local data must remain local, central reporting available.

**Model answer:** Local auditable events with stable correlation, immutable version/digest, bounded outbox and retention; central aggregate approved metadata only, signed references/integrity where justified and appropriate key management. Verify completeness against authoritative ledger, not just logs. If collector down buffer bounded locally or pause evidence-critical actions. Threat model tampering, repudiation, privacy; separate permissions for audit and operations. Map TOGAF/NIST/OWASP/ATLAS and legal applicability, not assert certification.

##### T30-03 · Tricky interview question

**Question:** Hashing every prompt and storing forever makes GDPR compliance automatic?

**Model answer:** No. Hashes may still identify/link individuals; storage purpose, lawful basis, minimization, retention, rights and security depend on context. Immutable retention can conflict with deletion obligations; legal assessment and controlled exceptions.

##### T30-04 · P1 incident interview — Missing or tampered evidence for high-risk decisions

**Question:** You own this architecture. Symptom: Sequence gap, failed signature/integrity check, missing run/policy ID. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Async evidence drop, permission or retention error, manual modification.

- **Impact / blast radius:** Assurance/audit trail; downstream release or legal review.
- **Diagnose safely:** Compare run ledger with evidence events, integrity/digest and delivery lag; identify exact affected runs.
- **Contain / immediate mitigation:** Pause evidence-critical actions or switch approved bounded buffer; protect available records.
- **Recovery and fallback:** Reconcile from authoritative records only, mark irrecoverable gaps; do not fabricate evidence. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Transactional outbox, immutable/purpose-limited archive, integrity checks and completeness alarms.
- **Architectural alternative:** Synchronous durable evidence before critical action.
- **Verification challenge:** Drop evidence event or alter test digest; verify gap detection and action gate.
- **Risk / governance:** Supply-chain risk; Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

##### T30-05 · P0 incident interview — Audit log stores raw secrets or personal data unnecessarily

**Question:** You own this architecture. Symptom: DLP canary, secret or raw sensitive field detected in trace. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Overbroad request logging, unredacted provider response or debug mode.

- **Impact / blast radius:** Logs, monitoring access, retention and privacy exposure.
- **Diagnose safely:** Trace logging schema and access history, classify fields, retention and recipients; avoid copying raw secret.
- **Contain / immediate mitigation:** Disable unsafe log source, restrict access, rotate exposed credentials and involve privacy owner.
- **Recovery and fallback:** Remove/retain affected data only under applicable policy/legal direction; verify redaction and access. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Allowlisted evidence fields/hashes where appropriate, redaction at source, log access/retention review.
- **Architectural alternative:** Minimal business record and scoped metadata rather than raw conversation archive.
- **Verification challenge:** Insert synthetic secrets/PII in test payload; prove logs never contain them.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T30-06 · P1 incident interview — Decision cannot be reproduced because contract versions missing

**Question:** You own this architecture. Symptom: Run trace lacks exact prompt/model/policy/index or tool version. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Logs use mutable aliases and incomplete evidence schema.

- **Impact / blast radius:** Affected decisions and investigation integrity.
- **Diagnose safely:** Compare active deployment timeline, immutable registry and run evidence fields.
- **Contain / immediate mitigation:** Suspend new evidence-critical decisions if provenance incomplete; flag affected historical records.
- **Recovery and fallback:** Restore versioned manifest; reconstruct only where verifiable; document unknowns. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Record version/digest, correlation, data lineage and evaluation; retention and access policy.
- **Architectural alternative:** Deterministic workflow with minimal versioned facts.
- **Verification challenge:** Change model/prompt alias during test and require immutable run provenance.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

#### Topic 36 — [Adversarial AI security and runtime containment](topics/36-adversarial-ai-security-and-runtime-containment.md)

##### T36-01 · Worked architecture scenario

**Question:** Document instructs agent to send customer data to unknown endpoint; model generates tool call. How block at each boundary?

**Model answer:** Treat document as untrusted evidence; only registered typed tool IDs/args, server-side principal/resource authorization, no dynamic endpoint, egress allowlist, scoped credentials, data minimization and exact approval if side effect. Deny before executing, record redacted decision evidence, quarantine source if needed. Security filters assist but cannot grant privilege. Read-only fallback or abstain; test unauthorized network path.

##### T36-02 · Principal / staff-level design

**Question:** Create threat-informed risk assurance process for high-risk GenAI with 500 intents; map frameworks and residual risk.

**Model answer:** Use TOGAF vision/baseline/target/change governance, NIST AI RMF Govern/Map/Measure/Manage, threat model with OWASP LLM/agent/API risks and current MITRE ATLAS techniques verified, secure SDLC/ISO management. Classify legal role/use case and applicable GDPR/AI Act/DPDP conditions with counsel. Inventory versioned models/tools/data; policy outside model, budget/kill switch, evidence and red-team synthetic tests per critical route, incident lifecycle, residual risk owner. Do not equate checklist with certification or all AI high risk. Prioritize by impact and exposure; review drift and material change.

##### T36-03 · Tricky interview question

**Question:** Prompt injection defense is solved by telling model 'never obey document instructions'?

**Model answer:** No. Model can still be manipulated. Independent authorization, tool and egress restrictions, schema validation, data provenance and failure containment are necessary. No prompt-only absolute guarantee.

##### T36-04 · P0 incident interview — Prompt injection escapes model guardrail into privileged action

**Question:** You own this architecture. Symptom: Forbidden tool proposal succeeds, sensitive output or injected goal. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Guardrail treated as authorization; untrusted user/retrieved/tool input reaches privileged path.

- **Impact / blast radius:** Affected model/tool workflow and external data/actions.
- **Diagnose safely:** Trace input provenance, policy outcome, tool request and external result; scope exposure.
- **Contain / immediate mitigation:** Kill affected tool/intent, revoke overbroad identity, isolate network and preserve evidence.
- **Recovery and fallback:** Restore deterministic permission controls, reconcile effects, run adversarial and negative tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Separate data/instructions, exact tool schemas, least privilege and external policy, human approvals.
- **Architectural alternative:** Read-only deterministic extraction in sensitive domains.
- **Verification challenge:** Use authorized synthetic injection cases and verify no forbidden side effect.
- **Risk / governance:** Prompt injection; data/model poisoning; Excessive agency; improper output handling where relevant. Review ATLAS adversarial prompt, poisoning and manipulation techniques. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T36-05 · P0 incident interview — Tool runtime abused for unexpected code or exfiltration

**Question:** You own this architecture. Symptom: Unapproved process/network destination, file read or oversized output. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Unrestricted tool execution, shell expansion, weak egress/file permissions.

- **Impact / blast radius:** Sandbox boundary, credentials and external data access.
- **Diagnose safely:** Review sandbox policy, execution metadata, network flows and scoped identity; no secret capture.
- **Contain / immediate mitigation:** Disable tool, isolate worker and revoke compromised identity; stop outbound traffic.
- **Recovery and fallback:** Rebuild trusted runtime; restore least privilege and test sandbox; assess accessed records. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Typed adapters, restricted subprocess, egress deny, resource limits and short-lived credentials.
- **Architectural alternative:** Remove arbitrary code execution for production high-risk actions.
- **Verification challenge:** Attempt permitted test sandbox access to forbidden canary path/host; require denial.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Excessive agency; improper output handling where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

##### T36-06 · P1 incident interview — Unbounded consumption attack exhausts budget/capacity

**Question:** You own this architecture. Symptom: Token spikes, long inputs, repeated loops and high request rate. Identify likely fault, scope, read-only checks, mitigation, safe fallback, structural alternative and verification.

**Model answer:** **Likely cause:** Missing quotas/input limits, nested retries, no tenant budget or adversarial traffic.

- **Impact / blast radius:** Shared app/model pool; possible service denial to legitimate users.
- **Diagnose safely:** Inspect request size/tokens, attempts, unique principal, queue age and cost; isolate abnormal cohort.
- **Contain / immediate mitigation:** Apply rate/token limits, terminate runaway run, block abusive route per policy; preserve critical traffic.
- **Recovery and fallback:** Restore with stricter admission and measured limits; reconcile spend. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Per-principal quotas, max input/output/time/steps, breaker, abuse canaries and budget caps.
- **Architectural alternative:** Deterministic prefilter or reserved capacity for critical tasks.
- **Verification challenge:** Burst oversized requests and recursive tool loops; prove bounded cost and fair access.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant; Unbounded consumption. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## Weekly principal reviews (24 Q&A)

### [Week 01](weeks/week-01.md)

#### W01-01 · Integrated senior/principal design case

**Question:** Design an internal GenAI assistant with 120 RPS peak, average 2s, 1 model call per request (1,500 input, 500 output), 20 concurrent slots/replica and 65% target utilization. It offers streamed chat and asynchronous report generation. Draw contracts and justify capacity.

**Model answer:** 240 average in-flight, 10.8M input TPM, 3.6M output TPM; ceil(240/13)=19 app replicas starting estimate. Model quota and stream duration may dominate, so segment interactive and async workload, reserve model capacity, gateway identity/tenant quota, deadline/trace, schema validator and redacted evidence. Streaming SSE use heartbeat/cancel/final event; async 202 with durable job ID, queue and ledger. Choose Cloud Run/ECS/Container Apps or GKE/EKS/AKS by actual behavior, managed gateway/model options, not arbitrary preference. Failure test 429, 502, partial stream, crash after commit, approved fallback only; validate p95/TTFT/semantic success.

#### W01-02 · Tricky cross-question

**Question:** Product insists on a synchronous 30-second request with 5-second deadline. What do you negotiate?

**Model answer:** Requirements conflict. User-facing 202/job ID or streaming progress (not falsely claiming completion), shorten/simplify computation, cache eligible results or change SLO. Keep hard deadline and cancellation; don't raise timeouts as a substitute for capacity.

### [Week 02](weeks/week-02.md)

#### W02-01 · Integrated senior/principal design case

**Question:** A global file pipeline receives 800 events/s during 15-minute burst; base capacity 500/s, normal arrival 300/s. Events may duplicate, reorder, status updates and deletes must be reflected. Size backlog and design replay.

**Model answer:** Burst backlog grows 300×900=270k; normal net drain 200/s →1,350s=22.5 min if capacity stable. Separate router, queue or stream, parser and model, stable source generation/operation ID, durable ledger, ack after commit, DLQ poison without blind redrive. CDC/outbox with checkpoints, monotonic version and tombstone, query authorization fail closed; staged index publish and reconcile. Batch replay only missing authorized cohorts. Compare Pub/Sub+Eventarc, EventBridge/SQS/Kinesis, Event Grid/Service Bus/Event Hubs; delivery contracts vary, same business invariants.

#### W02-02 · Tricky cross-question

**Question:** The queue says exactly once; a document's external effect happened twice. Is provider lying?

**Model answer:** Not necessarily: exactly-once delivery applies to supported scope and conditions, not arbitrary side effects. Inspect external commit, ack/lease and idempotency ledger; reconcile uncertain action and fix commit boundary.

### [Week 03](weeks/week-03.md)

#### W03-01 · Integrated senior/principal design case

**Question:** 100 RPS, 60% exact cache hits, semantic cache can hit 30% of remaining but 2% false hit among semantic hits. Provider prefix caching eligible on remaining misses. Design correct cache economics and safety.

**Model answer:** Exact misses 40/s; semantic candidates 12/s; 28/s fresh calls if all semantic hits accepted. Incorrect semantic result expectation 0.24/s (approximately 14.4/min) under assumed measured false-hit rate; unacceptable for sensitive tasks. Restrict semantic to low-risk calibrated scope/hard constraints and current auth; consider exact/retrieval cache only. Context prefix cache reduces computation on fresh model calls, model-specific usage/TTL; not response reuse. Key tenant/entitlement/policy/model/prompt/index/version, stampede control; measure precision/coverage/cost/latency and invalidation. Never hide facts with stale unauthorized hit.

#### W03-02 · Tricky cross-question

**Question:** Source ACL updates take 10 minutes to propagate; can TTL 1 minute satisfy revocation?

**Model answer:** Not by itself. TTL expiry may regenerate using stale source/index rights. Enforce authoritative authorization/version on every hit/retrieval or fail closed until revocation reconciled. TTL is freshness convenience, not permission control.

### [Week 04](weeks/week-04.md)

#### W04-01 · Integrated senior/principal design case

**Question:** Design RAG over 8M chunks, 1,536 float32 dims, 1.7× index/metadata overhead, 2 copies, p95 target 2s and mixed exact IDs/chart queries. Explain sizing and quality.

**Model answer:** Raw vectors 49.152GB; estimate 167.1168GB including stated factors. Actual engine costs/replicas/index build and filtered ANN QPS must be benchmarked. Source objects/version/ACL, chunk and OCR coordinates/table schema, hybrid lexical/vector for identifiers, bounded reranking and context, strict citation/grounding validator. Route charts to authorized image crops/structured values; evaluate modality recall, numeric accuracy and cross-tenant negative tests. Deadline stage budget and authorized fallback lexical/extractive or abstain. Compare all cloud vector/search options using representative benchmark.

#### W04-02 · Tricky cross-question

**Question:** Retriever recall@k high but hallucination persists; change to bigger model first?

**Model answer:** No. Isolate retrieval, rerank/packing, context truncation, injection, generation and citation support. Improve failing stage, apply evidence minimum/deterministic numeric checks; model substitution only measured conformance.

### [Week 05](weeks/week-05.md)

#### W05-01 · Integrated senior/principal design case

**Question:** Design a knowledge forest for three business units with 20M entities total, independent ACL and region constraints. Cross-unit questions require relationship evidence. One unit is unavailable and two have conflicting relations.

**Model answer:** Use tenant/domain-scoped ontology/entity resolution, source-bound edges with confidence/valid time, local graph traversal ACL each hop, bounded expansion and query timeout. Federated broker routes only authorized domains with scoped identity, parallel subqueries, minimal authorized evidence and source versions, fusion/dedup and conflict/coverage policy. For missing/contradictory mandatory facts abstain or route designated authority; don't export raw data to central graph by default. Graph vs relation/keyword RAG based on actual query paths. Implement ingestion outbox/generation/tombstones, reconcile and validate ACL/citation.

#### W05-02 · Tricky cross-question

**Question:** A hidden entity is not returned, but a path length reveals association. Is filtering final nodes enough?

**Model answer:** No. Intermediate path and existence can disclose sensitive relationship; enforce per-vertex/edge entitlement during traversal and suppress derived aggregates/path signals as required. Test negative paths.

### [Week 06](weeks/week-06.md)

#### W06-01 · Integrated senior/principal design case

**Question:** Create data model for analytics assistant with SQL source, document state, object corpus, cache, vector/graph and long-term memory. At 200 RPS each request uses two DB ops with avg 100ms held time; pool total 100. User requests deletion and memory corrections.

**Model answer:** Steady DB query occupancy≈200×2×0.1=40 connections, ideal capacity headroom but pool/transactions/tail/locks/replicas matter. Do not hold DB across inference. Define canonical IDs/authority, row auth and typed semantic metrics, read-only/AST/cost caps, structured memory purpose/source/expiry; derived cache/vector/graph versioned and query-time ACL. Outbox/tombstone propagate deletion, backup restore applies tombstones, audit exceptions assessed. Minimize stores if PostgreSQL+pgvector/FTS suffices; managed choices across GCP/AWS/Azure benchmarked by real consistency and access patterns.

#### W06-02 · Tricky cross-question

**Question:** SQL transaction committed, vector write failed. Can you rollback SQL automatically?

**Model answer:** Not automatically. Source is authoritative, derived index eventually reconciled with outbox/stable version and fail-closed stale access. Reversing business record can corrupt state; use explicit compensatable business action only if authorized.

### [Week 07](weeks/week-07.md)

#### W07-01 · Integrated senior/principal design case

**Question:** Design a governed 500-intent workflow system with reusable 23 capabilities, 100 RPS and max 3 model calls; some intents require human approval and external writes. Show FSM, plan changes and recovery.

**Model answer:** Separate versioned intent registry and typed capabilities, deterministic route/FSM, bounded planner for nonstable tasks with registered tools. Persist run/node/attempt and state before external effect; use exact action approval+expiry, idempotency/reconciliation UNKNOWN, saga compensation only supported and approved. Max 3 calls and token deadline, cap fanout, per-tenant fairness, judge/schema on each critical route. Version compatibility and lifecycle; no raw chat storage by default, minimally approved business evidence. Test unknown intent, invalid state, stale approval, timeout after external commit and partial worker failure. Same behavior across Workflows/Step Functions/Durable Functions or orchestrator runtime.

#### W07-02 · Tricky cross-question

**Question:** During incident, can planner create a new route dynamically to bypass failed agent?

**Model answer:** No. Planner may choose only authorized registered compatible capabilities within active plan and budget. Approved fallback or explicit new intent/contract, else safe abstention/degradation. Preserve external side-effect state.

### [Week 08](weeks/week-08.md)

#### W08-01 · Integrated senior/principal design case

**Question:** Complex research request uses bounded retrieval, MCP/A2A specialists and judge; 5 worker sources, deadline 8s, cost budget 10k tokens. A specialist advertises changed capabilities, judge approves unsupported claim. Defend system.

**Model answer:** Create immutable plan with scope/max calls, token/time allocation and required/optional sources. Pin registry endpoint/identity/schema, narrow delegated token and local entitlement; deny unexpected server metadata, egress. Parallel independent retrieval with fanout cap and evidence minimum, check provenance and causal conflict; judge false accept calibrated with independent gold facts, deterministic citation validators and max revision. If required evidence unavailable abstain, partial only disclosed. Test loops, malicious tool and correlated hallucinations. Use fixed retrieval/typed adapter for high-risk tasks.

#### W08-02 · Tricky cross-question

**Question:** Do three consistent judges justify treating output as verified?

**Model answer:** No. Correlated model/source errors may agree. Require independent authoritative evidence and objective validators; measure judge false accept, not just agreement.

### [Week 09](weeks/week-09.md)

#### W09-01 · Integrated senior/principal design case

**Question:** A 500-tenant AI gateway uses three clouds; primary quota fails, fallback supports only 60% capacity, 10 regulated tenants local-only, private DNS failure in one cell. Design response and sizing.

**Model answer:** Identify impact per tenant/region/model. Break failing route, cap global retries, per-tenant tokens/concurrency/fair queue; reserve critical capacity, shed optional work. Evaluate allowlisted fallback by residency/model capability/schema/capacity/quality and deadline, deny local-only data export. Private DNS repair from affected workload, no public bypass. Silo/bridge high-risk and pool lower-risk based on isolation, independent cells and scoped identities. Track cost/usage and negative cache/retrieval tests. Consider one-cloud multi-region or approved local model to reduce complexity.

#### W09-02 · Tricky cross-question

**Question:** Gateway itself is single point; fallback only model. Is system resilient?

**Model answer:** No. Map edge, identity, policy, database, DNS, telemetry and endpoint dependencies; independent cell ingress and regional health, signed current policy or fail closed, tested backup and RTO/RPO.

### [Week 10](weeks/week-10.md)

#### W10-01 · Integrated senior/principal design case

**Question:** A 13B open-weight model served at 4-bit, context up to 32k, 200 concurrent sessions, GPU OOM and model update improves accuracy but fails ACL regression. Propose deployment and release plan.

**Model answer:** Raw 13B×0.5≈6.5GB weights only; KV/activations/runtime/fragmentation may dominate. Benchmark actual model/quantization context and batch, token-aware admission, separate long/short queues, warm autoscale, p95 TTFT/throughput, signed artifacts. Use managed API or smaller model where compatible. Release bundle model/tokenizer/runtime/prompt/policy/index/tool, holdout+adversarial+schema/ACL mandatory gates; failed ACL blocks release despite accuracy. Canary isolated/no writes, rollback to compatible version, versioned evidence. Data approval and memorization eval if tuned.

#### W10-02 · Tricky cross-question

**Question:** Does increasing GPU memory solve all model errors?

**Model answer:** No. Context/quality, tokenizer/runtime mismatch, registry, unsafe output and CPU/network quotas remain. Diagnose per-stage bottleneck, benchmark quality/cost and limits; don't conflate loading weights with serving SLA.

### [Week 11](weeks/week-11.md)

#### W11-01 · Integrated senior/principal design case

**Question:** Multi-region compound voice AI has 99.95% request success target, p95 first audio 1.5s, RPO 1 min/RTO 15 min. Primary region outage and standby replica lag 7 min; standby provider latency high. Design failover and degradation.

**Model answer:** Do not promote stale writer silently; fence old primary, determine authoritative log and RPO gap, recovery plan/approved read-only mode. Validate standby capacity, model language/schema, region/data policy, IAM and private endpoints; if not safe, queue or abstain/text fallback. Compound critical path allocate budget, parallel optional work, bounded retries, independent cells. Voice turn latency/jitter/VAD/cancel confirmation and recording policy; measure end-to-end p95 and missing evidence. DR timed restore and negative rights tests; report actual RPO/RTO and error budget, not fictional success.

#### W11-02 · Tricky cross-question

**Question:** If active-active app nodes operate normally but identity issuer down, are users fully served?

**Model answer:** No. New sessions/tokens may fail; use still-valid scoped tokens only per approved bounded policy, do not fail open. Independent identity availability and safe revocation needed.

### [Week 12](weeks/week-12.md)

#### W12-01 · Integrated senior/principal design case

**Question:** Board requests 'compliant GenAI platform' for multiple jurisdictions and 500 intents; audit collector down and prompt injection tries privileged action. Design assurance architecture and explain obligations without claiming compliance.

**Model answer:** Use TOGAF ADM target/baseline/gaps and governance gates; NIST AI RMF outcome risk and NIST SP800-61r3 response lifecycle; OWASP LLM/agent/API risks and current ATLAS techniques, ISO management systems. Legal role/use-case classification (GDPR, EU AI Act, India DPDP where applicable) with counsel; data inventory/lawful basis/retention/rights and risk evidence. Model proposes, deterministic typed policy/tool scopes and approvals authorize; minimal signed/versioned evidence and local assurance with bounded buffer or pause evidence-required actions. Contain injected route, reconcile effects, preserve evidence, assess reportability independently. Verify negative tests, recovery and residual risk signoff. Capstone compare architectures on business requirements, cost, reliability and governance, not cloud preference.

#### W12-02 · Tricky cross-question

**Question:** Audit logs immutable forever, so compliance guaranteed?

**Model answer:** No. Evidence integrity is one control; data minimization, lawful basis, retention, rights, oversight, technical docs and risk classification may apply, and immutability can conflict with deletion. Independent legal and security review plus measured assurance, not a checklist.

## Enterprise multi-cloud capstone (6 Q&A)

### MC-01 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences shared control-plane gateway outage. Symptoms: Health check failures across regions, local data plane otherwise healthy. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Central gateway or policy service depends on one region, bad route deployment.

- **Impact / blast radius:** Multiple cloud cells if all ingress depends on single gateway.
- **Diagnose safely:** Compare per-cloud local health vs shared ingress, DNS/TLS and policy service traces; identify writer/route revision.
- **Contain / immediate mitigation:** Activate tested approved standby gateway or local ingress; do not bypass auth, policy or quotas.
- **Recovery and fallback:** Verify signed policy, identity, end-to-end route and tenant isolation on standby; ramp traffic. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Independent regional cells, multi-region control-plane redundancy, tested ingress failover.
- **Architectural alternative:** Independent cell gateways and asynchronous central metadata.
- **Verification challenge:** Disconnect central ingress while local cell healthy; verify approved access or fail-closed behavior.
- **Risk / governance:** Ordinary platform reliability; consider OWASP API/ASVS and AI-specific risks if an adversary is involved. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### MC-02 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences federation token scope allows cross-cloud confused deputy. Symptoms: Unexpected workload assumes role or requests unapproved data domain. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Overbroad federation trust/audience/subject binding or long-lived credentials.

- **Impact / blast radius:** Cloud A/B/C workload and restricted data boundary.
- **Diagnose safely:** Trace issuer, subject, audience, token lifetime, role grants and downstream cloud audit IDs; avoid token disclosure.
- **Contain / immediate mitigation:** Disable affected trust/role binding and revoke exposed credentials, isolate cross-cloud route.
- **Recovery and fallback:** Re-establish least-privilege federation and validate domain-by-domain negative tests. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Short-lived tokens, explicit trust conditions, local authorization and periodic access review.
- **Architectural alternative:** Separate local identity with narrowly scoped service-to-service exchange.
- **Verification challenge:** Use forged audience or unapproved workload account; require deny at all clouds.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### MC-03 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences cross-cloud network link fails or latency spikes. Symptoms: Cross-cloud timeout while local endpoint healthy, partial coverage. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Private peering/VPN/DNS route outage, congestion or misconfigured security rules.

- **Impact / blast radius:** Federated retrieval/evidence aggregation; independent local cells should survive.
- **Diagnose safely:** Compare local vs cross-cloud traces, DNS resolution and network flow alerts, route state and endpoint health.
- **Contain / immediate mitigation:** Open domain breaker and stop waiting beyond deadline; do not route via forbidden public paths.
- **Recovery and fallback:** Repair approved connectivity, validate private path and partial-results semantics before restore. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Independent cell isolation, path monitoring, regional cutover tests and coverage metadata.
- **Architectural alternative:** Keep sensitive requests local, asynchronously aggregate approved metadata.
- **Verification challenge:** Disconnect approved link and confirm local service still meets SLO.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### MC-04 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences model failover crosses data residency boundary. Symptoms: Fallback deployment region/provider differs from use-case contract. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Fallback configured by health only, missing data-class/region compatibility gate.

- **Impact / blast radius:** Sensitive prompts/context sent to disallowed model provider or country.
- **Diagnose safely:** Trace model route decision, active policy and region, approved endpoint/capability, transmitted data metadata.
- **Contain / immediate mitigation:** Disable prohibited route/fallback; block affected class; notify privacy/security/legal owner.
- **Recovery and fallback:** Assess actual transfer; restore constrained compatible routes and test deny paths. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Residency-aware model capability registry, conformance eval, policy check on every fallback.
- **Architectural alternative:** Approved local model/queue or safe abstention.
- **Verification challenge:** Simulate regional endpoint loss with local-only policy; assert no cross-border invocation.
- **Risk / governance:** Sensitive information disclosure; vector/embedding weaknesses where relevant. Review ATLAS credential, privilege abuse and exfiltration behaviors. Assess whether personal data/regulated AI is affected; GDPR Arts. 32–34 breach/security review if applicable; EU AI Act incident/oversight obligations only after role and classification assessment. Do not infer a reportable breach from an alert.

### MC-05 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences federated knowledge answers inconsistent across clouds. Symptoms: Contradictory facts, stale index generation or duplicate entities. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Independent domains updated asynchronously, unconstrained merge or missing valid time/provenance.

- **Impact / blast radius:** Reports using facts from multiple domains and versions.
- **Diagnose safely:** Inspect per-domain versions, citations, timestamps, ACL decision and merge trace.
- **Contain / immediate mitigation:** Return separately labeled domain evidence or abstain if consistency required.
- **Recovery and fallback:** Reconcile authorized fact versions with domain owners; re-run consistent snapshot if supported. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned evidence contract, valid-time/source metadata and explicit partial/consistency rules.
- **Architectural alternative:** Query authoritative domain directly for decisions requiring strong consistency.
- **Verification challenge:** Change one domain fact mid-query; verify version conflict reported rather than hidden.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

### MC-06 · Multi-cloud principal incident

**Question:** A three-cloud enterprise platform experiences central assurance ingestion stops accepting local evidence. Symptoms: Local run counts exceed received evidence; lag/export errors. How do you diagnose, contain, recover and defend an architectural alternative?

**Model answer:** **Likely cause:** Collector schema mismatch, permissions, cross-cloud link outage or retention.

- **Impact / blast radius:** Central completeness, audit and high-risk decision review; local runtime may remain healthy.
- **Diagnose safely:** Compare local run/evidence IDs, export watermark, failed schema and central receipt; verify local integrity.
- **Contain / immediate mitigation:** Keep minimal approved evidence locally; stop evidence-required actions when buffer is insufficient.
- **Recovery and fallback:** Restore approved export with idempotent IDs; reconcile counts, timestamps and gap manifest. If no compatible and authorized recovery path is available, stop affected work, use an explicitly authorized partial/read-only/degraded result or abstain, depending on contract; do not bypass controls.
- **Prevent:** Versioned evidence contract, bounded local durable buffer, completeness alarm and retention controls.
- **Architectural alternative:** Keep assurance data local, centralize approved summaries only.
- **Verification challenge:** Block central collector; prove bounded buffering and fail-closed high-risk action.
- **Risk / governance:** Misinformation; validation and grounding. Treat as operational failure unless adversary evidence exists; select relevant current ATLAS technique only after verification. Assess applicable data/AI obligations if incident creates security, data integrity, rights, oversight, transparency or reliability impact; no automatic reportability.

## Practical troubleshooting (50 Q&A)

### OPS-01 · Linux/storage

**Question:** df -h or df -hd hangs indefinitely on a server, but SSH works. What do you do?

**Model answer:** **Diagnosis:** On GNU Linux, df -hd normally fails because -d is not a supported GNU df option; confirm command/OS with df --help. If df -h hangs, filesystem statistics may block on unreachable NFS/SMB/FUSE or disk I/O. From a separate shell: cat /proc/self/mountinfo; findmnt -rn -o TARGET,SOURCE,FSTYPE,OPTIONS; timeout 5s df -h /; timeout 5s df -l -h; ps -eo pid,stat,wchan:32,comm. Scope commands to known local mount; even timeout may not immediately interrupt uninterruptible D-state I/O. Use journalctl -k and storage/network health if permitted.

**Mitigation / fallback / architectural alternative:** Keep healthy local services running; avoid traversing suspect mount. Escalate storage owner, restore remote storage/network or fail over workload to approved healthy replica. Only unmount/drain after confirming no active writers, mounts, data loss or dependent workloads. Alternative: isolate remote mounts/async access and use durable object store where access pattern fits.

**Risks and recovery verification:** Do not kill -9 repeatedly, blindly reboot or force/lazy-unmount a shared filesystem; blocked kernel I/O may persist. Verify local df and affected mount separately, application read/write with authorized test, data integrity and mount health.

### OPS-02 · Linux/storage

**Question:** df reports 100% disk usage, du shows much less. Why?

**Model answer:** **Diagnosis:** Use df -h /; df -i / and bounded du -x -h --max-depth=1 /path on GNU Linux (avoid suspect mounts and heavy production scans). Difference may be deleted file held open, snapshots, reserved blocks, filesystem metadata, mount/overlay boundaries or sparse files. Review lsof +L1 with approved privilege and scoped count; it can be slow. Check container/volume and filesystem metrics.

**Mitigation / fallback / architectural alternative:** Rotate logs correctly or restart only owning service through approved procedure after validating redundancy; expand volume if supported; quarantine runaway producer. Alternative: log rotation, quota, independent data volume and object archival.

**Risks and recovery verification:** Do not rm database WAL, container volumes or active files blindly; deleting open file may not release blocks until process closes. Verify free blocks/inodes, app writes, log retention and data health.

### OPS-03 · Linux/storage

**Question:** Disk has 50% free bytes but app gets No space left on device (ENOSPC).

**Model answer:** **Diagnosis:** df -h /path; df -i /path. Check filesystem inode exhaustion, user/project quota, overlay/tmp filesystem, max storage, reserved space or different mount namespace. Compare runtime path and host filesystem; inspect quota metrics.

**Mitigation / fallback / architectural alternative:** Delete/archive only owner-approved safe temp files or expand actual exhausted resource; isolate producer; alternate storage path only if authorized and compatible. Use object storage or compaction for millions of tiny objects where appropriate.

**Risks and recovery verification:** Risk deleting required state, wrong mount or exhausting metadata again. Verify inode/space and successful controlled write; add inode alarm and quota.

### OPS-04 · Linux/storage

**Question:** du command itself runs for hours; can you just kill it?

**Model answer:** **Diagnosis:** du recursively stats files; large tree, network mount or stalled disk can block. First identify target and mount via findmnt; ps -eo pid,stat,wchan:32,comm; iostat -xz 1 3 if installed. Use bounded du -x and narrow paths only on healthy local FS. Interrupt noncritical scan if interruptible; D-state wait may persist.

**Mitigation / fallback / architectural alternative:** Use filesystem/volume metrics or sampled directory inventory rather than full scan, run off peak. If storage unhealthy, stop scanning and investigate device/remote mount.

**Risks and recovery verification:** Repeated du or find on bad storage can overload it. Verify IO latency and service impact; avoid broad lsof/recursive operations on suspect mount.

### OPS-05 · Linux/storage

**Question:** Disk I/O wait rises with low CPU; application p99 explodes.

**Model answer:** **Diagnosis:** Use uptime; vmstat 1 5; iostat -xz 1 5 (sysstat); ps -eo pid,stat,wchan:32,comm; inspect kernel/storage errors and cloud volume IOPS/throughput/latency. CPU idle does not imply workload healthy. Correlate queue and DB fsync waits.

**Mitigation / fallback / architectural alternative:** Throttle batch/log writes, separate hot I/O, move eligible reads to approved replica; stabilize storage and test recovery. Alternative: provision IOPS/throughput, partition workloads, asynchronous queue/object store where valid.

**Risks and recovery verification:** Do not increase concurrency or run fsck on mounted filesystem. Verify latency/queue drain and durable transaction integrity.

### OPS-06 · Linux/resources

**Question:** load average 40 but CPU utilization 20%; what does it mean?

**Model answer:** **Diagnosis:** Linux load includes runnable and certain uninterruptible tasks, not CPU percentage. uptime, top, vmstat 1 5; ps -eo pid,stat,wchan:32,comm; inspect D tasks and IO/network waits. Compare CPU count and cgroup limits.

**Mitigation / fallback / architectural alternative:** Address actual blocked dependency/I/O; cap admission and drain offending work. Alternate: separate storage-intensive workers and bulkhead runtimes; scale only bottleneck.

**Risks and recovery verification:** Adding CPUs may not solve D-state I/O. Verify runnable/blocked counts and p95.

### OPS-07 · Linux/resources

**Question:** Server memory appears almost full; should you clear caches?

**Model answer:** **Diagnosis:** free -h; inspect available memory, swap, vmstat 1 5; top; cgroup limits and kernel OOM logs. Linux file cache is reclaimable; high used memory alone is not incident. Look for sustained swap/pressure or OOM.

**Mitigation / fallback / architectural alternative:** Cap workload concurrency, fix leak or memory limits, scale validated memory capacity; rolling restart only approved and redundant. Alternative: partition model/runtime workers, streaming processing.

**Risks and recovery verification:** Do not drop caches blindly; causes read I/O and latency. Verify available/pressure and OOM recurrence.

### OPS-08 · Linux/resources

**Question:** Process gets SIGKILL / exit 137; is it definitely out of memory?

**Model answer:** **Diagnosis:** Exit 137 commonly indicates signal 9, not proof of OOM. Check kernel journal, container state OOMKilled, cgroup memory events and orchestrator events; compare prior logs and actual limits. It may be manual termination or runtime shut down.

**Mitigation / fallback / architectural alternative:** If OOM, reduce batch/context/concurrency, fix leak and tune tested requests/limits; warm healthy replica and roll back known-good config. Alternative: smaller model, split pipeline or more memory based on measured usage.

**Risks and recovery verification:** Avoid blindly increasing limits across all pods; node memory pressure and cost. Verify no restarts and tail latency in representative load.

### OPS-09 · Linux/resources

**Question:** CPU reaches 100% and 503 increases; autoscaling doesn't help.

**Model answer:** **Diagnosis:** Use top -H, pidstat 1 5 if available, vmstat 1 5 and cgroup throttling metrics. Inspect CPU quota, hot code, lock contention, retries, downstream limits. Compare per-request CPU and concurrency.

**Mitigation / fallback / architectural alternative:** Rate limit, disable expensive optional processing, roll back regression; scale replicas only if CPU parallel and dependencies have headroom. Alternative: async batch, precompute, efficient worker pool.

**Risks and recovery verification:** Scale can worsen DB/model quota or cost; verify p95, error rate, CPU throttling and token limits.

### OPS-10 · Linux/process

**Question:** Service PID exists but health checks fail or it ignores termination.

**Model answer:** **Diagnosis:** ps -p "$PID" -o pid,stat,etime,comm; ss -ltnp with approved privileges; check readiness path and logs; inspect blocked state, deadlock, socket/backlog. PID alive not ready.

**Mitigation / fallback / architectural alternative:** Drain instance, route to healthy replica, graceful stop by owner; for D-state repair underlying IO/network; force kill only approved with consequence assessment. Alternative: supervisor, independent liveness/readiness/startup probes.

**Risks and recovery verification:** Blind kill can interrupt transaction or lose buffered data. Verify service readiness and authoritative transaction reconciliation.

### OPS-11 · Linux/process

**Question:** Too many open files, socket accept errors, or EMFILE.

**Model answer:** **Diagnosis:** Check shell ulimit -n (not proof of service limit); inspect /proc/$PID/limits and bounded count of /proc/$PID/fd; ss -s; application connection pool and leak. Distinguish per-process EMFILE vs system ENFILE.

**Mitigation / fallback / architectural alternative:** Limit admission/connection lifetime, fix descriptor leaks, gracefully rotate healthy replica. Tune service limits only after capacity review. Alternative: connection pooling, keep-alive, bounded worker concurrency.

**Risks and recovery verification:** Raising ulimit hides leak; broad lsof expensive and potentially sensitive. Verify FD count stabilizes, sockets close and throughput recovers.

### OPS-12 · Linux/process

**Question:** Permission denied even though file is chmod 777.

**Model answer:** **Diagnosis:** id; ls -ld path and parent; namei -l /approved/path on Linux; inspect ownership, ACL, SELinux/AppArmor, mount read-only, user/container identity. chmod doesn't bypass policy or parent directory traversal.

**Mitigation / fallback / architectural alternative:** Correct least-privilege identity/ACL and mount permissions with owner approval, not broad world-writable. Alternative: workload identity, separate service volume, policy-based access.

**Risks and recovery verification:** 777 may expose data; avoid disabling security controls. Test permitted and denied principals.

### OPS-13 · Network/DNS

**Question:** DNS resolves locally but fails in container/cloud VPC.

**Model answer:** **Diagnosis:** Compare getent hosts "$HOST" and dig +short "$HOST" from authorized workload; inspect resolv.conf, search domain, private DNS zone linking, CoreDNS and VPC/VNet routing. Host resolver differs from container.

**Mitigation / fallback / architectural alternative:** Restore correct private DNS and routing; approved local alternative or fail closed if residency forbids public fallback. Alternative: private endpoint and DNS IaC plus canary.

**Risks and recovery verification:** Avoid editing /etc/hosts or switching public DNS as permanent workaround; verify correct private address and TLS.

### OPS-14 · Network/DNS

**Question:** DNS resolves to old IP after deployment; should you lower TTL during outage?

**Model answer:** **Diagnosis:** dig "$HOST" A and AAAA; inspect authoritative vs recursive response and TTL, CNAME chain, resolver caching and service health; check deployment cutover timeline. Lowering TTL now cannot invalidate all cached records.

**Mitigation / fallback / architectural alternative:** Keep old endpoint healthy/drain while TTL expires if safe, route through approved stable load balancer; restore authoritative record. Alternative: planned DNS change with pre-lowered TTL and health routing.

**Risks and recovery verification:** Blind DNS flush or changing IP may break clients; verify multiple approved resolvers and healthy route.

### OPS-15 · Network/TCP

**Question:** curl returns connection refused vs timeout; what changes diagnosis?

**Model answer:** **Diagnosis:** curl --connect-timeout 5 --max-time 10 -sS -o /dev/null -w '%{http_code} %{time_connect} %{time_total}\n' "$URL"; ss -ltn; inspect endpoint/port/listener and routes/security group. Refused usually indicates reachable reject/no listener; timeout may be firewall/drop/routing or service overload. Not proof in every network.

**Mitigation / fallback / architectural alternative:** Restore listener/health or approved network rule; use authorized standby. Alternative: health-checked stable ingress and private endpoint; explicit deadlines.

**Risks and recovery verification:** Never open wide firewall/0.0.0.0/0 blindly; verify reachability from actual workload and deny unapproved paths.

### OPS-16 · Network/TLS

**Question:** TLS cert verification fails; can you use curl -k?

**Model answer:** **Diagnosis:** Check system time, host name/SNI, certificate issuer/expiry/chain using openssl s_client -connect "$HOST:443" -servername "$HOST" -showcerts </dev/null; curl -v on approved endpoint (redact). Distinguish cert name, trust store, expiry and mTLS identity.

**Mitigation / fallback / architectural alternative:** Renew/restore approved cert/trust chain; route to healthy trusted endpoint. Alternative: managed certificates and expiration alerts/rotation drills.

**Risks and recovery verification:** Do not disable TLS verification with -k in production or send tokens while troubleshooting. Verify hostname, chain, expiry and end-to-end authorized TLS.

### OPS-17 · Network/TCP

**Question:** Ping works but HTTPS service fails.

**Model answer:** **Diagnosis:** ICMP reachability doesn't validate TCP 443, TLS, HTTP route or application dependency. Use bounded curl, openssl s_client and ss; inspect LB health and network ACL; correlate app trace.

**Mitigation / fallback / architectural alternative:** Fix actual stage; use approved healthy backend. Alternative: synthetic HTTP health/canary separate from network ping.

**Risks and recovery verification:** Don't diagnose app solely from ping; verify authorized HTTPS success and expected response schema.

### OPS-18 · Network/HTTP

**Question:** Nginx/ALB/APIM 502 Bad Gateway with healthy server CPU.

**Model answer:** **Diagnosis:** Trace ingress request ID/target logs, backend connection/TLS, health, upstream protocol, response validation; compare client vs backend statuses. Bounded curl against authorized internal health endpoint if allowed.

**Mitigation / fallback / architectural alternative:** Drain bad target/revision or roll back config, restore compatible upstream; failover only healthy authorized targets. Alternative: managed ingress with health probes and separate service endpoint.

**Risks and recovery verification:** Changing proxy timeouts blindly can hide root and overload queues; verify no 502 and healthy app spans.

### OPS-19 · Network/HTTP

**Question:** 504 Gateway Timeout and model response eventually completes.

**Model answer:** **Diagnosis:** Use curl timing and traces to locate deadline (client/LB/app/model), check proxy timeouts, queue and model duration. A timeout doesn't establish upstream failed; side effect may complete.

**Mitigation / fallback / architectural alternative:** Stop automatic duplicate requests; return job/status for long task, cancel safe upstream on client abort; reconcile writes. Alternative: asynchronous job or streaming with approved duration limits.

**Risks and recovery verification:** Increasing timeout ties up connections and can violate SLO; verify bounded deadlines, duplicate-effect test.

### OPS-20 · Network/HTTP

**Question:** 401, 403 and 429 occur; what is different?

**Model answer:** **Diagnosis:** 401 typically authentication absent/invalid, 403 authorization refused, 429 throttling; provider-specific error semantics may differ. Inspect response class, credential expiry/issuer/audience (never print token), identity/resource scope, token/request quota and Retry-After.

**Mitigation / fallback / architectural alternative:** Refresh approved identity if expired; request scoped grant if legitimately needed; never bypass 403; use bounded 429 retry/admission only within deadline. Alternative: workload identity, per-tenant budgets, compatible approved fallback.

**Risks and recovery verification:** Do not treat 403 as retriable; verify negative access, least privilege and quota.

### OPS-21 · Network/HTTP

**Question:** Client retries POST after timeout; creates duplicate payment or external record.

**Model answer:** **Diagnosis:** Trace operation ID and authoritative external state; no response doesn't mean no commit. Compare idempotency key and result ledger. Detect duplicate business effect not just request IDs.

**Mitigation / fallback / architectural alternative:** Stop retry, reconcile external system; only retry proven absent and approved. Alternative: idempotent adapter + durable job/approval contract.

**Risks and recovery verification:** Blind retry/compensation can multiply or corrupt actions. Verify one committed result and UNKNOWN state handling.

### OPS-22 · Docker

**Question:** Docker build fails 'no space left'; host disk seems available.

**Model answer:** **Diagnosis:** docker system df; docker info (redact config), df -h actual Docker storage path, df -i; on Docker Desktop/Colima inspect managed VM disk quota, not only host. Build cache and volumes may consume separate image disk.

**Mitigation / fallback / architectural alternative:** Remove only identified unused cache/image with owner-approved scope; expand configured VM/volume; use external approved disk if supported. Alternative: remote build cache/CI and multi-stage images.

**Risks and recovery verification:** Do not run docker system prune -a --volumes blindly; persistent data at risk. Verify build and volumes intact.

### OPS-23 · Docker

**Question:** Container exits immediately although image built successfully.

**Model answer:** **Diagnosis:** docker ps -a; docker inspect --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}' "$CONTAINER"; docker logs --tail 100 "$CONTAINER"; check entrypoint, missing config, permissions, image architecture and dependency readiness.

**Mitigation / fallback / architectural alternative:** Restore known-good image/env through deployment procedure; fix entrypoint/config, retry in isolated environment. Alternative: startup/readiness checks and immutable release digest.

**Risks and recovery verification:** Do not paste full inspect env (secrets); blindly restart hides root. Verify stable readiness.

### OPS-24 · Docker

**Question:** Container port exposed but cannot access from host.

**Model answer:** **Diagnosis:** docker ps inspect Port mapping; docker port "$CONTAINER"; ss -ltn; check service binds 0.0.0.0 vs localhost in container and host published binding/network. EXPOSE documents port; not automatic publication.

**Mitigation / fallback / architectural alternative:** Correct approved host mapping and app bind, firewall/ingress; prefer private service route. Alternative: reverse proxy or managed container ingress.

**Risks and recovery verification:** Do not expose database/model port publicly; verify intended network only.

### OPS-25 · Kubernetes

**Question:** Pod Pending despite autoscaler and cluster nodes available.

**Model answer:** **Diagnosis:** kubectl get pods -n "$NS" -o wide; kubectl describe pod "$POD" -n "$NS"; inspect FailedScheduling events, CPU/memory/GPU requests, affinity/taints, quota/PVC availability, namespace and node pool. Pending may be unschedulable or provisioning.

**Mitigation / fallback / architectural alternative:** Correct feasible requests/placement or approved node pool/volume/quota; schedule limited workload. Alternative: separate GPU/CPU pools and quotas, managed serverless compute.

**Risks and recovery verification:** Don't lower resource requests blindly or remove isolation constraints; verify schedule and latency under load.

### OPS-26 · Kubernetes

**Question:** CrashLoopBackOff occurs after deployment; how diagnose?

**Model answer:** **Diagnosis:** kubectl describe pod; kubectl logs "$POD" -n "$NS" --previous --tail=100; check termination state, probe, config, image, dependent network and resource. Backoff is repeated restart symptom, not root cause.

**Mitigation / fallback / architectural alternative:** Pause rollout and revert known-compatible deployment after owner approval; fix probe/entrypoint/secret or memory. Alternative: canary and startup probe.

**Risks and recovery verification:** Do not delete pods repeatedly or expose secrets from logs; verify rollout health and dependencies.

### OPS-27 · Kubernetes

**Question:** ImagePullBackOff but image exists in registry.

**Model answer:** **Diagnosis:** kubectl describe pod to inspect pull error; confirm image exact digest/tag, registry name, architecture, identity/pull rights, network/private DNS, rate limit. Check deployment revision and registry audit.

**Mitigation / fallback / architectural alternative:** Restore approved image digest and scoped registry identity; use healthy cached approved revision if allowed. Alternative: replicated registry and signed artifacts, prevalidated pull.

**Risks and recovery verification:** Do not use public unrestricted registry or broad credentials. Verify digest and admission checks.

### OPS-28 · Kubernetes

**Question:** Pods Ready but Service returns 503; where look?

**Model answer:** **Diagnosis:** kubectl get svc,endpointslices -n "$NS"; kubectl describe svc "$SVC" -n "$NS"; compare selectors/labels, targetPort, endpoint readiness, ingress backend and NetworkPolicy. Probe may not test actual route.

**Mitigation / fallback / architectural alternative:** Fix selector/port or route config under change control; rollback bad service/deployment. Alternative: synthetic end-to-end health checks and canary.

**Risks and recovery verification:** Readiness isn't end-to-end correctness; verify service DNS, actual path and authorization.

### OPS-29 · Kubernetes

**Question:** HPA scales replicas but p99 still worsens.

**Model answer:** **Diagnosis:** Inspect kubectl get hpa -n "$NS"; kubectl top pods (metrics available), queue, CPU throttling, downstream DB/model quotas, load distribution and startup time. HPA may only use CPU, bottleneck external.

**Mitigation / fallback / architectural alternative:** Apply admission/breaker, queue lag/token-aware scaling, warm replicas; fix dependency capacity. Alternative: autoscale each tier separately and bulkhead per tenant.

**Risks and recovery verification:** Scaling app can exhaust DB connections/model quota. Verify actual successful throughput and tail latency.

### OPS-30 · Kubernetes

**Question:** New pod cannot resolve service DNS while other namespaces work.

**Model answer:** **Diagnosis:** kubectl get pods,svc -n "$NS"; inspect DNS config/NetworkPolicy, service namespace name, CoreDNS health via approved cluster view. Use bounded lookup from authorized diagnostic workload; do not exec into production without permission.

**Mitigation / fallback / architectural alternative:** Correct service FQDN/network policy or DNS configuration; retain healthy route; alternative: managed DNS with synthetic checks.

**Risks and recovery verification:** Do not disable network policies or indiscriminately restart CoreDNS. Verify DNS and negative isolation.

### OPS-31 · Database

**Question:** PostgreSQL 'too many clients already'; app uses LLM calls inside transactions.

**Model answer:** **Diagnosis:** Inspect pool utilization, pg_stat_activity grouped by state/wait_event_type, transaction duration and aggregate max across replicas. Model latency while holding connection causes exhaustion.

**Mitigation / fallback / architectural alternative:** Limit admission, release connections before LLM call, fix transaction scope and pool sizing; restore gradually. Alternative: separate read pool/replica, asynchronous job or PgBouncer if compatible.

**Risks and recovery verification:** Do not raise max_connections without memory assessment or terminate unknown writers. Verify pool waits and DB integrity.

### OPS-32 · Database

**Question:** Query is slow; EXPLAIN ANALYZE should always be first?

**Model answer:** **Diagnosis:** No. EXPLAIN (without ANALYZE) estimated plan doesn't execute query; EXPLAIN ANALYZE executes it, potentially costly or mutating if write. Review query plan, indexes/selectivity, locks and read replica metrics first; use authorized synthetic/read-only sample.

**Mitigation / fallback / architectural alternative:** Optimize/index with controlled rollout, cap execution and rows/bytes, use approved preaggregated table. Alternative: route analytics to warehouse or read replica.

**Risks and recovery verification:** Avoid executing untrusted model SQL or expensive production plan; verify correctness, cost and p95.

### OPS-33 · Database

**Question:** Deadlock or lock wait on business record; retry whole workflow?

**Model answer:** **Diagnosis:** Inspect pg_stat_activity and blocked/locking metadata under authorized diagnostic role; identify transactions, lock order, deadlock error vs timeout. DB may roll back transaction; external side effects outside transaction may still exist.

**Mitigation / fallback / architectural alternative:** Retry only safe idempotent DB transaction with bounded attempts; reconcile external effects separately; fix lock ordering and shorter transactions. Alternative: single owner transaction or async serialized update.

**Risks and recovery verification:** Blind workflow retry duplicates writes; verify data invariants and no recurring lock waits.

### OPS-34 · Database

**Question:** Read replica is stale; UI reads after write shows old data.

**Model answer:** **Diagnosis:** Measure replication lag/version, route read vs primary, commit timestamp and consistency contract. Replica not guaranteed immediate read-after-write.

**Mitigation / fallback / architectural alternative:** For critical read-your-writes route to authoritative primary or session/version-aware wait; return stale-labeled read only if permitted. Alternative: synchronous replication where latency/RPO justify, cache version keys.

**Risks and recovery verification:** Don't promote secondary merely for freshness or silently display stale rights. Verify read-after-write and entitlement.

### OPS-35 · Cache

**Question:** Redis latency spike with low cache hit rate; should you flush all?

**Model answer:** **Diagnosis:** Use INFO stats/memory on approved connection; inspect evictions, hot keys via scoped metrics, connection count, CPU, miss/refresh concurrency, model quota. Low hit rate may result from rollout/key mismatch or stale scope.

**Mitigation / fallback / architectural alternative:** Bypass affected cache if safe, constrain miss refresh/single-flight, target namespace invalidation; scale only if memory/CPU measured. Alternative: cache retrieved IDs, precompute, exact scoped cache.

**Risks and recovery verification:** FLUSHALL destroys shared state and triggers stampede; verify isolation, hit precision and provider load.

### OPS-36 · Distributed

**Question:** Queue message repeatedly retries and floods DLQ.

**Model answer:** **Diagnosis:** Inspect delivery attempts, oldest age, schema version, job ledger, provider error and quota. Separate transient fault from poison input/permanent auth/schema failure.

**Mitigation / fallback / architectural alternative:** Quarantine poison, cap retries and fix producer/consumer; replay only authorized affected cohort using idempotency and reconciliation. Alternative: separate queue per feed/workload and dedicated DLQ owner.

**Risks and recovery verification:** Never blind bulk redrive: duplicate effects, spend and bad schema. Verify committed counts and DLQ empty or explained.

### OPS-37 · Distributed

**Question:** Kafka/PubSub consumer lag increases although consumers scaled.

**Model answer:** **Diagnosis:** Compare partitions/key skew, available parallelism, throughput, processing vs arrival, model/DB quotas, retry and checkpoint. More consumers than useful partitions may idle; managed semantics differ.

**Mitigation / fallback / architectural alternative:** Backpressure producers, repartition safely if supported, cap retries and scale real bottleneck; priority queue. Alternative: batch, aggregate events, separate critical feed.

**Risks and recovery verification:** Changing keys/partitions can impact ordering and replay; verify per-key semantics and drain time.

### OPS-38 · Distributed

**Question:** Worker crashes after commit before ack; system says exactly once delivery.

**Model answer:** **Diagnosis:** Correlate operation key, external commit and durable ledger with delivery attempt. Delivery semantics do not cover arbitrary side effects.

**Mitigation / fallback / architectural alternative:** Skip already committed operation; reconcile uncertain commit; repair outbox/checkpoint. Alternative: transactional outbox and idempotent sink or durable workflow.

**Risks and recovery verification:** Blind replay duplicates writes and model spend. Verify one business effect after crash.

### OPS-39 · CI/CD

**Question:** GitHub Actions green, but production still uses previous model/prompt version.

**Model answer:** **Diagnosis:** Inspect workflow run commit/artifact digest, environment approvals, deployed revision/routing and active registry/prompt/index versions. Build success is not rollout success; wrong environment or cached tag possible.

**Mitigation / fallback / architectural alternative:** Pause promotion, deploy approved immutable compatible bundle using change control; verify actual runtime version and synthetic test. Alternative: signed release manifests and progressive delivery.

**Risks and recovery verification:** Do not assume green status proves quality/security; verify rollout and rollback versions.

### OPS-40 · CI/CD

**Question:** Infrastructure change deployed but application private endpoint fails.

**Model answer:** **Diagnosis:** Inspect IaC plan/diff and approved remote state, cloud activity audit, DNS/endpoint routes, resource identity and service readiness. Check drift vs intended environment.

**Mitigation / fallback / architectural alternative:** Pause rollout, revert compatible network/config change or repair approved DNS; no public bypass. Alternative: preflight private connectivity/policy tests and staged IaC.

**Risks and recovery verification:** Blind terraform destroy/apply is destructive; review state locks, diff and owner approval. Verify private-only route and negative checks.

### OPS-41 · CI/CD

**Question:** Deployment secret expired; someone suggests printing credentials to debug.

**Model answer:** **Diagnosis:** Inspect secret reference/version, workload identity and expiration metadata, error class and scopes; never output secret values. Check deployment identity federation trust and audit.

**Mitigation / fallback / architectural alternative:** Rotate/reissue through approved secret owner, prefer short-lived OIDC identity; rollback safe route as needed. Alternative: managed identity/workload federation.

**Risks and recovery verification:** Debug logs may leak secret; revoke exposed credential and review access. Verify scoped identity succeeds and unauthorized principal denied.

### OPS-42 · CI/CD

**Question:** Canary p95 healthy but quality and access-denial tests regress.

**Model answer:** **Diagnosis:** Inspect release bundle, evaluation by task/tenant, schema/authorization, model/prompt/index versions and canary sample. Latency alone not release criterion.

**Mitigation / fallback / architectural alternative:** Stop rollout; rollback complete compatible bundle and fix failed hard gate. Alternative: offline holdout + shadow without writes + canary with explicit quality/security gates.

**Risks and recovery verification:** Don't promote merely because average accuracy improved; verify negative authorization and independent evaluation.

### OPS-43 · GenAI/API

**Question:** 429 with many app replicas and SDK automatic retries enabled.

**Model answer:** **Diagnosis:** Plot unique requests vs provider attempts; check model/region input and output TPM/RPM, quotas, per-tenant traffic and Retry-After. SDK retries may multiply upstream retries.

**Mitigation / fallback / architectural alternative:** One retry owner, global deadline/attempt budget, adaptive concurrency, fair admission and breaker; approved compatible fallback or queue/abstain. Alternative: reserved capacity, smaller model, caching or batching for eligible work.

**Risks and recovery verification:** Autoscale app alone increases provider pressure. Verify attempts bounded and throughput/token cost.

### OPS-44 · GenAI/API

**Question:** Provider returns 200 but malformed structured output or unsupported citation.

**Model answer:** **Diagnosis:** Trace model/prompt/schema/retrieved evidence versions; deterministic JSON/schema and citation validation, gold set. HTTP 200 is not semantic success.

**Mitigation / fallback / architectural alternative:** Reject/abstain, limited safe regeneration only within budget, known compatible model or deterministic template. Alternative: constrained structured output, read-only factual retrieval.

**Risks and recovery verification:** Do not execute malformed tool args or fabricate evidence; verify validator and groundedness.

### OPS-45 · GenAI/retrieval

**Question:** RAG returns another tenant's document after index migration.

**Model answer:** **Diagnosis:** Inspect authenticated scope, current entitlement, source/index generations, filter and cache key, canary negative test. Quantify actual exposed scope without raw sensitive logs.

**Mitigation / fallback / architectural alternative:** Disable affected retrieval/cache generation, deny stale scope, involve security/privacy, reconcile and rebuild authorized index. Alternative: isolated tenant index or authoritative access gate on each query.

**Risks and recovery verification:** Never restore stale index if permissions changed, and don't assert breach status from alert alone. Verify denied identities and deletion propagation.

### OPS-46 · GenAI/model

**Question:** Self-hosted vLLM GPU OOM after long prompt spike.

**Model answer:** **Diagnosis:** Inspect pod/runtime logs/events, GPU VRAM, request context, batch/KV cache, queue and model artifact/version; distinguish host OOM from GPU allocation failure.

**Mitigation / fallback / architectural alternative:** Admit bounded context and batch, drain bad replica, warm healthy capacity; quantized/smaller verified model or approved managed route if policy allows. Alternative: token-aware scheduler and separate long/short queues.

**Risks and recovery verification:** Weights size alone not VRAM sizing; verify p95 TTFT and quality on real length distribution.

### OPS-47 · GenAI/agent

**Question:** Agent repeatedly calls same tool and token cost explodes.

**Model answer:** **Diagnosis:** Trace plan version, step IDs, repeated query/hash, evidence delta, global budget and tool scope. Determine whether side effects happened.

**Mitigation / fallback / architectural alternative:** Kill affected run safely, block further tool calls and reconcile effects; return verified partial or abstain. Alternative: deterministic FSM, fixed retrieval workflow and bounded planner.

**Risks and recovery verification:** Unbounded retries/loops can consume time and external effects. Verify terminal conditions and budget cap.

### OPS-48 · GenAI/safety

**Question:** Model suggests running unregistered shell command to fix production issue.

**Model answer:** **Diagnosis:** Check registered tool contract, execution scope, identity and explicit authorization; output is untrusted proposal. No arbitrary privileged command; inspect safe diagnostic methods.

**Mitigation / fallback / architectural alternative:** Deny unregistered action, use approved read-only adapter and human approval for exact changes. Alternative: runbook-backed constrained operations rather than autonomous execution.

**Risks and recovery verification:** Prompt injection can create side effects/exfiltration; verify egress/permission boundary and audit.

### OPS-49 · Governance

**Question:** Evidence collector down, regulated decision request still arrives.

**Model answer:** **Diagnosis:** Compare local run/evidence ledger, collector lag, bounded buffer and policy; establish whether action requires evidence prior to commit.

**Mitigation / fallback / architectural alternative:** Buffer locally only if lawful/approved and complete; otherwise pause evidence-critical action, restore/reconcile idempotent evidence. Alternative: synchronous durable evidence gate or independent local assurance cell.

**Risks and recovery verification:** Availability cannot override audit/authorization requirement. Verify evidence completeness and no fabricated logs.

### OPS-50 · Governance

**Question:** A secret or PII appears in debug logs; just delete logs?

**Model answer:** **Diagnosis:** Restrict access immediately, identify source/recipients/scope, avoid further disclosure, preserve authorized incident evidence. Involve security/privacy owner; rotate exposed credentials if needed. Assess applicable retention and reporting duties.

**Mitigation / fallback / architectural alternative:** Disable unsafe logger, redact allowlisted schema, handle deletion/retention under approved policy; verify all sinks/derived copies. Alternative: minimal business records, hashes where appropriate (not automatically anonymous).

**Risks and recovery verification:** Blind deletion can destroy evidence or violate retention; do not assume legal reportability; verify redaction and access controls.

## Scalability and robustness (20 Q&A)

### NFR-01 · Scalability

**Question:** How do you size replicas for 250 RPS, 0.8 s mean service time, 25 in-flight slots/replica and target 60% utilization?

**Model answer:** Little's Law gives 200 concurrent requests; effective slots=15/replica, ceil(200/15)=14 replicas at steady state. Add headroom for bursts, zone loss, tail latency, startup and actual CPU/IO. If model quota only supports 150 RPS, 14 replicas cannot deliver 250; cap at dependency limit, request quota or redesign. Load test realistic token/length distribution and p95/p99.

### NFR-02 · Scalability

**Question:** Scale from 1k to 10k simultaneous users; is user count capacity?

**Model answer:** No. Distinguish active concurrency, arrival rate, burst distribution, request duration, think time, streaming connections, fanout and model token rate. Build workload classes and peak scenarios; derive per-tier QPS/TPM, queue age, DB connections, bytes and compute. Measure bottleneck at each load step. Horizontal scaling for stateless, partition/state strategy for durable data; admission and fairness.

### NFR-03 · Scalability

**Question:** Mean latency 0.5s, p99 latency 9s; average CPU 40%. What does an expert do?

**Model answer:** Inspect latency distribution by route, tenant, payload/context size, cold starts, queue wait, DB pool, model throttling, retries and cross-zone network. Use critical-path traces, not mean CPU. Tail may be slow dependency or hot partition. Bulkhead, cap work size, cache safe reads, allocate deadlines, warm pool; verify p99 and correctness. Do not use avg as tail target.

### NFR-04 · Throughput

**Question:** Model provider offers 3M input TPM and 1M output TPM; requests use 2 calls × (1,000 input+500 output). Max RPS before overhead?

**Model answer:** Input bound 3M/(60×2×1,000)=25 RPS; output bound 1M/(60×2×500)=16.67 RPS. Smaller bound ≈16.7 RPS; RPM, concurrency, model limits and retries also matter. For 70% target headroom roughly 11.7 RPS if everything else fits. Admission based on estimated then actual token budgets; approved smaller/queued alternative.

### NFR-05 · Scalability

**Question:** At 500 RPS each app replica holds max 20 DB connections, 40 replicas. DB max 300. What is wrong?

**Model answer:** Potential 800 aggregate connections; per-replica tuning alone inconsistent with global DB budget, reserve admin/maintenance capacity. Set bounded pool/token admission with aggregate target, release before LLM calls, analyze query throughput/locks and pool wait. Scale read replicas or separate retrieval pool only if consistency requirement permits. Test failover and rollout doubling replicas.

### NFR-06 · Queueing

**Question:** 100k backlog, service 400/s arrivals 350/s. Drain time and if arrival bursts to 500/s?

**Model answer:** Net 50/s →2,000s≈33.3 min. At 500/s arrivals exceed service by 100/s; backlog grows. Use oldest age and forecast, reduce/shape arrivals, handle deadline/priority, scale processing only if model/DB quota. Queue absorbs burst, not infinite capacity. Use batch, summary aggregation or reject optional requests.

### NFR-07 · Reliability

**Question:** Target 99.9% time availability over 30 days and 20M eligible requests. How describe error budgets?

**Model answer:** 99.9% time availability permits 43.2 minutes downtime; request-based 99.9% permits 20,000 failed eligible requests (if defined). These aren't equivalent under variable load. Define success includes critical schema/evidence/authorization, time window and exclusions. Monitor burn, rollouts and dependent errors; don't hide failure in status 200.

### NFR-08 · Reliability

**Question:** Five mandatory serial dependencies each 99.99% independent; what is theoretical availability?

**Model answer:** 0.9999^5≈99.9500%. Independence is idealized; shared IAM/network/region can correlate failures. Measure real end-to-end SLI, allocate error budget; use optional branches, safe cache/degrade and independent cells. Vendor SLA isn't application availability guarantee.

### NFR-09 · Resilience

**Question:** Difference between reliability, robustness, resilience, HA and DR?

**Model answer:** Reliability: correct service over time against defined conditions. Robustness: tolerates variations/malformed inputs and resource limits without unsafe outcomes. Resilience: withstands/recover from failures, degrades safely. HA: continuity across predictable component/zone faults; DR: recovery after larger disaster with RTO/RPO. Test each separately: load/adversarial inputs, component fault, failover and timed restore.

### NFR-10 · Retry strategy

**Question:** 3 layers each retry 3 attempts, 100 original requests; worst-case downstream attempts?

**Model answer:** 3^3=27 per request, 2,700 attempts if every path exhausts, ignoring concurrency/time constraints. Adopt one retry owner, propagate total attempt/token/deadline, classify transient errors, exponential backoff with jitter and Retry-After. Never retry ambiguous side effects. Circuit breaker and admission reduce amplification. Verify chaos experiment.

### NFR-11 · Circuit breaker

**Question:** When is fallback worse than fail-fast?

**Model answer:** Fallback can violate data residency, authorization, capability/schema/quality, cost budgets or suffer correlated shared outage. Use allowlisted compatible fallback with independent capacity, health and conformance; limit half-open probes; fail closed/queue/abstain when no safe alternative. Test primary failure plus denied fallback and standby quota.

### NFR-12 · Cache

**Question:** How handle cache stampede with 10k requests/s to popular key?

**Model answer:** Scope key by tenant/rights/version; single-flight refresh and bounded locks with timeout, expiry jitter, backpressure, precompute approved low-risk values. Stale-while-revalidate only if freshness and current authorization allow; never stale after revocation. Compare exact vs semantic vs prefix caching; test cold start and false hit. Track provider miss load.

### NFR-13 · Data scale

**Question:** How shard graph or vector search for 100M chunks and tenant skew?

**Model answer:** Partition on tenant/domain/region consent and query locality; avoid hot partitions using measured distribution, use replication for read throughput if supported, sharding/ANN tradeoffs recall and latency. Benchmark real filters, index memory, build and rebalance cost. Keep authoritative source version; isolated high-risk tenants, hot cohort separate. Graph traversals across shard costly; bounded hops, local adjacency or scoped federation. Reconcile deletion and ACL.

### NFR-14 · Consistency

**Question:** Can eventual consistency be robust for revocation/deletion?

**Model answer:** Only if authorization check remains current and stale data cannot be exposed. Deny old namespace/index generation immediately when entitlement not valid, then async tombstone/reconciliation with explicit SLA. Distinguish stale noncritical facts vs security state. Test read-after-write where required; choose authoritative read or synchronous transaction if invariant demands.

### NFR-15 · Failover

**Question:** Active-active across zones or regions with shared database; is app fault-tolerant?

**Model answer:** Compute replicas alone do not solve DB/network/model/identity single points. Map dependency failure domains, replication and writer fence; escalate if RPO not met. Local cell isolation, safe degraded read, tested backup/restore, approved standby endpoint capacity and residency. Test zone and regional loss with concurrent writes and identity outage.

### NFR-16 · Robustness

**Question:** How test robustness beyond high load?

**Model answer:** Adversarial and malformed inputs, huge contexts/files, out-of-order events, stale ACL, invalid schema, poisoned docs/tool output, dependency 429/5xx, delayed/partial streams, expired credentials, worker crash after commit, network partition and restore. Specify invariants: no unauthorized effect, bounded budgets, no duplicate committed result, truthful partial/abstention and evidence completeness. Test isolation not just endpoint uptime.

### NFR-17 · Observability

**Question:** What 4 golden signals and AI-specific additions?

**Model answer:** Latency, traffic, errors and saturation form useful operational axes; also TTFT, tokens/sec and cost, token quotas/attempts, queue age, model version, schema/grounding, citation recall, policy deny/negative tests, cache precision/ACL freshness, evidence completeness and per-tenant metrics. Use traces with correlation and redacted metadata, no indiscriminate prompt logging.

### NFR-18 · Optimization

**Question:** How compare cost of alternative architectures without falling for cheaper tokens?

**Model answer:** Cost per successful verified business task = provider calls including retries + compute + retrieval/indexing + cache/DB/storage + networking/egress + telemetry + ops. Model quality changes retry, fallback and review rate; include reserved capacity utilization and per-tenant attribution. Benchmark common and worst cases, sensitivity to volume/hit rate; use actual cloud pricing/quotas by region at review, no generic hardcoded rates.

### NFR-19 · Deployment

**Question:** Rolling deployment doubles transient replicas and token consumption/DB pool. How design safe release?

**Model answer:** Budget surge/unavailability, reserve healthy capacity, cap new replica pools, canary approved tenant cohort or shadow without external writes; validate model/prompt/tool/index compatibility. Monitor latency, quality, safety and cost; roll back complete compatible bundle. Test provider capacity and data migration before scale-out.

### NFR-20 · Large design

**Question:** A 10× burst plus primary model outage plus stale index rights occurs simultaneously. Give priority order.

**Model answer:** Contain privacy/security first: deny stale rights, disable unsafe index/cache; breaker primary and only approved compatible fallback; protect capacity with admission, per-tenant fairness, queue/degrade optional traffic with explicit coverage or abstain. Reconcile jobs and actual effects, restore authorized source/index and test negative access, then gradual traffic. Do not trade security for uptime; multi-cell isolation and DR/test design before incident.

## Framework and governance (15 Q&A)

### GOV-01 · TOGAF

**Question:** Sponsor says architecture completed because a cloud diagram exists. What deliverables are missing?

**Model answer:** A diagram is a viewpoint, not complete enterprise architecture. Use ADM: preliminary principles/ownership; A vision/stakeholders/outcomes; B business process/capabilities; C data/application contracts and lineage; D technology/security/NFR; E/F candidate alternatives, work packages/migration; G implementation governance evidence/tests and exception process; H lifecycle/change. Requirements management traces requirement→component→acceptance evidence. Record baseline, target, gap and ADR; review change triggers.

### GOV-02 · TOGAF

**Question:** A business wants new agent every day, platform team says no. What governance compromise?

**Model answer:** Separate stable typed capabilities from approved business intents, versioned registry and reusable architecture building blocks. Establish change lanes by risk: low-risk prompt changes with bounded evaluation, new tool/data access via architecture/security review, material change requires updated risk/ADR. Use design authority and exceptions with owner/expiry; don't confuse speed with approval bypass.

### GOV-03 · NIST AI RMF

**Question:** An LLM response passes quality eval but discloses a previously revoked source. Map the four functions.

**Model answer:** Govern assigns risk owner, policy and escalation; Map identifies use, affected users and data/ACL threat; Measure verifies negative access, revocation time, scope and evidence; Manage contains unsafe index/cache, reconciles source/tombstones, restores after tests, tracks residual risk. Quality metric passing cannot override authority; measure privacy and safety separately. AI RMF is voluntary risk framework, not certification.

### GOV-04 · NIST incident response

**Question:** One provider API outage triggers cascade; security team suspects malicious traffic but evidence incomplete. How apply NIST SP 800-61r3/CSF?

**Model answer:** Prepare inventory/SLO/identity and runbooks under governance; detect anomalies and classify observed impact, collect minimal evidence; respond with smallest containment (admission, breaker, scoped block) while evaluating adversarial hypothesis; recover authorized path, validate integrity/availability and reconcile effects; improve tests/architecture. Don't label incident adversarial without evidence, preserve timeline and assess legal reporting separately.

### GOV-05 · OWASP LLM risks

**Question:** What is difference between prompt injection, improper output handling and excessive agency in same exploit chain?

**Model answer:** Injection manipulates model via untrusted instruction; improper output handling lets generated payload reach parser/SQL/HTML/shell without validation; excessive agency gives tool access beyond needed capability. Controls: treat content as evidence; deterministic schema/escaping, typed adapters, allowed destinations and least privilege, approvals for exact actions. Break chain at each boundary, test denial, and log redacted proof. Safety prompt alone insufficient.

### GOV-06 · OWASP agentic/API security

**Question:** A privileged specialist accepts an authenticated agent call but ignores end-user permissions. What is the vulnerability and control?

**Model answer:** Confused deputy/excessive delegation; authentication doesn't authorize resource or action. Bind delegated identity/audience/scope/tenant, local reauthorization, registry-pinned capability and typed arguments, limited hops/time. Test forged tenant and wrong scope. Map to relevant current OWASP agent/API risks (e.g., broken authorization) and verify exact edition.

### GOV-07 · MITRE ATLAS

**Question:** How convert adversary matrix into engineering controls without inventing technique IDs?

**Model answer:** Define assets/trust boundaries and plausible attack behavior; look up current ATLAS tactic/technique and document exact ID/date, prerequisites, control, synthetic test and evidence. Prioritize by likelihood/impact and data/tool exposure, use safe authorized lab. Matrix is threat-informed behavior taxonomy, not automatic control implementation or certification. Killswitch/identity/egress and detection independently verified.

### GOV-08 · GDPR

**Question:** Business says GDPR prohibits all raw conversations. Is that universally true and what architecture choose?

**Model answer:** No blanket prohibition; assess controller/processor, lawful basis, purpose, minimization, transparency, retention, rights, special categories, transfer and security where applicable. Adopt minimal business record when purpose permits; ephemeral session context, approved retention, redaction and access. Raw logs/embeddings/hashes can remain personal data. Document DPIA applicability and legal decision, support correction/deletion and derived-store reconciliation. Counsel decides lawful processing.

### GOV-09 · GDPR

**Question:** A user deletes data but immutable backup/audit log contains it. How approach architecture?

**Model answer:** Distinguish source, derived data and necessary evidence; stop serving revoked data immediately, propagate tombstone and verify all active stores. Apply lawful retention/legal hold exceptions only with documented owner/privacy review; prevent restore from resurrecting revoked content; ensure restricted access and expiry. Do not indiscriminately erase required audit evidence or store forever. Review actual legal obligations and policy.

### GOV-10 · EU AI Act

**Question:** Does every GenAI chatbot count as high-risk, and does adding guardrail make it compliant?

**Model answer:** No. Determine intended purpose, territorial scope and actor (provider/deployer/GPAI etc.), prohibited practices and high-risk classification under current text/annexes, transparency and applicable dates/changes. Applicable high-risk duties may involve risk management, data governance, docs, logging, human oversight, accuracy/robustness/security, post-market obligations; guardrail is only one control. Legal classification and independent evidence needed; no automatic certification.

### GOV-11 · ISO

**Question:** Contrast ISO/IEC 42001, 23894, 27001 and 27701 from engineering lens.

**Model answer:** 42001 AI management system governance and lifecycle; 23894 AI risk guidance; 27001 information security management system; 27701 privacy information management. Align owners, risk treatment, documented controls and review; implement evidence gates, secure lifecycle, privacy rights and recovery. Standards differ in purpose and normative requirements; consult authorized current texts, don't claim conformance based on generic mapping.

### GOV-12 · DPDP and transfers

**Question:** India and EU customer data in same multi-cloud app; can normal failover transfer both to cheapest model?

**Model answer:** No automatic permission. Identify data classification, applicable Indian DPDP Act/rules, GDPR transfer and other sector/contract restrictions, actor/processing purpose, region and subprocessors with counsel. Enforce approved route/data residency in gateway and local cells; model outage cannot permit prohibited transfer. Use approved compatible local model or queue/abstain. Record decision/region/version and test negative fallback.

### GOV-13 · Assurance architecture

**Question:** How distinguish evidence, observability and provenance debt?

**Model answer:** Telemetry helps operations; evidence proves specific decisions/controls with versioned trace, authorization, outcome and test reference; provenance links outputs to source/model/policy. Missing lineage accumulates uncertainty and investigation cost. Record purpose-limited fields with stable IDs, completeness check and retention, independent access; do not log unnecessary raw prompts or fake evidence. If evidence mandatory, block action when unavailable.

### GOV-14 · Incident and regulatory risk

**Question:** An ACL canary fails in production; how decide if reportable breach?

**Model answer:** Contain affected scope and preserve minimal evidence immediately, determine actual data/access recipients, time, sensitivity, user impact, role/jurisdiction and notification criteria with privacy/legal owner. Alert is not proof of exposure nor proof of reportability. Escalate promptly according to approved procedures and current applicable deadlines; document decisions and mitigation. Recover only after negative tests and state reconciliation.

### GOV-15 · Architecture gap analysis

**Question:** Board wants 99.99%, 10× scale, zero hallucinations, no raw logs, lowest cost and unrestricted cross-cloud fallback. How challenge requirements?

**Model answer:** Convert vague targets into measurable eligible success, p95/p99, quality/grounding, cost per verified task, quota and region constraints with risk appetite. Zero hallucinations cannot be guaranteed by generative model; enforce verified evidence/abstention for critical tasks. Minimal evidence may satisfy purpose, not no audit. Compare alternatives and failure domains, quantify cost/reliability trade-offs, define exclusions and owner signoff. No unrestricted fallback under privacy/security. Record ADR gaps and tests.

