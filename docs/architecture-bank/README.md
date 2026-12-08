# Multi-cloud GenAI Architecture Knowledge Bank

A standalone, version-controlled learning library inside Agent-Patterns. Existing executable patterns, benchmark harness and Studio are intentionally unchanged. These are original illustrative reference blueprints, not deployed infrastructure, validated service integrations or compliance claims.

**36 pattern families · 108 provider blueprints · 111 downloadable SVG diagrams (108 pattern diagrams + 3 capstone diagrams) · 63 primary sources**

## Start here

- **[Solution Architect Academy — one-stop learning center](learning/README.md)**: 12 detailed weeks, 36 topic lessons, 331 worked interview and incident Q&A, hands-on challenges, scalability/robustness, diagnostic commands and bibliography.

- [Detailed incident response knowledge bank](incidents/README.md) — 114 incident scenarios, 37 blast-radius images, cloud-specific diagnostics, mitigation, alternatives and prevention tests.

- [Advanced multi-cloud capstone](capstone/README.md) — enterprise federation, sequence diagrams and indexing/revocation.
- [Cloud differences and architecture gaps](operations/CLOUD-DIFFERENCES.md)
- [Learning roadmap](LEARNING-PATH.md) — from architecture foundations to complex enterprise design.
- [Service crosswalk and database selection](operations/SERVICE-AND-DATA-MATRIX.md)
- [NFR and capacity engineering](operations/CAPACITY.md)
- [Incident and failure-mode playbook](operations/FAILURE-MODES.md)
- [TOGAF, NIST, OWASP, MITRE ATLAS, GDPR and AI Act](governance/FRAMEWORK-CROSSWALK.md)
- [AI threat modeling and controls](governance/THREAT-MODEL.md)
- [Architecture decision record](templates/ADR.md) · [Gap register](templates/GAP-REGISTER.md) · [Design review checklist](templates/DESIGN-REVIEW.md)
- [Official source catalog](sources/README.md) · [Machine-readable catalog](catalog.json)

## Architecture catalog

Each base pattern contains intent, execution contract, gaps, alternatives, metrics and a learning exercise; each cloud file contains a service mapping, a native SVG and operational guidance. Study the differences, not only product substitutions.

### Online APIs & interaction

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 01 | [Synchronous GenAI API](patterns/01-synchronous-genai-api/README.md) | [Doc](patterns/01-synchronous-genai-api/gcp.md) · [SVG](patterns/01-synchronous-genai-api/gcp.svg) | [Doc](patterns/01-synchronous-genai-api/aws.md) · [SVG](patterns/01-synchronous-genai-api/aws.svg) | [Doc](patterns/01-synchronous-genai-api/azure.md) · [SVG](patterns/01-synchronous-genai-api/azure.svg) |
| 02 | [Streaming conversational assistant](patterns/02-streaming-conversational-assistant/README.md) | [Doc](patterns/02-streaming-conversational-assistant/gcp.md) · [SVG](patterns/02-streaming-conversational-assistant/gcp.svg) | [Doc](patterns/02-streaming-conversational-assistant/aws.md) · [SVG](patterns/02-streaming-conversational-assistant/aws.svg) | [Doc](patterns/02-streaming-conversational-assistant/azure.md) · [SVG](patterns/02-streaming-conversational-assistant/azure.svg) |

