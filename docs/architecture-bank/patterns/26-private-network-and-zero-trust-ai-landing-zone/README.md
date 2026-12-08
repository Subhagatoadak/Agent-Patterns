# 26 · Private network and zero-trust AI landing zone

[← Knowledge bank](../../README.md) · [GCP](gcp.md) · [AWS](aws.md) · [Azure](azure.md)

**Category:** Enterprise platform & operations  
**Use case:** Run regulated internal applications without public model/data endpoints where supported.

## Architecture intent

Separate ingress, application, data and model trust zones; workload identity, least privilege, private DNS, egress controls and key rotation.

## Three deployable design options (illustrative, not deployed)

| Google Cloud | AWS | Azure |
|---|---|---|
| [Blueprint](gcp.md) | [Blueprint](aws.md) | [Blueprint](azure.md) |
| [SVG](gcp.svg) | [SVG](aws.svg) | [SVG](azure.svg) |

## Logical execution and dataflow

1. User / client → API ingress → Identity and authorization → Private connectivity.
2. Private connectivity → Application runtime.
3. Application runtime → Policy decision service.
4. Application runtime → Managed model API.
5. Application runtime → Transactional ledger.
6. Application runtime → Vector search index.
7. Application runtime → Keys / secret boundary.
8. Application runtime → Evidence archive.
9. Application runtime → Telemetry and alarms.

These are logical interactions, not a claim that each arrow is a dedicated network connection. Branches, feedback loops, cache hits, failure transitions and response delivery must be implemented by the application/workflow. Model and data services never bypass ingress authorization.

## Service crosswalk

| Role | GCP | AWS | Azure |
|---|---|---|---|
| User / client | Web / mobile client | Web / mobile client | Web / mobile client |
| API ingress | Cloud Load Balancing + Cloud Armor | API Gateway + AWS WAF (CloudFront where applicable) | Front Door + WAF / API Management |
| Identity and authorization | Identity Platform / enterprise OIDC + IAM | Cognito / enterprise OIDC + IAM | Microsoft Entra ID + RBAC |
| Private connectivity | VPC, PSC, private service access as supported | VPC endpoints / PrivateLink as supported | VNet integration, Private Link and private DNS |
| Application runtime | Cloud Run | ECS Fargate | Azure Container Apps |
| Policy decision service | Cloud Run policy service (OPA / custom) | ECS/Lambda policy service (OPA / custom) | Container Apps policy service (OPA / custom) |
| Managed model API | Gemini on Google Cloud AI platform | Amazon Bedrock model invocation | Azure OpenAI / Foundry model deployment |
| Transactional ledger | Cloud SQL PostgreSQL / AlloyDB | RDS PostgreSQL / Aurora PostgreSQL | Azure Database for PostgreSQL |
| Vector search index | Vertex AI Vector Search / equivalent Agent Platform vector search | OpenSearch Service / Serverless vector index | Azure AI Search vector index |
| Keys / secret boundary | Cloud KMS + Secret Manager | KMS + Secrets Manager | Key Vault / managed HSM |
| Evidence archive | Cloud Storage retention policy + audit logs | S3 Object Lock + CloudTrail | Immutable Blob Storage + Activity Log |
| Telemetry and alarms | Cloud Logging / Monitoring / Trace + OpenTelemetry | CloudWatch / X-Ray + OpenTelemetry | Azure Monitor / App Insights + OpenTelemetry |

## Gap analysis and failure modes

DNS/routing breaks, unintended public fallback, overly broad roles; deny by default, test private endpoint reachability and exfiltration.

**Residual gaps:** The diagram omits deployment-specific subnet/CIDR and private DNS, exact regional quotas, model SKU compatibility, detailed schema and data classification, retention/erasure, and dependency SLOs. Establish controls and record the unresolved items in a design review before production.

**Alternatives and decision:** Hybrid private connectivity where endpoints unsupported; proxy with strict allowlist; reject workloads that cannot satisfy residency.

## NFR and verification plan

- Public endpoint exposure, policy violations, private DNS health, auth failures, key rotation tests.
- Set explicit SLOs, error budget, maximum request/job age, token and cost limits; measure on representative traffic before promising a target.
- Inject provider 429/5xx, timeouts, invalid model output, authorization revocation, duplicate events (if applicable) and dependency outage; verify bounded retries, failure handling and no unauthorized output.
- Review threat model, data sensitivity, privacy classification, and [assurance crosswalk](../../governance/FRAMEWORK-CROSSWALK.md).
- Document exact decisions using the [ADR template](../../templates/ADR.md).

## Learning exercise

Draw the data plane and control plane separately. For a tenfold workload increase, estimate compute concurrency, token throughput and/or backlog-drain time; identify bottleneck and blast radius. Then choose one alternative above and write the trade-off in an ADR. Use the [capacity worksheet](../../operations/CAPACITY.md).


## Dedicated incident runbook

- [Three component-specific incident scenarios, diagnostics, containment, recovery and alternatives](../../incidents/patterns/26-private-network-and-zero-trust-ai-landing-zone.md)
- [Incident location and blast-radius image](../../incidents/patterns/26-private-network-and-zero-trust-ai-landing-zone.svg)
