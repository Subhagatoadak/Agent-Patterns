# Cloud differences, architectural gaps and alternatives

[Knowledge bank](../README.md) · [Capstone](../capstone/README.md) · [Sources](../sources/README.md)

Portability requires preserving **behavioral contracts**, not renaming services. Service modes, quotas, regions, model compatibility, networking, API semantics and prices must be verified in current official sources; this document is an architecture decision checklist, not a live service benchmark.

| Design axis | Google Cloud | AWS | Azure | Gap / alternative |
|---|---|---|---|---|
| Compute | Cloud Run, GKE | ECS Fargate, EKS, Lambda | Container Apps, AKS, Functions | Execution duration, scaling, request concurrency, startup and streaming vary. Use containers for common app contracts; benchmark, do not assume same limits. |
| Ingress / model gateway | Load Balancing + Cloud Armor, app-managed policy, relevant API gateway options | API Gateway/ALB, WAF where supported, custom GenAI gateway | Front Door, APIM GenAI gateway capabilities | WAF/API Management placement, stream timeout and buffering differ; separate edge from LLM gateway and test. |
| Event routing | Eventarc, Pub/Sub | EventBridge, SNS/SQS | Event Grid, Service Bus | Event router ≠ durable task queue; ordering, duplicate delivery, ack/visibility and DLQ semantics differ. Enforce idempotency at business commit. |
| Durable workflow | Workflows | Step Functions Standard | Durable Functions | State-machine execution, callback, fan-out and retention differ. Use workflow contracts and recorded state; Temporal/Kafka-style designs if needed. |
| Exact/semantic cache | Memorystore + app-level vector/context decision | ElastiCache with compatible engine mode / supported vector search | Azure Managed Redis and/or APIM caching capabilities | Same engine family does not imply same ANN, persistence or policy support. Use exact tenant-scoped cache for risky contexts. |
| Model prefix caching | Model-supported context caching | Bedrock prompt caching supported by selected models | Model / deployment-specific prompt caching where supported | Cache handles, minimum token thresholds and billing not portable; measure actual usage and eligibility. |
| Model APIs | Gemini / supported hosted models | Bedrock provider and region choices | Azure OpenAI / Foundry models | Output schema, tool calling, streaming, safety filters, data processing, token limits and quota differ. Implement capability registry, adapters and conformance tests. |
| Relational + vector | Cloud SQL/AlloyDB PostgreSQL; separate Vector Search | Aurora/RDS PostgreSQL with compatible pgvector; OpenSearch | Azure PostgreSQL with supported pgvector; AI Search | DB extensions/version, managed index query/filters, cardinality/recall/latency differ. Benchmark realistic ACL-filtered dataset. |
| Graph | Spanner Graph | Neptune database/analytics | Cosmos DB Gremlin or other supported graph service | Graph query languages and transaction semantics differ; ontology/evidence contract portable, queries typically not. Neo4j where acceptable; relational joins for simple graphs. |
| Object retention | Cloud Storage lifecycle/retention | S3 lifecycle/Object Lock | Blob immutability/lifecycle | Retention holds may conflict with deletion requests; define lawful exception policy; verify settings before enabling retention lock. |
| IAM | Service accounts, workload identity, IAM | IAM roles, STS and resource policies | Entra managed identities, RBAC | Do not federate broad long-lived credentials. Map principal, role and resource policies; prove deny and revocation tests. |
| Private network | PSC/private services/VPC, DNS | VPC endpoints/PrivateLink, security groups, DNS | Private Link/VNet integration, DNS | Public vs control-plane exceptions and DNS/routing differ. Verify path and supported endpoint; deny public fallback if forbidden. |
| Secrets | Secret Manager/KMS | Secrets Manager/KMS | Key Vault/managed HSM | Key lifecycle, identity and policy syntax differ; short-lived credentials, no tokens inside prompt. |
| Telemetry | Cloud Logging/Monitoring/Trace | CloudWatch/X-Ray | Monitor/App Insights | OpenTelemetry normalizes tracing, not all service counters and log retention; safe redaction and correlation needed. |
| GPU serving | GKE GPU scheduling | EKS GPU scheduling | AKS GPU scheduling | Hardware availability, driver images, inference scaling and pricing vary. Benchmark actual model/context and fallback. |
| Recovery | Regional deployment archetypes | Multi-AZ/region recovery design | Zone/region recovery design | Model endpoints, state replication and regional quotas may fail differently. Specify RTO/RPO and failover only to approved compatible location. |

## Non-portable semantics to test before any migration

- Mutating operations: transaction scope and consistency, dedupe, idempotency key, webhook retries and reconciliation.
- Identity: issuer/audience, tenant claims, workload federation, privilege elevation and revoked user access.
- Retrieval: ACL predicate before candidates, scoring/reranking, exact IDs, tombstones, graph traversal and index generation.
- Model: structured output conformance, streaming errors, refusal, tool-call schema, token and context limits, quality metrics.
- Failure: timeouts, 429s, retries/circuit breaker, partial stream, queue DLQ, model capacity and region failover.
- Data governance: retention, deletion, derived-state update, data sovereignty, support/telemetry processing, audit export.
- Cost: quota capacity, private networking, egress, token consumption, reserved capacity and storage/index replication, monitoring support.

Use official sources by category and verification evidence rather than generic comparisons. When a managed service is unavailable for a region or behavior, choose a supported alternative, implement an explicit adapter or change the requirement; do not silently assume feature parity.