### Event-driven & asynchronous workloads

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 03 | [Event-triggered file processing](patterns/03-event-triggered-file-processing/README.md) | [Doc](patterns/03-event-triggered-file-processing/gcp.md) · [SVG](patterns/03-event-triggered-file-processing/gcp.svg) | [Doc](patterns/03-event-triggered-file-processing/aws.md) · [SVG](patterns/03-event-triggered-file-processing/aws.svg) | [Doc](patterns/03-event-triggered-file-processing/azure.md) · [SVG](patterns/03-event-triggered-file-processing/azure.svg) |
| 04 | [Asynchronous GenAI job queue](patterns/04-asynchronous-genai-job-queue/README.md) | [Doc](patterns/04-asynchronous-genai-job-queue/gcp.md) · [SVG](patterns/04-asynchronous-genai-job-queue/gcp.svg) | [Doc](patterns/04-asynchronous-genai-job-queue/aws.md) · [SVG](patterns/04-asynchronous-genai-job-queue/aws.svg) | [Doc](patterns/04-asynchronous-genai-job-queue/azure.md) · [SVG](patterns/04-asynchronous-genai-job-queue/azure.svg) |
| 05 | [Streaming event enrichment](patterns/05-streaming-event-enrichment/README.md) | [Doc](patterns/05-streaming-event-enrichment/gcp.md) · [SVG](patterns/05-streaming-event-enrichment/gcp.svg) | [Doc](patterns/05-streaming-event-enrichment/aws.md) · [SVG](patterns/05-streaming-event-enrichment/aws.svg) | [Doc](patterns/05-streaming-event-enrichment/azure.md) · [SVG](patterns/05-streaming-event-enrichment/azure.svg) |
| 06 | [Scheduled batch inference](patterns/06-scheduled-batch-inference/README.md) | [Doc](patterns/06-scheduled-batch-inference/gcp.md) · [SVG](patterns/06-scheduled-batch-inference/gcp.svg) | [Doc](patterns/06-scheduled-batch-inference/aws.md) · [SVG](patterns/06-scheduled-batch-inference/aws.svg) | [Doc](patterns/06-scheduled-batch-inference/azure.md) · [SVG](patterns/06-scheduled-batch-inference/azure.svg) |
| 07 | [CDC-driven incremental indexing](patterns/07-cdc-driven-incremental-indexing/README.md) | [Doc](patterns/07-cdc-driven-incremental-indexing/gcp.md) · [SVG](patterns/07-cdc-driven-incremental-indexing/gcp.svg) | [Doc](patterns/07-cdc-driven-incremental-indexing/aws.md) · [SVG](patterns/07-cdc-driven-incremental-indexing/aws.svg) | [Doc](patterns/07-cdc-driven-incremental-indexing/azure.md) · [SVG](patterns/07-cdc-driven-incremental-indexing/azure.svg) |

### Caching and latency optimization

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 08 | [Exact response cache](patterns/08-exact-response-cache/README.md) | [Doc](patterns/08-exact-response-cache/gcp.md) · [SVG](patterns/08-exact-response-cache/gcp.svg) | [Doc](patterns/08-exact-response-cache/aws.md) · [SVG](patterns/08-exact-response-cache/aws.svg) | [Doc](patterns/08-exact-response-cache/azure.md) · [SVG](patterns/08-exact-response-cache/azure.svg) |
| 09 | [Semantic response cache](patterns/09-semantic-response-cache/README.md) | [Doc](patterns/09-semantic-response-cache/gcp.md) · [SVG](patterns/09-semantic-response-cache/gcp.svg) | [Doc](patterns/09-semantic-response-cache/aws.md) · [SVG](patterns/09-semantic-response-cache/aws.svg) | [Doc](patterns/09-semantic-response-cache/azure.md) · [SVG](patterns/09-semantic-response-cache/azure.svg) |
| 10 | [Prompt-prefix / context caching](patterns/10-prompt-prefix-context-caching/README.md) | [Doc](patterns/10-prompt-prefix-context-caching/gcp.md) · [SVG](patterns/10-prompt-prefix-context-caching/gcp.svg) | [Doc](patterns/10-prompt-prefix-context-caching/aws.md) · [SVG](patterns/10-prompt-prefix-context-caching/aws.svg) | [Doc](patterns/10-prompt-prefix-context-caching/azure.md) · [SVG](patterns/10-prompt-prefix-context-caching/azure.svg) |

