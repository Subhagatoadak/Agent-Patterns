# Scalability, robustness, resilience and NFR mastery

[Course index](README.md) · [Capacity engineering guide](../operations/CAPACITY.md) · [Cloud differences](../operations/CLOUD-DIFFERENCES.md)

## Architecture quality attributes and tips

| Attribute | Design tactic / practical trick | What to measure or test |
|---|---|---|
| Scalability | Find real bottleneck; stateless scale-out, shard state when justified; per-dependency and tenant budgets | Successful throughput, CPU/IO, token quotas, DB pool, queues and tail latency |
| Performance | Bound critical path and work size; parallelize independent branches; cache only eligible scope | p50/p95/p99, TTFT, tokens/sec, candidate count, tail and cancellation |
| Robustness | Validate malformed/oversized/untrusted input, schema and authorization; fail safe | Negative tests, invalid input, stale permission, evidence and invariant violations |
| Reliability | Define eligible success and error budget; bounded retries, breakers, bulkheads | Availability, error-budget burn, dependency health, quality pass rate |
| Resilience | Fault-isolated cells, safe degradation and approved fallback; test correlated failures | Failure blast radius, recovery time, partial result correctness |
| High availability | Redundant failure domains including state, DNS, IAM and model dependencies | Zone loss, health checks, real capability and data continuity |
| Disaster recovery | Backups independent of replication; writer fencing and approved region | Timed restore, measured RTO and RPO, consistency/ACL, standby capacity |
| Security/privacy | Least privilege workload identity, local authorization, scope cache/index, egress | Cross-tenant deny, data leakage prevention, retention/deletion and review |
| Maintainability | Typed contracts, versioned manifest, progressive deployment, rollback | Change failure, schema compatibility, recovery, ownership and evidence |
| Cost efficiency | Cost per verified successful business task, not just token unit price | Total provider calls, retries, storage/index, network, operations and attribution |

### Core formulas (assumptions: stable workload, consistent units)

- Average in-flight = arrival rate × mean time in system; not tail concurrency or burst guarantee.
- Per-model input/output TPM = requests/s × 60 × calls/request × respective tokens/call; include retry/fallback distribution, quota and headroom independently.
- Approximate replicas = ceil(in-flight / (per-replica effective concurrency × utilization target)); test CPU/memory/IO and downstream dependency limits.
- Queue drain = backlog / (committed service rate − arrivals) only when difference is positive.
- Serial latency critical path = sum of measured stage durations; parallel path ≈ slowest required branch plus overhead, not independent p95 addition.
- Raw vector memory = records × dimensions × bytes/element; include index/metadata/replicas; measure actual engine.
- Model raw weight memory = parameters × bytes per parameter; actual runtime needs activations, KV cache, overhead and hardware/runtime compatibility.
- Availability of independent required components in series = product of probabilities, not a proof for correlated failures.
- Cost per successful verified task = all allocated costs / number of eligible verified successes; model pricing and quotas differ dynamically.

### Production-grade checklist

- Model workload by traffic class and burst, data/query/key skew, context length, tool fanout and write risk.
- Map failure domains and upstream/downstream blast radius; distinguish domain cells and shared control plane.
- Set total deadline, global retry budget, retryable error classification, circuit breakers, per-tenant admission and fairness.
- Define safe fallback conditions: authorization, schema/capability, region, quality, quota, cost, deadline and independent health. If not met, fail closed, queue or disclose valid partial coverage.
- Write thresholds and tests before release. Include latency, throughput, semantic quality, security/privacy and evidence; avoid claiming guarantees without measurements.

## Worked NFR and senior interview scenarios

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

## Reference material

Read [Google Cloud Well-Architected](https://docs.cloud.google.com/architecture/framework), [AWS Well-Architected](https://aws.amazon.com/architecture/well-architected/), [Azure Well-Architected](https://learn.microsoft.com/en-us/azure/well-architected/), [Google SRE books](https://sre.google/books/), [Release It!](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) and [course bibliography](BIBLIOGRAPHY.md). Cloud providers differ in concrete metrics, resource modes, quota, billing and regional support; apply the same evaluation rubric to all.
