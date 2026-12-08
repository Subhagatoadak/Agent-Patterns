# Practical error, command and incident interview handbook

[Course index](README.md) · [Cloud diagnostic command recipes](../incidents/CLOUD-DIAGNOSTICS.md) · [Incident bank](../incidents/README.md)

**50 scenario-based troubleshooting questions:** Linux, storage, processes, networking, HTTP/TLS, Docker, Kubernetes, databases, cache, distributed systems, CI/CD, AI and governance.

## Safety and diagnostic method

- Use an **authorized read-only diagnostic identity**, current shell/environment, exact host/cluster/namespace/project/account/subscription, and scoped commands. The commands below are examples for Linux and typical CLIs; GNU/Linux, macOS/BSD and Windows command options differ. Verify installed version and help first. Some tools (dig, sysstat, lsof, kubectl) require installation/permissions. Managed cloud services may not expose host shell; use equivalent metrics, diagnostics and audit interfaces on GCP, AWS and Azure.
- Start with symptoms, timestamp and blast radius; differentiate client, ingress, app, dependency, data and control plane. Look at latency distribution, health, logs/metrics/traces, source-of-truth and recent changes. Never use random destructive commands as a first response.
- Contain the smallest affected scope; choose authorized fallback, fail-fast, queue or safe partial mode. If external write outcome unknown, reconcile, never blind retry. Escalate security/privacy risk and preserve minimal approved evidence.
- **Mitigation** reduces immediate damage; **fallback** is an approved alternate/degraded execution path; **alternative** is a structural design choice to prevent recurrence. They are not the same. Never use unsafe fallback to bypass data residency or authorization.
- Verify recovery: relevant SLI, data/transaction integrity, negative authorization and quality tests, capacity and owner signoff. No real production actions were executed from this course.

## Quick command triage (read-only examples)

```bash
# Linux: isolate an unresponsive mount without walking every filesystem.
# GNU df -hd is usually invalid (-d); confirm actual OS and command.
cat /proc/self/mountinfo
findmnt -rn -o TARGET,SOURCE,FSTYPE,OPTIONS
timeout 5s df -h /
timeout 5s df -l -h
ps -eo pid,stat,wchan:32,comm
# timeout may not immediately interrupt uninterruptible kernel I/O.

# Host pressure (optional sysstat tools)
uptime
free -h
vmstat 1 5
iostat -xz 1 3

# Approved network endpoint only; no credential output.
dig +short "$APPROVED_HOST"
curl --connect-timeout 5 --max-time 10 -sS -o /dev/null \\
  -w '%{http_code} %{time_connect} %{time_total}\\n' "$APPROVED_URL"

# Container / cluster context
 docker system df
 kubectl config current-context
 kubectl get pods -n "$NS" -o wide
 kubectl get events -n "$NS" --sort-by=.lastTimestamp
```

Do not blindly execute reboot, force/lazy unmount, disk repair on mounted filesystems, Docker volume prune, redis flush, production DB DDL, broad IAM changes or forced failover. Use owner-reviewed runbook and verify data effects.

## Linux/storage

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

## Linux/resources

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

## Linux/process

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

## Network/DNS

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

## Network/TCP

### OPS-15 · Network/TCP

**Question:** curl returns connection refused vs timeout; what changes diagnosis?

**Model answer:** **Diagnosis:** curl --connect-timeout 5 --max-time 10 -sS -o /dev/null -w '%{http_code} %{time_connect} %{time_total}\n' "$URL"; ss -ltn; inspect endpoint/port/listener and routes/security group. Refused usually indicates reachable reject/no listener; timeout may be firewall/drop/routing or service overload. Not proof in every network.

**Mitigation / fallback / architectural alternative:** Restore listener/health or approved network rule; use authorized standby. Alternative: health-checked stable ingress and private endpoint; explicit deadlines.

**Risks and recovery verification:** Never open wide firewall/0.0.0.0/0 blindly; verify reachability from actual workload and deny unapproved paths.

## Network/TLS

### OPS-16 · Network/TLS

**Question:** TLS cert verification fails; can you use curl -k?

**Model answer:** **Diagnosis:** Check system time, host name/SNI, certificate issuer/expiry/chain using openssl s_client -connect "$HOST:443" -servername "$HOST" -showcerts </dev/null; curl -v on approved endpoint (redact). Distinguish cert name, trust store, expiry and mTLS identity.

**Mitigation / fallback / architectural alternative:** Renew/restore approved cert/trust chain; route to healthy trusted endpoint. Alternative: managed certificates and expiration alerts/rotation drills.