### Retrieval and knowledge graphs

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 11 | [Baseline vector RAG](patterns/11-baseline-vector-rag/README.md) | [Doc](patterns/11-baseline-vector-rag/gcp.md) · [SVG](patterns/11-baseline-vector-rag/gcp.svg) | [Doc](patterns/11-baseline-vector-rag/aws.md) · [SVG](patterns/11-baseline-vector-rag/aws.svg) | [Doc](patterns/11-baseline-vector-rag/azure.md) · [SVG](patterns/11-baseline-vector-rag/azure.svg) |
| 12 | [Hybrid RAG with reranking](patterns/12-hybrid-rag-with-reranking/README.md) | [Doc](patterns/12-hybrid-rag-with-reranking/gcp.md) · [SVG](patterns/12-hybrid-rag-with-reranking/gcp.svg) | [Doc](patterns/12-hybrid-rag-with-reranking/aws.md) · [SVG](patterns/12-hybrid-rag-with-reranking/aws.svg) | [Doc](patterns/12-hybrid-rag-with-reranking/azure.md) · [SVG](patterns/12-hybrid-rag-with-reranking/azure.svg) |
| 13 | [GraphRAG and knowledge graph](patterns/13-graphrag-and-knowledge-graph/README.md) | [Doc](patterns/13-graphrag-and-knowledge-graph/gcp.md) · [SVG](patterns/13-graphrag-and-knowledge-graph/gcp.svg) | [Doc](patterns/13-graphrag-and-knowledge-graph/aws.md) · [SVG](patterns/13-graphrag-and-knowledge-graph/aws.svg) | [Doc](patterns/13-graphrag-and-knowledge-graph/azure.md) · [SVG](patterns/13-graphrag-and-knowledge-graph/azure.svg) |
| 14 | [Multimodal document RAG](patterns/14-multimodal-document-rag/README.md) | [Doc](patterns/14-multimodal-document-rag/gcp.md) · [SVG](patterns/14-multimodal-document-rag/gcp.svg) | [Doc](patterns/14-multimodal-document-rag/aws.md) · [SVG](patterns/14-multimodal-document-rag/aws.svg) | [Doc](patterns/14-multimodal-document-rag/azure.md) · [SVG](patterns/14-multimodal-document-rag/azure.svg) |
| 15 | [Agentic retrieval with bounded search](patterns/15-agentic-retrieval-with-bounded-search/README.md) | [Doc](patterns/15-agentic-retrieval-with-bounded-search/gcp.md) · [SVG](patterns/15-agentic-retrieval-with-bounded-search/gcp.svg) | [Doc](patterns/15-agentic-retrieval-with-bounded-search/aws.md) · [SVG](patterns/15-agentic-retrieval-with-bounded-search/aws.svg) | [Doc](patterns/15-agentic-retrieval-with-bounded-search/azure.md) · [SVG](patterns/15-agentic-retrieval-with-bounded-search/azure.svg) |
| 16 | [Federated retrieval and knowledge forest](patterns/16-federated-retrieval-and-knowledge-forest/README.md) | [Doc](patterns/16-federated-retrieval-and-knowledge-forest/gcp.md) · [SVG](patterns/16-federated-retrieval-and-knowledge-forest/gcp.svg) | [Doc](patterns/16-federated-retrieval-and-knowledge-forest/aws.md) · [SVG](patterns/16-federated-retrieval-and-knowledge-forest/aws.svg) | [Doc](patterns/16-federated-retrieval-and-knowledge-forest/azure.md) · [SVG](patterns/16-federated-retrieval-and-knowledge-forest/azure.svg) |

