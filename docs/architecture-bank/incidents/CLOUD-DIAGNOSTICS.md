# Multi-cloud diagnosis recipes — read-only first

[Incident library](README.md) · [Primary sources](SOURCES.md)

Use the commands **only against your authorized environment**, with approved diagnostic identities. All examples are illustrative and were not executed against a deployed workload. Set shell variables to your actual identifiers; inspect CLI versions, permissions, region/project/subscription, and redact output before sharing it. Some commands require optional components/extensions or enabled logging. Prefer scoped, sampled queries; logs can contain personal data or secrets. Never enable unrestricted prompt logging to troubleshoot an AI issue.

These commands collect information; mitigation, failover, redrive, deletion, credential rotation and rollback are intentionally procedural. They can mutate systems and require the incident owner, change-control and evidence checks. Do not blindly run a destructive command.

## model-api

**Signals:** error codes by model/deployment/region, token input/output/cache usage, request IDs, retry count, latency, TTFT, provider availability, per-tenant budget and quota. A provider 429 can mean throttling/capacity depending on API; inspect documented error class.

| Cloud | Where to inspect |
|---|---|
| GCP | Google Cloud model endpoint error metadata, Cloud Monitoring, model request counts/latency and quota dashboard; use model-specific troubleshooting guidance |
| AWS | Amazon Bedrock runtime CloudWatch metrics by model/region, provider request ID/error class, Service Quotas |
| Azure | Foundry/Azure OpenAI deployment metrics, token/request consumption, quota view, Azure Monitor |
 
Use application traces for an end-to-end correlation ID and provider request ID. Do not assume every provider exposes identical TPM/RPM, prompt cache, streaming or error metrics.

```bash
# Example status/error count from app logs (scope and redact)
gcloud logging read 'severity>=ERROR AND resource.type="cloud_run_revision"' --project="$PROJECT" --freshness=15m --limit=30
aws logs tail "$LOG_GROUP" --since 15m --region "$REGION"
az containerapp logs show --name "$APP" --resource-group "$RG" --tail 30
```

Check whether attempts increase faster than unique requests. Example: 100 unique calls with three attempts each = 300 possible invocations. Cap attempts globally; never blindly retry an unknown external side effect.

## runtime-ingress

**Signals:** 502/503/504, active/ready targets, unhealthy probes, restart count, CPU/memory, connection utilization, request duration, proxy idle timeout, revision distribution and stream cancellation.

```bash
gcloud run services describe "$SERVICE" --region="$REGION" --project="$PROJECT"
gcloud run services logs read "$SERVICE" --region="$REGION" --project="$PROJECT" --limit=30
aws ecs describe-services --cluster "$CLUSTER" --services "$SERVICE" --region "$REGION"
aws logs tail "$LOG_GROUP" --since 15m --region "$REGION"
az containerapp show --name "$APP" --resource-group "$RG"
az containerapp logs show --name "$APP" --resource-group "$RG" --tail 30
```

In the cloud console, inspect load balancer/API gateway backend request counts, health and status-code distribution separately from application errors. If ingress has no matching app span, inspect routing/TLS/health before diagnosing the model.

## events-queues

**Signals:** oldest unprocessed message age, incoming vs committed rate, delivery attempts, ack/visibility/lock expiry, consumer failures, checkpoint, dead-letter count and lag.

```bash
gcloud pubsub subscriptions describe "$SUBSCRIPTION" --project="$PROJECT"
aws sqs get-queue-attributes --queue-url "$QUEUE_URL" --attribute-names All --region "$REGION"
az servicebus queue show --name "$QUEUE" --namespace-name "$NAMESPACE" --resource-group "$RG"
```

GCP: inspect Pub/Sub subscription delivery and Eventarc trigger/target logs. AWS: SQS queue depth/oldest age, Lambda/ECS consumer logs and EventBridge delivery; Azure: Service Bus metrics (active/dead-letter messages), Event Grid delivery and Azure Functions logs. Do not consume or redrive messages simply to inspect configuration. Redrive only after failure classification, deduplication and explicit owner approval.

For streaming/CDC, inspect source checkpoint/offset, event time/watermark, consumer lag and destination commit/version; use respective Dataflow / Kinesis or Flink / Event Hubs or Stream Analytics views. Replaying a stream is not a guarantee of exactly-once external effects.

## workflow

**Signals:** workflow/run ID, state transitions, node/attempt ID, timeout, callback status, checkpoint and result manifest; compare to active state machine contract.

```bash
gcloud workflows executions list "$WORKFLOW" --location="$REGION" --project="$PROJECT" --limit=10
aws stepfunctions list-executions --state-machine-arn "$STATE_MACHINE_ARN" --max-results 10 --region "$REGION"
az containerapp logs show --name "$APP" --resource-group "$RG" --tail 30
```