**Risks and recovery verification:** Do not disable TLS verification with -k in production or send tokens while troubleshooting. Verify hostname, chain, expiry and end-to-end authorized TLS.

## Network/TCP

### OPS-17 · Network/TCP

**Question:** Ping works but HTTPS service fails.

**Model answer:** **Diagnosis:** ICMP reachability doesn't validate TCP 443, TLS, HTTP route or application dependency. Use bounded curl, openssl s_client and ss; inspect LB health and network ACL; correlate app trace.

**Mitigation / fallback / architectural alternative:** Fix actual stage; use approved healthy backend. Alternative: synthetic HTTP health/canary separate from network ping.

**Risks and recovery verification:** Don't diagnose app solely from ping; verify authorized HTTPS success and expected response schema.

## Network/HTTP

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

## Docker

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

## Kubernetes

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

## Database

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

## Cache

### OPS-35 · Cache

**Question:** Redis latency spike with low cache hit rate; should you flush all?

**Model answer:** **Diagnosis:** Use INFO stats/memory on approved connection; inspect evictions, hot keys via scoped metrics, connection count, CPU, miss/refresh concurrency, model quota. Low hit rate may result from rollout/key mismatch or stale scope.

**Mitigation / fallback / architectural alternative:** Bypass affected cache if safe, constrain miss refresh/single-flight, target namespace invalidation; scale only if memory/CPU measured. Alternative: cache retrieved IDs, precompute, exact scoped cache.

**Risks and recovery verification:** FLUSHALL destroys shared state and triggers stampede; verify isolation, hit precision and provider load.

## Distributed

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

## CI/CD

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

## GenAI/API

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

## GenAI/retrieval

### OPS-45 · GenAI/retrieval

**Question:** RAG returns another tenant's document after index migration.

**Model answer:** **Diagnosis:** Inspect authenticated scope, current entitlement, source/index generations, filter and cache key, canary negative test. Quantify actual exposed scope without raw sensitive logs.

**Mitigation / fallback / architectural alternative:** Disable affected retrieval/cache generation, deny stale scope, involve security/privacy, reconcile and rebuild authorized index. Alternative: isolated tenant index or authoritative access gate on each query.

**Risks and recovery verification:** Never restore stale index if permissions changed, and don't assert breach status from alert alone. Verify denied identities and deletion propagation.

## GenAI/model

### OPS-46 · GenAI/model

**Question:** Self-hosted vLLM GPU OOM after long prompt spike.

**Model answer:** **Diagnosis:** Inspect pod/runtime logs/events, GPU VRAM, request context, batch/KV cache, queue and model artifact/version; distinguish host OOM from GPU allocation failure.

**Mitigation / fallback / architectural alternative:** Admit bounded context and batch, drain bad replica, warm healthy capacity; quantized/smaller verified model or approved managed route if policy allows. Alternative: token-aware scheduler and separate long/short queues.

**Risks and recovery verification:** Weights size alone not VRAM sizing; verify p95 TTFT and quality on real length distribution.

## GenAI/agent

### OPS-47 · GenAI/agent

**Question:** Agent repeatedly calls same tool and token cost explodes.

**Model answer:** **Diagnosis:** Trace plan version, step IDs, repeated query/hash, evidence delta, global budget and tool scope. Determine whether side effects happened.

**Mitigation / fallback / architectural alternative:** Kill affected run safely, block further tool calls and reconcile effects; return verified partial or abstain. Alternative: deterministic FSM, fixed retrieval workflow and bounded planner.

**Risks and recovery verification:** Unbounded retries/loops can consume time and external effects. Verify terminal conditions and budget cap.

## GenAI/safety

### OPS-48 · GenAI/safety

**Question:** Model suggests running unregistered shell command to fix production issue.

**Model answer:** **Diagnosis:** Check registered tool contract, execution scope, identity and explicit authorization; output is untrusted proposal. No arbitrary privileged command; inspect safe diagnostic methods.

**Mitigation / fallback / architectural alternative:** Deny unregistered action, use approved read-only adapter and human approval for exact changes. Alternative: runbook-backed constrained operations rather than autonomous execution.

**Risks and recovery verification:** Prompt injection can create side effects/exfiltration; verify egress/permission boundary and audit.

## Governance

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

## Reading and practice

[Official command and platform bibliography](BIBLIOGRAPHY.md#operating-systems-and-practical-diagnostics) · [Scalability and robustness questions](SCALABILITY-ROBUSTNESS.md). Use local disposable containers/mock services and approved test data rather than staging a production failure.