### Databases and knowledge management

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 17 | [Governed text-to-SQL and BI](patterns/17-governed-text-to-sql-and-bi/README.md) | [Doc](patterns/17-governed-text-to-sql-and-bi/gcp.md) · [SVG](patterns/17-governed-text-to-sql-and-bi/gcp.svg) | [Doc](patterns/17-governed-text-to-sql-and-bi/aws.md) · [SVG](patterns/17-governed-text-to-sql-and-bi/aws.svg) | [Doc](patterns/17-governed-text-to-sql-and-bi/azure.md) · [SVG](patterns/17-governed-text-to-sql-and-bi/azure.svg) |
| 18 | [Long-term memory with consent](patterns/18-long-term-memory-with-consent/README.md) | [Doc](patterns/18-long-term-memory-with-consent/gcp.md) · [SVG](patterns/18-long-term-memory-with-consent/gcp.svg) | [Doc](patterns/18-long-term-memory-with-consent/aws.md) · [SVG](patterns/18-long-term-memory-with-consent/aws.svg) | [Doc](patterns/18-long-term-memory-with-consent/azure.md) · [SVG](patterns/18-long-term-memory-with-consent/azure.svg) |
| 31 | [AI knowledge ingestion and data lineage](patterns/31-ai-knowledge-ingestion-and-data-lineage/README.md) | [Doc](patterns/31-ai-knowledge-ingestion-and-data-lineage/gcp.md) · [SVG](patterns/31-ai-knowledge-ingestion-and-data-lineage/gcp.svg) | [Doc](patterns/31-ai-knowledge-ingestion-and-data-lineage/aws.md) · [SVG](patterns/31-ai-knowledge-ingestion-and-data-lineage/aws.svg) | [Doc](patterns/31-ai-knowledge-ingestion-and-data-lineage/azure.md) · [SVG](patterns/31-ai-knowledge-ingestion-and-data-lineage/azure.svg) |
| 35 | [Polyglot persistence for enterprise AI](patterns/35-polyglot-persistence-for-enterprise-ai/README.md) | [Doc](patterns/35-polyglot-persistence-for-enterprise-ai/gcp.md) · [SVG](patterns/35-polyglot-persistence-for-enterprise-ai/gcp.svg) | [Doc](patterns/35-polyglot-persistence-for-enterprise-ai/aws.md) · [SVG](patterns/35-polyglot-persistence-for-enterprise-ai/aws.svg) | [Doc](patterns/35-polyglot-persistence-for-enterprise-ai/azure.md) · [SVG](patterns/35-polyglot-persistence-for-enterprise-ai/azure.svg) |

### Agent orchestration and controlled execution

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 19 | [Deterministic intent routing and workflow FSM](patterns/19-deterministic-intent-routing-and-workflow-fsm/README.md) | [Doc](patterns/19-deterministic-intent-routing-and-workflow-fsm/gcp.md) · [SVG](patterns/19-deterministic-intent-routing-and-workflow-fsm/gcp.svg) | [Doc](patterns/19-deterministic-intent-routing-and-workflow-fsm/aws.md) · [SVG](patterns/19-deterministic-intent-routing-and-workflow-fsm/aws.svg) | [Doc](patterns/19-deterministic-intent-routing-and-workflow-fsm/azure.md) · [SVG](patterns/19-deterministic-intent-routing-and-workflow-fsm/azure.svg) |
| 20 | [Hierarchical orchestrator-worker](patterns/20-hierarchical-orchestrator-worker/README.md) | [Doc](patterns/20-hierarchical-orchestrator-worker/gcp.md) · [SVG](patterns/20-hierarchical-orchestrator-worker/gcp.svg) | [Doc](patterns/20-hierarchical-orchestrator-worker/aws.md) · [SVG](patterns/20-hierarchical-orchestrator-worker/aws.svg) | [Doc](patterns/20-hierarchical-orchestrator-worker/azure.md) · [SVG](patterns/20-hierarchical-orchestrator-worker/azure.svg) |
| 21 | [Durable approval and saga workflow](patterns/21-durable-approval-and-saga-workflow/README.md) | [Doc](patterns/21-durable-approval-and-saga-workflow/gcp.md) · [SVG](patterns/21-durable-approval-and-saga-workflow/gcp.svg) | [Doc](patterns/21-durable-approval-and-saga-workflow/aws.md) · [SVG](patterns/21-durable-approval-and-saga-workflow/aws.svg) | [Doc](patterns/21-durable-approval-and-saga-workflow/azure.md) · [SVG](patterns/21-durable-approval-and-saga-workflow/azure.svg) |
| 22 | [MCP / A2A controlled integration](patterns/22-mcp-a2a-controlled-integration/README.md) | [Doc](patterns/22-mcp-a2a-controlled-integration/gcp.md) · [SVG](patterns/22-mcp-a2a-controlled-integration/gcp.svg) | [Doc](patterns/22-mcp-a2a-controlled-integration/aws.md) · [SVG](patterns/22-mcp-a2a-controlled-integration/aws.svg) | [Doc](patterns/22-mcp-a2a-controlled-integration/azure.md) · [SVG](patterns/22-mcp-a2a-controlled-integration/azure.svg) |
| 23 | [Reflection, evaluator and consensus](patterns/23-reflection-evaluator-and-consensus/README.md) | [Doc](patterns/23-reflection-evaluator-and-consensus/gcp.md) · [SVG](patterns/23-reflection-evaluator-and-consensus/gcp.svg) | [Doc](patterns/23-reflection-evaluator-and-consensus/aws.md) · [SVG](patterns/23-reflection-evaluator-and-consensus/aws.svg) | [Doc](patterns/23-reflection-evaluator-and-consensus/azure.md) · [SVG](patterns/23-reflection-evaluator-and-consensus/azure.svg) |