For Durable Functions, use its orchestration instance status and Application Insights traces via the authorized operations interface. Use your own application/run registry for custom FSMs; never replay an entire workflow after an uncertain external write.

## databases

**Signals:** active connections, pool wait, locks, p95 queries, replication lag, transactions awaiting commit, failed conditional writes, partition throttling, source vs derived versions.

```bash
gcloud sql instances describe "$DB_INSTANCE" --project="$PROJECT"
aws rds describe-db-instances --db-instance-identifier "$DB_INSTANCE" --region "$REGION"
az postgres flexible-server show --name "$DB_INSTANCE" --resource-group "$RG"
```

PostgreSQL example with minimal metadata (run only with approved read-only diagnostic role):

```sql
SELECT state, wait_event_type, count(*) AS sessions
FROM pg_stat_activity
WHERE datname = current_database()
GROUP BY state, wait_event_type
ORDER BY sessions DESC;

SELECT count(*) AS old_open_transactions
FROM pg_stat_activity
WHERE xact_start < now() - interval '5 minutes'
  AND datname = current_database();
```

Do not terminate sessions, promote replicas or modify authoritative rows until writer/transaction impact and owner approval are clear. For Firestore/DynamoDB/Cosmos DB, use per-partition throttling, conditional write conflict, request latency and replication/consistency metrics in the native console; avoid broad unscoped scans.

## cache

**Signals:** hit/miss, eviction, used memory, operations rate, connections, RTT, cache key scope/versions, semantic false-hit rate and revocation lag. A high hit rate is not success if cache precision or authorization is broken.

```bash
# Run ONLY on a permitted existing TLS/credential config.
# INFO contains metadata; do not paste secrets or key contents.
redis-cli --tls -h "$CACHE_HOST" -p "$CACHE_PORT" INFO stats
redis-cli --tls -h "$CACHE_HOST" -p "$CACHE_PORT" INFO memory
```

GCP Memorystore: memory/eviction and latency metrics; AWS ElastiCache: cache hit/miss, engine CPU, memory/eviction and network; Azure Managed Redis: latency, memory, connections and server/client errors. For provider prompt/context caching use actual provider usage metadata, not Redis metrics.

Avoid `KEYS *`, `MONITOR`, `FLUSHALL` and unsupervised broad scans on production. For unauthorized cache hits, disable affected read path and invalidate scoped namespace under runbook; do not wipe shared service blindly.

## retrieval-graph

**Signals:** Recall@k, precision/groundedness, empty/no-evidence rate, index generation/dimension, ACL filter selectivity, query latency, candidate count, graph expansion depth, edge/source provenance, revocation freshness.

| Cloud | Diagnostic focus |
|---|---|
| GCP | Vector/index serving health; embedding/model version; Spanner Graph query statistics, graph expansion and source version; Cloud SQL/AlloyDB metrics for relational alternative |
| AWS | OpenSearch cluster/index health, rejected requests and query latency; use supported Neptune database or analytics monitoring and bounded traversal; Bedrock KB ingestion job status |
| Azure | AI Search query/indexer health, throttling/latency and search filters; Cosmos DB request unit utilization, partition and query diagnostics for graph/document stores |

Reproduce with labeled synthetic or authorized gold queries. Check retrieval-only before LLM generation; inspect document ID/version, filter and candidate set (without exposing data), reranking, citation and source-of-truth. Compare authorized vs revoked test principals. Avoid executing untrusted model-generated graph/SQL queries.

## data-pipeline

**Signals:** object version/checksum, parser failure, input/output counts, manifest completeness, lineage IDs, job status, tombstone propagation, schema drift and processing lag.

