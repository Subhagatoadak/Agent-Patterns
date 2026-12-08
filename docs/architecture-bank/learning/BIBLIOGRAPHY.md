# Bibliography: books, videos/courses and technical references

[Course index](README.md)

**78 curated entries:** 12 bibliographic book entries (one includes multiple SRE books), 22 official video/series/course resources, 44 primary technical readings/papers/framework/manual sources. Original cloud [architecture source catalog](../sources/README.md) and [incident source catalog](../incidents/SOURCES.md) contain additional references. Links checked through primary publisher, author or official sites; some video series/course links are catalogs rather than individual recordings. Availability, account access and paid/subscription status may vary; no copyrighted books/videos are mirrored. Older lectures explain enduring concepts; verify current service features, region, API, quota and law before implementation.

## Books

- **B01** [Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- **B02** [Hohpe, Gregor & Woolf, Bobby. Enterprise Integration Patterns. Addison-Wesley.](https://www.enterpriseintegrationpatterns.com/books1.html) — Messaging, routing, channels, idempotency and integration patterns.
- **B03** [Akidau, Tyler, Chernyak, Slava & Lax, Reuven. Streaming Systems. O’Reilly.](https://www.oreilly.com/library/view/streaming-systems/9781491983867/) — Event time, watermarks, correctness, state and replay.
- **B04** [Petrov, Alex. Database Internals. O’Reilly.](https://www.oreilly.com/library/view/database-internals/9781492040330/) — Storage engines, indexing, transactions and distributed consistency.
- **B05** [Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- **B06** [Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- **B07** [Richards, Mark & Ford, Neal. Fundamentals of Software Architecture (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/) — Architecture characteristics, styles and engineering decisions.
- **B08** [Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.
- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- **B10** [Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.
- **B11** [Robinson, Ian, Webber, Jim & Eifrem, Emil. Graph Databases (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/graph-databases-2nd/9781491930885/) — Graph modeling, relationship patterns and database choices.
- **B12** [The Open Group. TOGAF Standard — overview and authorized standard access.](https://help.opengroup.org/hc/en-us/articles/32726995273362-Understanding-the-TOGAF-Standard) — ADM, architecture governance and change management. Consult licensed standard access.

## Videos, video series, courses and lecture resources

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V02** [Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- **V03** [Google Skills — Professional Cloud Architect learning path](https://www.skills.google/paths/12?locale=en) — Video/course/lab path; account/subscription may be needed.
- **V04** [Google Cloud — architecture and infrastructure training](https://cloud.google.com/learn/training/cloud-infrastructure) — Provider course catalog for networking, compute and architecture; access varies.
- **V05** [AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- **V06** [AWS — Event-Driven Architecture for Scalable Applications](https://aws.amazon.com/video/watch/1c87c2685c3/) — Event routing, asynchronous designs and scalability.
- **V07** [AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- **V08** [AWS — Multi-Region Disaster Recovery](https://aws.amazon.com/video/watch/c24c182eefd/) — Regional failure and recovery design.
- **V09** [AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- **V10** [AWS — Training for solutions architects](https://aws.amazon.com/training/learn-about/architect/) — Provider learning path; course access varies.
- **V11** [Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- **V12** [Microsoft — choosing Azure messaging services](https://learn.microsoft.com/en-us/shows/azure-friday/how-to-choose-azure-services-for-working-with-messages-in-your-application) — Contrast Event Grid, Service Bus and related messaging choices.
- **V13** [Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- **V14** [Microsoft — MCP tools in Azure API Management](https://learn.microsoft.com/lv-lv/shows/azure-friday/mcp-tools-in-azure-api-management-secure-govern-and-scale-your-ai-workflows/) — Secure and govern tool integration.
- **V15** [Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- **V16** [Microsoft Learn — training for solution architects](https://learn.microsoft.com/en-us/training/career-paths/solution-architect) — Provider learning path and courses.
- **V17** [MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.
- **V18** [CMU 15-445/645 Intro to Database Systems — official schedule](https://15445.courses.cs.cmu.edu/fall2026/schedule.html) — Database internals, indexing, transactions and lecture materials.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.
- **V20** [Microsoft — Build Smarter Agents with Azure AI Search](https://learn.microsoft.com/en-us/shows/azure-essentials-show/build-smarter-agents-with-azure-ai-search) — Agentic retrieval.
- **V21** [AWS — Amazon Bedrock: Scaling Generative AI Applications](https://aws.amazon.com/video/watch/4e9bab90da9/) — Scaling inference and provider capacity.
- **V22** [Microsoft — Make Azure AI Real](https://learn.microsoft.com/shows/make-azure-ai-real/) — Azure AI video series for applied implementation.

## Primary documents, papers, frameworks and manuals

- **R01** [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- **R02** [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- **R03** [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- **R04** [Google Cloud generative AI architecture guides](https://docs.cloud.google.com/architecture/genai-overview) — Provider GenAI reference architectures.
- **R05** [AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/) — GenAI workload review.
- **R06** [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) — Architecture and AI reference designs.
- **R07** [Akidau et al. The Dataflow Model](https://research.google/pubs/the-dataflow-model-a-practical-approach-to-balancing-correctness-latency-and-cost-in-massive-scale-unbounded-out-of-order-data-processing/) — Streaming correctness and trade-offs.
- **R08** [Lewis et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) — Foundational RAG paper; not a production deployment guide.
- **R09** [Edge et al. From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) — Graph-based retrieval/summarization approach.
- **R10** [Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Reasoning/action research; add production authorization and constraints.
- **R11** [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) — AI risk management.
- **R12** [NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.
- **R13** [OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.
- **R14** [MITRE ATLAS](https://atlas.mitre.org/) — Threat-informed AI adversarial testing; verify current identifiers.
- **R15** [EU AI Act official text](https://eur-lex.europa.eu/eli/reg/2024/1689) — Legal analysis where applicable; consult current consolidated requirements.
- **R16** [GDPR official text](https://eur-lex.europa.eu/eli/reg/2016/679) — Privacy and processing requirements where applicable.
- **R17** [GNU Coreutils manual](https://www.gnu.org/software/coreutils/manual/coreutils.pdf) — Core command semantics: df, du, timeout, etc.
- **R18** [Linux findmnt manual](https://man7.org/linux/man-pages/man8/findmnt.8.html) — Inspect Linux mount table.
- **R19** [Linux ps manual](https://man7.org/linux/man-pages/man1/ps.1.html) — Process states and diagnostics.
- **R20** [curl command manual](https://curl.se/docs/manpage.html) — HTTP/TLS timing and timeout flags.
- **R21** [Docker system df](https://docs.docker.com/reference/cli/docker/system/df/) — Container disk resource accounting.
- **R22** [Kubernetes troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/) — Read-only diagnosis and debugging workflow.
- **R23** [Kubernetes DNS debugging](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/) — Cluster DNS diagnostics.
- **R24** [PostgreSQL monitoring statistics documentation](https://www.postgresql.org/docs/current/monitoring-stats.html) — Connections, wait events and activity.
- **R25** [GitHub Actions workflow troubleshooting](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows) — CI/CD logs and failure handling.
- **R26** [Google SRE Reliability resources](https://sre.google/resources/) — Operational reliability and SLO learning.
- **R27** [Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- **R28** [AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- **R29** [Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.
- **R30** [Azure Managed Redis semantic cache tutorial](https://learn.microsoft.com/en-us/azure/redis/tutorial-semantic-cache) — Semantic caching implementation; evaluate isolation and precision.
- **R31** [AWS Bedrock prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html) — Provider cache eligibility and semantics.
- **R32** [Google model context caching](https://docs.cloud.google.com/gemini/platform/models/capabilities/context-caching) — Provider context cache semantics.
- **R33** [Google Cloud event-driven architecture with Pub/Sub](https://docs.cloud.google.com/solutions/event-driven-architecture-pubsub) — Event pipeline.
- **R34** [AWS event-driven architecture for serverless AI](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/event-driven-architecture.html) — Event pipelines and AI.
- **R35** [Azure event-driven architecture](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven) — Event architecture and trade-offs.
- **R36** [Google Cloud agentic architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components) — Control/run-time and agent designs.
- **R37** [AWS designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html) — Agent design options.
- **R38** [Azure agentic RAG](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic) — Agentic retrieval choices.
- **R39** [Google Cloud GKE inference networking](https://docs.cloud.google.com/architecture/networking-for-ai-inference-gke) — GPU inference network design.
- **R40** [AWS architecting generative AI for production](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/preprod-architecting.html) — Production GenAI workload architecture.
- **R41** [Azure AI architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern) — Production AI workload architecture.
- **R42** [Azure gateway in front of Foundry model backends](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend) — Model gateway and routing.
- **R43** [AWS multi-tenant GenAI gateway](https://aws.amazon.com/solutions/multi-tenant-generative-ai-gateway-with-cost-and-usage-tracking-on-aws/) — Model gateway and cost.
- **R44** [Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.

## Week-wise reading plan

Read one conceptual chapter, all three cloud references, watch related material across each provider, and write an ADR/incident answer. Do not spend time memorizing product names without service contracts.

### Week 01

**Focus:** API ingress, identity, request budgets and sync/async

**Books**

- **B05** [Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- **B06** [Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- **B08** [Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.
- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

**Watch / courses**

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V05** [AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- **V11** [Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

**Read**

- **R01** [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- **R02** [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- **R03** [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- **R04** [Google Cloud generative AI architecture guides](https://docs.cloud.google.com/architecture/genai-overview) — Provider GenAI reference architectures.
- **R05** [AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/) — GenAI workload review.
- **R06** [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) — Architecture and AI reference designs.
- **R20** [curl command manual](https://curl.se/docs/manpage.html) — HTTP/TLS timing and timeout flags.

### Week 02

**Focus:** Event-driven architecture, streams, batch and CDC

**Books**

- **B01** [Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- **B02** [Hohpe, Gregor & Woolf, Bobby. Enterprise Integration Patterns. Addison-Wesley.](https://www.enterpriseintegrationpatterns.com/books1.html) — Messaging, routing, channels, idempotency and integration patterns.
- **B03** [Akidau, Tyler, Chernyak, Slava & Lax, Reuven. Streaming Systems. O’Reilly.](https://www.oreilly.com/library/view/streaming-systems/9781491983867/) — Event time, watermarks, correctness, state and replay.

**Watch / courses**

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V06** [AWS — Event-Driven Architecture for Scalable Applications](https://aws.amazon.com/video/watch/1c87c2685c3/) — Event routing, asynchronous designs and scalability.
- **V12** [Microsoft — choosing Azure messaging services](https://learn.microsoft.com/en-us/shows/azure-friday/how-to-choose-azure-services-for-working-with-messages-in-your-application) — Contrast Event Grid, Service Bus and related messaging choices.
- **V17** [MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.

**Read**

- **R07** [Akidau et al. The Dataflow Model](https://research.google/pubs/the-dataflow-model-a-practical-approach-to-balancing-correctness-latency-and-cost-in-massive-scale-unbounded-out-of-order-data-processing/) — Streaming correctness and trade-offs.
- **R33** [Google Cloud event-driven architecture with Pub/Sub](https://docs.cloud.google.com/solutions/event-driven-architecture-pubsub) — Event pipeline.
- **R34** [AWS event-driven architecture for serverless AI](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-serverless/event-driven-architecture.html) — Event pipelines and AI.
- **R35** [Azure event-driven architecture](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/event-driven) — Event architecture and trade-offs.

### Week 03

**Focus:** Exact, semantic and model context caching

**Books**

- **B01** [Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- **B05** [Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

**Watch / courses**

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V21** [AWS — Amazon Bedrock: Scaling Generative AI Applications](https://aws.amazon.com/video/watch/4e9bab90da9/) — Scaling inference and provider capacity.
- **V11** [Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

**Read**

- **R30** [Azure Managed Redis semantic cache tutorial](https://learn.microsoft.com/en-us/azure/redis/tutorial-semantic-cache) — Semantic caching implementation; evaluate isolation and precision.
- **R31** [AWS Bedrock prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html) — Provider cache eligibility and semantics.
- **R32** [Google model context caching](https://docs.cloud.google.com/gemini/platform/models/capabilities/context-caching) — Provider context cache semantics.

### Week 04

**Focus:** RAG, hybrid ranking and multimodal evidence

**Books**

- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- **B10** [Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.
- **B04** [Petrov, Alex. Database Internals. O’Reilly.](https://www.oreilly.com/library/view/database-internals/9781492040330/) — Storage engines, indexing, transactions and distributed consistency.

**Watch / courses**

- **V02** [Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- **V07** [AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- **V13** [Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

**Read**

- **R08** [Lewis et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) — Foundational RAG paper; not a production deployment guide.
- **R04** [Google Cloud generative AI architecture guides](https://docs.cloud.google.com/architecture/genai-overview) — Provider GenAI reference architectures.
- **R05** [AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/) — GenAI workload review.
- **R06** [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) — Architecture and AI reference designs.

### Week 05

**Focus:** GraphRAG, federated knowledge forests and ingestion lineage

**Books**

- **B11** [Robinson, Ian, Webber, Jim & Eifrem, Emil. Graph Databases (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/graph-databases-2nd/9781491930885/) — Graph modeling, relationship patterns and database choices.
- **B01** [Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

**Watch / courses**

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V07** [AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- **V13** [Microsoft — RAG at scale with Azure AI Search](https://learn.microsoft.com/en-us/shows/ai-show/rag-at-scale-leveraging-azure-ai-search-for-high-impact-rag-solutions) — Retrieval quality, index and scaling.
- **V20** [Microsoft — Build Smarter Agents with Azure AI Search](https://learn.microsoft.com/en-us/shows/azure-essentials-show/build-smarter-agents-with-azure-ai-search) — Agentic retrieval.

**Read**

- **R09** [Edge et al. From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) — Graph-based retrieval/summarization approach.
- **R27** [Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- **R28** [AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- **R29** [Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

### Week 06

**Focus:** Databases, polyglot consistency, text-to-SQL and memory

**Books**

- **B01** [Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- **B04** [Petrov, Alex. Database Internals. O’Reilly.](https://www.oreilly.com/library/view/database-internals/9781492040330/) — Storage engines, indexing, transactions and distributed consistency.
- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

**Watch / courses**

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V05** [AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- **V11** [Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- **V18** [CMU 15-445/645 Intro to Database Systems — official schedule](https://15445.courses.cs.cmu.edu/fall2026/schedule.html) — Database internals, indexing, transactions and lecture materials.

**Read**

- **R24** [PostgreSQL monitoring statistics documentation](https://www.postgresql.org/docs/current/monitoring-stats.html) — Connections, wait events and activity.
- **R27** [Google Cloud GraphRAG with Spanner Graph](https://docs.cloud.google.com/architecture/gen-ai-graphrag-spanner) — Graph RAG service mapping.
- **R28** [AWS Bedrock knowledge bases with Neptune Analytics](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-build-graphs.html) — Graph retrieval service option.
- **R29** [Azure Cosmos DB for Apache Gremlin documentation](https://learn.microsoft.com/en-us/azure/cosmos-db/gremlin/) — Graph persistence option.

### Week 07

**Focus:** Governed intent contracts, FSM, worker orchestration and saga

**Books**

- **B02** [Hohpe, Gregor & Woolf, Bobby. Enterprise Integration Patterns. Addison-Wesley.](https://www.enterpriseintegrationpatterns.com/books1.html) — Messaging, routing, channels, idempotency and integration patterns.
- **B05** [Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- **B06** [Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.

**Watch / courses**

- **V02** [Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- **V05** [AWS — Back to Basics video series](https://aws.amazon.com/architecture/back-to-basics/) — Architectural patterns and AWS service choices.
- **V11** [Microsoft — Azure Friday video series](https://learn.microsoft.com/en-us/shows/azure-friday/) — Networking, compute, storage, orchestration, security and monitoring videos.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

**Read**

- **R10** [Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Reasoning/action research; add production authorization and constraints.
- **R36** [Google Cloud agentic architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components) — Control/run-time and agent designs.
- **R37** [AWS designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html) — Agent design options.
- **R38** [Azure agentic RAG](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic) — Agentic retrieval choices.

### Week 08

**Focus:** Agentic retrieval, protocol trust and evaluator design

**Books**

- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- **B10** [Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.
- **B06** [Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.

**Watch / courses**

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V07** [AWS — Retrieval-Augmented Generation with Amazon Bedrock](https://aws.amazon.com/video/watch/f461b0b2e4d/) — RAG architecture and managed components.
- **V14** [Microsoft — MCP tools in Azure API Management](https://learn.microsoft.com/lv-lv/shows/azure-friday/mcp-tools-in-azure-api-management-secure-govern-and-scale-your-ai-workflows/) — Secure and govern tool integration.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

**Read**

- **R10** [Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Reasoning/action research; add production authorization and constraints.
- **R36** [Google Cloud agentic architecture component selection](https://docs.cloud.google.com/architecture/choose-agentic-ai-architecture-components) — Control/run-time and agent designs.
- **R37** [AWS designing agentic workflows](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/designing-agentic-workflows-on-aws.html) — Agent design options.
- **R38** [Azure agentic RAG](https://learn.microsoft.com/en-gb/azure/architecture/ai-ml/guide/rag/rag-agentic) — Agentic retrieval choices.
- **R13** [OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.

### Week 09

**Focus:** Model gateway, tenant isolation and private landing zones

**Books**

- **B05** [Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- **B06** [Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- **B08** [Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.

**Watch / courses**

- **V03** [Google Skills — Professional Cloud Architect learning path](https://www.skills.google/paths/12?locale=en) — Video/course/lab path; account/subscription may be needed.
- **V09** [AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- **V14** [Microsoft — MCP tools in Azure API Management](https://learn.microsoft.com/lv-lv/shows/azure-friday/mcp-tools-in-azure-api-management-secure-govern-and-scale-your-ai-workflows/) — Secure and govern tool integration.
- **V16** [Microsoft Learn — training for solution architects](https://learn.microsoft.com/en-us/training/career-paths/solution-architect) — Provider learning path and courses.

**Read**

- **R01** [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- **R02** [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- **R03** [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- **R42** [Azure gateway in front of Foundry model backends](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/azure-openai-gateway-multi-backend) — Model gateway and routing.
- **R43** [AWS multi-tenant GenAI gateway](https://aws.amazon.com/solutions/multi-tenant-generative-ai-gateway-with-cost-and-usage-tracking-on-aws/) — Model gateway and cost.
- **R44** [Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.

### Week 10

**Focus:** GPU inference, model lifecycle and LLMOps

**Books**

- **B09** [Huyen, Chip. AI Engineering. O’Reilly.](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) — Foundation model applications, evaluation, RAG, agents, inference and optimization.
- **B10** [Huyen, Chip. Designing Machine Learning Systems. O’Reilly.](https://www.oreilly.com/library/view/designing-machine-learning-systems/9781098107956/) — Data/model lifecycle, monitoring, deployment and feedback.
- **B08** [Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.

**Watch / courses**

- **V02** [Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- **V21** [AWS — Amazon Bedrock: Scaling Generative AI Applications](https://aws.amazon.com/video/watch/4e9bab90da9/) — Scaling inference and provider capacity.
- **V15** [Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

**Read**

- **R39** [Google Cloud GKE inference networking](https://docs.cloud.google.com/architecture/networking-for-ai-inference-gke) — GPU inference network design.
- **R40** [AWS architecting generative AI for production](https://docs.aws.amazon.com/prescriptive-guidance/latest/gen-ai-lifecycle-operational-excellence/preprod-architecting.html) — Production GenAI workload architecture.
- **R41** [Azure AI architecture pattern](https://learn.microsoft.com/en-us/azure/well-architected/ai/architecture-pattern) — Production AI workload architecture.
- **R22** [Kubernetes troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/) — Read-only diagnosis and debugging workflow.
- **R25** [GitHub Actions workflow troubleshooting](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows) — CI/CD logs and failure handling.

### Week 11

**Focus:** Multi-region DR, compound AI and realtime voice

**Books**

- **B01** [Kleppmann, Martin & Riccomini, Chris. Designing Data-Intensive Applications (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) — Data models, transactions, replication, partitioning, distributed systems and streams.
- **B05** [Nygard, Michael. Release It! (2nd ed.). Pragmatic Bookshelf.](https://www.pragprog.com/titles/mnee2/release-it-second-edition/) — Circuit breakers, stability patterns, failure modes and production design.
- **B08** [Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.

**Watch / courses**

- **V02** [Google Cloud — Best of Next ’26, on-demand event resource](https://cloud.google.com/resources/best-of-next-26) — Architecture and GenAI sessions; choose matching relevant recordings.
- **V08** [AWS — Multi-Region Disaster Recovery](https://aws.amazon.com/video/watch/c24c182eefd/) — Regional failure and recovery design.
- **V15** [Microsoft — AKS Operations Best Practices](https://learn.microsoft.com/en-us/shows/learn-live/fasttrack-for-azure-season-1-ep08-aks-operations-best-practices) — Kubernetes operations and deployments; check current service details.
- **V17** [MIT 6.5840 Distributed Systems — official lecture schedule/course resources](https://pdos.csail.mit.edu/6.5840/schedule.html) — Replication, consensus and distributed systems; follow lecture materials/recordings where provided.

**Read**

- **R01** [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) — Cloud architecture principles and reliability.
- **R02** [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/) — Cloud architecture principles and workload review.
- **R03** [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) — Cloud architecture principles and quality attributes.
- **R44** [Google Cloud deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes) — Regional and multiregion architecture.
- **R12** [NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.

### Week 12

**Focus:** Architecture governance, incident response and assurance

**Books**

- **B06** [Bass, Len, Clements, Paul & Kazman, Rick. Software Architecture in Practice (4th ed.). Addison-Wesley.](https://www.informit.com/store/software-architecture-in-practice-9780136886020) — Quality attributes, architecture tactics, trade-offs and evaluation.
- **B07** [Richards, Mark & Ford, Neal. Fundamentals of Software Architecture (2nd ed.). O’Reilly.](https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/) — Architecture characteristics, styles and engineering decisions.
- **B08** [Google SRE authors. Site Reliability Engineering / The Site Reliability Workbook / Building Secure and Reliable Systems.](https://sre.google/books/) — Free online books: operational reliability, SLOs, observability, incident management and secure design.
- **B12** [The Open Group. TOGAF Standard — overview and authorized standard access.](https://help.opengroup.org/hc/en-us/articles/32726995273362-Understanding-the-TOGAF-Standard) — ADM, architecture governance and change management. Consult licensed standard access.

**Watch / courses**

- **V01** [Google Cloud Tech — official video channel](https://www.youtube.com/channel/UCJS9pqu9BzkAMNTmzNMNhvg) — Search within channel for Cloud Run, Pub/Sub, Vertex/Gemini, Spanner Graph, GKE, IAM/PSC. Channel, not a specific video.
- **V09** [AWS — Secure Generative AI with Amazon Bedrock](https://aws.amazon.com/video/watch/377912647a2/) — Security and model access/guardrails.
- **V22** [Microsoft — Make Azure AI Real](https://learn.microsoft.com/shows/make-azure-ai-real/) — Azure AI video series for applied implementation.
- **V19** [The Full Stack — LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) — Free course lectures on LLM applications and operations; older, verify current APIs.

**Read**

- **R11** [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) — AI risk management.
- **R12** [NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.
- **R13** [OWASP GenAI LLM risk project](https://owasp.org/projects/top-10-for-large-language-model-applications) — LLM security risks.
- **R14** [MITRE ATLAS](https://atlas.mitre.org/) — Threat-informed AI adversarial testing; verify current identifiers.
- **R15** [EU AI Act official text](https://eur-lex.europa.eu/eli/reg/2024/1689) — Legal analysis where applicable; consult current consolidated requirements.
- **R16** [GDPR official text](https://eur-lex.europa.eu/eli/reg/2016/679) — Privacy and processing requirements where applicable.

## Operating systems and practical diagnostics

- **R17** [GNU Coreutils manual](https://www.gnu.org/software/coreutils/manual/coreutils.pdf) — Core command semantics: df, du, timeout, etc.
- **R18** [Linux findmnt manual](https://man7.org/linux/man-pages/man8/findmnt.8.html) — Inspect Linux mount table.
- **R19** [Linux ps manual](https://man7.org/linux/man-pages/man1/ps.1.html) — Process states and diagnostics.
- **R20** [curl command manual](https://curl.se/docs/manpage.html) — HTTP/TLS timing and timeout flags.
- **R21** [Docker system df](https://docs.docker.com/reference/cli/docker/system/df/) — Container disk resource accounting.
- **R22** [Kubernetes troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/) — Read-only diagnosis and debugging workflow.
- **R23** [Kubernetes DNS debugging](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/) — Cluster DNS diagnostics.
- **R24** [PostgreSQL monitoring statistics documentation](https://www.postgresql.org/docs/current/monitoring-stats.html) — Connections, wait events and activity.
- **R25** [GitHub Actions workflow troubleshooting](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows) — CI/CD logs and failure handling.
- **R26** [Google SRE Reliability resources](https://sre.google/resources/) — Operational reliability and SLO learning.
- **R12** [NIST SP 800-61r3 incident response](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — Incident response and improvement.

See [cloud troubleshooting sources](../incidents/SOURCES.md) for provider-specific monitoring/error codes/queue diagnosis. Learn GNU vs BSD/macOS flags and cloud-managed service observability before running commands.