### Enterprise platform & operations

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 24 | [Enterprise model gateway with routing and circuit breaking](patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/README.md) | [Doc](patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/gcp.md) · [SVG](patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/gcp.svg) | [Doc](patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/aws.md) · [SVG](patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/aws.svg) | [Doc](patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/azure.md) · [SVG](patterns/24-enterprise-model-gateway-with-routing-and-circuit-breaking/azure.svg) |
| 25 | [Multi-tenant AI SaaS with isolation](patterns/25-multi-tenant-ai-saas-with-isolation/README.md) | [Doc](patterns/25-multi-tenant-ai-saas-with-isolation/gcp.md) · [SVG](patterns/25-multi-tenant-ai-saas-with-isolation/gcp.svg) | [Doc](patterns/25-multi-tenant-ai-saas-with-isolation/aws.md) · [SVG](patterns/25-multi-tenant-ai-saas-with-isolation/aws.svg) | [Doc](patterns/25-multi-tenant-ai-saas-with-isolation/azure.md) · [SVG](patterns/25-multi-tenant-ai-saas-with-isolation/azure.svg) |
| 26 | [Private network and zero-trust AI landing zone](patterns/26-private-network-and-zero-trust-ai-landing-zone/README.md) | [Doc](patterns/26-private-network-and-zero-trust-ai-landing-zone/gcp.md) · [SVG](patterns/26-private-network-and-zero-trust-ai-landing-zone/gcp.svg) | [Doc](patterns/26-private-network-and-zero-trust-ai-landing-zone/aws.md) · [SVG](patterns/26-private-network-and-zero-trust-ai-landing-zone/aws.svg) | [Doc](patterns/26-private-network-and-zero-trust-ai-landing-zone/azure.md) · [SVG](patterns/26-private-network-and-zero-trust-ai-landing-zone/azure.svg) |
| 27 | [Self-hosted GPU inference on Kubernetes](patterns/27-self-hosted-gpu-inference-on-kubernetes/README.md) | [Doc](patterns/27-self-hosted-gpu-inference-on-kubernetes/gcp.md) · [SVG](patterns/27-self-hosted-gpu-inference-on-kubernetes/gcp.svg) | [Doc](patterns/27-self-hosted-gpu-inference-on-kubernetes/aws.md) · [SVG](patterns/27-self-hosted-gpu-inference-on-kubernetes/aws.svg) | [Doc](patterns/27-self-hosted-gpu-inference-on-kubernetes/azure.md) · [SVG](patterns/27-self-hosted-gpu-inference-on-kubernetes/azure.svg) |
| 28 | [LLMOps release and evaluation pipeline](patterns/28-llmops-release-and-evaluation-pipeline/README.md) | [Doc](patterns/28-llmops-release-and-evaluation-pipeline/gcp.md) · [SVG](patterns/28-llmops-release-and-evaluation-pipeline/gcp.svg) | [Doc](patterns/28-llmops-release-and-evaluation-pipeline/aws.md) · [SVG](patterns/28-llmops-release-and-evaluation-pipeline/aws.svg) | [Doc](patterns/28-llmops-release-and-evaluation-pipeline/azure.md) · [SVG](patterns/28-llmops-release-and-evaluation-pipeline/azure.svg) |
| 29 | [Multi-region availability and disaster recovery](patterns/29-multi-region-availability-and-disaster-recovery/README.md) | [Doc](patterns/29-multi-region-availability-and-disaster-recovery/gcp.md) · [SVG](patterns/29-multi-region-availability-and-disaster-recovery/gcp.svg) | [Doc](patterns/29-multi-region-availability-and-disaster-recovery/aws.md) · [SVG](patterns/29-multi-region-availability-and-disaster-recovery/aws.svg) | [Doc](patterns/29-multi-region-availability-and-disaster-recovery/azure.md) · [SVG](patterns/29-multi-region-availability-and-disaster-recovery/azure.svg) |
| 30 | [Audit, evidence and AI trust control plane](patterns/30-audit-evidence-and-ai-trust-control-plane/README.md) | [Doc](patterns/30-audit-evidence-and-ai-trust-control-plane/gcp.md) · [SVG](patterns/30-audit-evidence-and-ai-trust-control-plane/gcp.svg) | [Doc](patterns/30-audit-evidence-and-ai-trust-control-plane/aws.md) · [SVG](patterns/30-audit-evidence-and-ai-trust-control-plane/aws.svg) | [Doc](patterns/30-audit-evidence-and-ai-trust-control-plane/azure.md) · [SVG](patterns/30-audit-evidence-and-ai-trust-control-plane/azure.svg) |
| 32 | [High-throughput compound AI system](patterns/32-high-throughput-compound-ai-system/README.md) | [Doc](patterns/32-high-throughput-compound-ai-system/gcp.md) · [SVG](patterns/32-high-throughput-compound-ai-system/gcp.svg) | [Doc](patterns/32-high-throughput-compound-ai-system/aws.md) · [SVG](patterns/32-high-throughput-compound-ai-system/aws.svg) | [Doc](patterns/32-high-throughput-compound-ai-system/azure.md) · [SVG](patterns/32-high-throughput-compound-ai-system/azure.svg) |
| 33 | [Real-time multimodal voice AI](patterns/33-real-time-multimodal-voice-ai/README.md) | [Doc](patterns/33-real-time-multimodal-voice-ai/gcp.md) · [SVG](patterns/33-real-time-multimodal-voice-ai/gcp.svg) | [Doc](patterns/33-real-time-multimodal-voice-ai/aws.md) · [SVG](patterns/33-real-time-multimodal-voice-ai/aws.svg) | [Doc](patterns/33-real-time-multimodal-voice-ai/azure.md) · [SVG](patterns/33-real-time-multimodal-voice-ai/azure.svg) |
| 34 | [Model fine-tuning and deployment](patterns/34-model-fine-tuning-and-deployment/README.md) | [Doc](patterns/34-model-fine-tuning-and-deployment/gcp.md) · [SVG](patterns/34-model-fine-tuning-and-deployment/gcp.svg) | [Doc](patterns/34-model-fine-tuning-and-deployment/aws.md) · [SVG](patterns/34-model-fine-tuning-and-deployment/aws.svg) | [Doc](patterns/34-model-fine-tuning-and-deployment/azure.md) · [SVG](patterns/34-model-fine-tuning-and-deployment/azure.svg) |

### Security and containment

| ID | Pattern | GCP | AWS | Azure |
|---|---|---|---|---|
| 36 | [Adversarial AI security and runtime containment](patterns/36-adversarial-ai-security-and-runtime-containment/README.md) | [Doc](patterns/36-adversarial-ai-security-and-runtime-containment/gcp.md) · [SVG](patterns/36-adversarial-ai-security-and-runtime-containment/gcp.svg) | [Doc](patterns/36-adversarial-ai-security-and-runtime-containment/aws.md) · [SVG](patterns/36-adversarial-ai-security-and-runtime-containment/aws.svg) | [Doc](patterns/36-adversarial-ai-security-and-runtime-containment/azure.md) · [SVG](patterns/36-adversarial-ai-security-and-runtime-containment/azure.svg) |

## How to contribute

Add a distinct architecture with a real use case and explicit execution semantics. Identify trade-offs and failure cases, cite official service docs, store original editable diagrams, add a catalog entry, and never label a diagram as production-proven without tests. For official source documents, store links rather than copying licensed text/artwork; add permitted files with provenance and license restrictions only.