Inspect source/object metadata and event correlation rather than downloading sensitive files. GCP Cloud Storage and Cloud Run jobs/Document AI; AWS S3 metadata, Lambda/ECS and Textract job status; Azure Blob metadata, Functions and Document Intelligence job status. Inspect generation checkpoints and dead-letter queue (see [events](#events-queues)).

```bash
gcloud run jobs executions describe "$EXECUTION" --region="$REGION" --project="$PROJECT"
aws logs tail "$WORKER_LOG_GROUP" --since 15m --region "$REGION"
az containerapp logs show --name "$WORKER_APP" --resource-group "$RG" --tail 30
```

Compare expected IDs against committed manifest with a bounded, approved query. Never replay a poisoned file or promote an incomplete generation.

## identity-network

**Signals:** issuer/audience/subject mismatch, 401/403, workload principal/grant, token expiry without displaying token, private DNS, TLS/SNI handshake, routes, endpoint health and deny logs.

From an authorized workload or diagnostic environment, use safe DNS and TLS inspection on an approved endpoint only:

```bash
dig +short "$APPROVED_HOST"
openssl s_client -connect "${APPROVED_HOST}:443" -servername "$APPROVED_HOST" -brief </dev/null
```

If authorized, inspect relevant project IAM/audit or VPC/PSC and private DNS in GCP; AWS IAM role/trust, CloudTrail and VPC Endpoint/PrivateLink; Azure Entra identity/RBAC, Private Link/VNet and private DNS. Do not use a public route as a connectivity fix if residency/network policy forbids it.

```bash
# Management-plane event metadata; not complete application/data access logs
gcloud logging read 'log_id("cloudaudit.googleapis.com/activity")' --project="$PROJECT" --freshness=30m --limit=20
aws cloudtrail lookup-events --max-results 20 --region "$REGION"
az monitor activity-log list --resource-group "$RG" --offset 1h --max-events 20
```

CloudTrail lookup and Azure Activity Log describe supported management events, not all data-plane accesses. Verify actual configured audit/data logs separately. Do not print access tokens, secret values, full IAM policies or sensitive request bodies.

## gpu-kubernetes

**Signals:** pod crash/restarts, pending scheduling, GPU memory and utilization, inference queue, TTFT/tokens/sec, model image digest, batch/context length.

```bash
kubectl config current-context
kubectl get pods -n "$NS" -o wide
kubectl describe pod "$POD" -n "$NS"
kubectl logs "$POD" -n "$NS" --since=10m --tail=100
kubectl logs "$POD" -n "$NS" --previous --tail=50
kubectl get events -n "$NS" --sort-by=.lastTimestamp
kubectl top pods -n "$NS"
```

These commands apply to GKE, EKS, AKS after authorized context selection. Inspect GPU metrics via approved GPU exporter/managed monitoring. Kubernetes CPU/memory metrics are not GPU VRAM measurements. Inspect model-serving logs for CUDA OOM vs host OOM; `kubectl top` requires metrics access. Do not use mass deletes or restarts as diagnosis.

## policy-evaluation

**Signals:** route/intent ID, policy/version, model/prompt/index/tool digest, schema validation, evaluator false acceptance/rejection, approvals, groundedness, access canary, budget and action correlation. Native cloud logs do not by themselves demonstrate permission correctness.

Use application-specific trace explorer, approved registry read API, golden-set evaluation and denied-principal regression. For suspected malicious tool/agent action, check external system audit to determine whether the action committed before retry.

Example diagnostic query against an **illustrative** schema (adapt to actual database; not an existing table guarantee):

```sql
SELECT policy_version, outcome, count(*) AS decisions
FROM decision_events
WHERE occurred_at >= now() - interval '15 minutes'
GROUP BY policy_version, outcome;
```

First isolate affected route/version/tool and preserve evidence. Re-enable only after verified permission, schema, safety and quality tests.

## release-evidence

**Signals:** release manifest version, deployed artifact digest, CI actor and approval, golden/adversarial test delta, canary health, evidence sequence gaps, redaction and retention, integrity and rollback status.

```bash
# Local approved repository, not a deploy command
git log --oneline -n 10
git show --stat "$RELEASE_COMMIT"
kubectl rollout status deployment/"$DEPLOYMENT" -n "$NS" --timeout=30s
```

Look at GCP Cloud Build/Deploy and audit logs, AWS CodePipeline/CodeBuild and CloudTrail, Azure Pipelines/GitHub Actions and Azure Activity Log. Inspect artifact digest and provenance rather than trusting a mutable tag. Confirm evidence counts against authoritative run/job ledger. Restore a compatible complete contract bundle; a successful application rollback alone does not reset an incompatible index schema.

## recovery-regional

**Signals:** health across regions, routing decisions, primary writer epoch, replication timestamps, backup manifests/checksums, destination model capacity and residency, failover clock and RTO/RPO.

Inspect native regional health and database replication dashboards, read-only instance descriptions ([database recipe](#databases)), load balancing health, approved region policy and model endpoint capacity. Restore backups into isolated approved environment, validate data and app invariants before cutover. Failover may be destructive or create split brain; do not promote secondary without verified fencing, owner approval and known authoritative state.

## Trace and alert metric checklist

Record UTC timestamp, incident/run ID, severity, service/region/tenant (redacted), provider request and invocation IDs, attempt number, trace/span ID, model/prompt/policy/index version, elapsed deadline, result class, token usage, queue age, source version, decision outcome and evidence reference. Establish baselines before choosing thresholds. Never include raw secrets, unneeded prompts or personal data.