# Capacity planning and NFR engineering

[Knowledge bank](../README.md)

All numbers below are hypothetical planning exercises, not vendor quotas, pricing or measured benchmark results. Collect workload distributions, then measure with representative model/provider/region.

## Core formulas

| Quantity | Formula / guidance |
|---|---|
| Requests per second | daily requests / active seconds; separately estimate burst and peak distribution |
| Concurrent in-flight requests | arrival rate (requests/s) × mean time in system (sec), Little's Law under stable conditions |
| Input/output token throughput | req/s × tokens/request × 60; compute separately, multiply by expected model calls/retries |
| Target workers | ceil(peak RPS × mean service seconds / (per-worker concurrency × target utilization)); validate CPU/network |
| Queue drain time | backlog / (processing rate − incoming rate), assuming stable positive net capacity |
| Workflow critical path | sequential stage latencies summed; parallel stage completion = slowest branch + dispatch/merge overhead |
| Cache effective latency | hit rate × hit latency + miss rate × miss latency; p95/p99 require distribution, not weighted percentile |
| Embedding raw storage | chunks × dimensions × bytes/element; add metadata, ANN index amplification and replication |
| Storage growth | events/day × average bytes × retention days × replication/overhead |
| Availability | independent serial dependencies multiply; correlated outages and redundancy require modeling |
| Cost | sum(input/output/cached token usage × applicable rate) + compute + data stores + network + logs + operations |
| GPU weight memory | parameters × bytes per parameter (lower bound); add activation, KV cache, runtime, fragmentation, replicas |

## Worked examples

**Online assistant:** 60 req/s, mean completion 3 sec, 2 model calls per request, input 1,500 and output 500 tokens/call. In-flight requests ≈180; input TPM = 10,800,000, output TPM = 3,600,000 before retries. At 20 concurrent requests/replica and 70% target utilization: ceil(180/14)=13 replicas as a starting point; model quota may dominate. TTFT and total time are separate SLOs. Actual streaming duration, traffic bursts and compute profiles determine capacity.

**Async event pipeline:** backlog 40,000 events, arrivals 80/s and processing 120/s. Drain = 40,000 / 40 = 1,000s (~16.7 min). If throughput drops to 75/s, queue grows; increasing retries without capacity worsens incident. Set alerts on oldest age, not just depth. Bound attempts and prioritize critical traffic.

**Vector index:** 5 million chunks × 1,536 dim × 4 bytes = 30.72 GB decimal raw vectors. At 2x illustrative index/metadata overhead and 2 copies = 122.88 GB estimate, not a product-sizing guarantee. Validate actual engine memory/storage, HNSW or other ANN parameters, QPS and recall trade-offs.

**Cache:** 60% verified hit, 40ms hit, 1.2s miss, mean estimate 0.504s. A false hit can be more expensive than a miss; measure precision and freshness. Semantically similar prompts from distinct tenants must never reuse unauthorized results.

**GPU:** 7B parameters × 2 bytes ≈14 GB decimal raw weights; 4-bit raw lower bound ≈3.5 GB, excluding runtime, quantization metadata, activations/KV cache, precision buffers and fragmentation. Measure context and batch profile first; model architecture, quantization and parallelism change actual memory.

## SLO worksheet

| Metric | Example target (illustrative) | Measurement |
|---|---|---|
| Online latency | p95 < 4 s total; TTFT < 1.5 s | Client + correlated service traces |
| Availability | 99.9% successful eligible requests over 30 days | Define success, exclusion, dependency contract |
| Async freshness | 99% processed within agreed time | Producer timestamp → committed result |
| Groundedness | Threshold set from labeled gold set | Evaluate with citation checker / human sample |
| Retrieval | Recall@k / precision / nDCG target | Representative labeled queries and ACL tests |
| Privacy/security | No cross-tenant result in regression suite | Negative access tests, synthetic canaries |
| DR | RTO/RPO specified per authoritative store | Failover and backup restore exercises |
| Cost | Spend per successful task cap | Token + compute + retrieval + retry accounting |

99.9% over 30 days allows ~43.2 minutes downtime if using time-based availability, but request-based SLO error budgets count failed eligible requests, not minutes. Establish burn-rate alerts, retry budgets, deadline budgets, model output cap, tenant rate and circuit-breaker thresholds. Track per-dependency p99 and critical path, not only average latency.
